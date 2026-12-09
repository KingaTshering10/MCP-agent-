"""
Inventory Management Agent Client

Flow:
    1. Launch Inventory MCP Server.
    2. Discover MCP tools automatically.
    3. Convert MCP tools into OpenAI function-calling tools.
    4. Allow Azure OpenAI to decide when to invoke tools.
    5. Return grounded inventory responses.

Run:
    python client/agent_client.py
    type quit to exit
"""

import asyncio
import json
import os
import sys

from contextlib import AsyncExitStack
from pathlib import Path

from dotenv import load_dotenv
from openai import AzureOpenAI

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

# ----------------------------------------------------
# Load Environment Variables
# ----------------------------------------------------

load_dotenv()

api_key = os.getenv("AZURE_OAI_KEY")
endpoint = os.getenv("AZURE_OAI_ENDPOINT")
deployment = os.getenv("AZURE_OAI_DEPLOYMENT")
api_version = os.getenv("AZURE_OAI_API_VERSION")

SERVER_SCRIPT = (
    Path(__file__).resolve().parent.parent
    / "server"
    / "inventory_mcp_server.py"
)

SYSTEM_PROMPT = """
You are an Inventory Management Assistant.

You have access to inventory tools that provide
real-time information about:

- Products
- Stock Levels
- Suppliers
- Warehouses
- Inventory Value
- Low Stock Items
- Reorder Recommendations

Rules:

1. Always use tools when inventory data is required.
2. Never invent stock quantities.
3. Never invent product details.
4. Never invent inventory values.
5. Use tool results as the source of truth.
6. Give concise and business-focused answers.
7. Recommend reordering when stock is below threshold.
8. Mention specific products whenever possible.
9. Summarize findings clearly for business users.
"""


def mcp_tool_to_openai(tool) -> dict:
    """
    Convert MCP tool definition
    into OpenAI function tool format.
    """

    return {
        "type": "function",
        "function": {
            "name": tool.name,
            "description": tool.description or "",
            "parameters": tool.inputSchema,
        },
    }


class InventoryAgentClient:

    def __init__(self):

        if not api_key:
            raise RuntimeError(
                "AZURE_OAI_KEY not found in .env"
            )

        if not endpoint:
            raise RuntimeError(
                "AZURE_OAI_ENDPOINT not found in .env"
            )

        if not deployment:
            raise RuntimeError(
                "AZURE_OAI_DEPLOYMENT not found in .env"
            )

        self.client = AzureOpenAI(
            azure_endpoint=endpoint,
            api_key=api_key,
            api_version=api_version,
        )

        self.session = None

        self.exit_stack = AsyncExitStack()

        self.tools_openai_format = []

    async def connect(self):

        server_params = StdioServerParameters(
            command=sys.executable,
            args=[str(SERVER_SCRIPT)],
        )

        stdio_transport = await self.exit_stack.enter_async_context(
            stdio_client(server_params)
        )

        read, write = stdio_transport

        self.session = await self.exit_stack.enter_async_context(
            ClientSession(read, write)
        )

        await self.session.initialize()

        tools_result = await self.session.list_tools()

        self.tools_openai_format = [
            mcp_tool_to_openai(tool)
            for tool in tools_result.tools
        ]

        tool_names = [
            tool.name
            for tool in tools_result.tools
        ]

        print("\n[MCP CONNECTED]")
        print(f"Available Tools: {tool_names}\n")

    async def call_tool(
        self,
        tool_name: str,
        arguments: dict
    ) -> str:

        result = await self.session.call_tool(
            tool_name,
            arguments
        )

        parts = [
            block.text
            for block in result.content
            if hasattr(block, "text")
        ]

        return "\n".join(parts) if parts else str(result)

    async def chat_turn(
        self,
        messages: list[dict]
    ) -> str:

        response = self.client.chat.completions.create(
            model=deployment,
            messages=messages,
            tools=self.tools_openai_format,
            tool_choice="auto"
        )

        message = response.choices[0].message

        messages.append(
            message.model_dump(exclude_none=True)
        )

        if message.tool_calls:

            for tool_call in message.tool_calls:

                tool_name = tool_call.function.name

                try:
                    tool_args = json.loads(
                        tool_call.function.arguments or "{}"
                    )

                except json.JSONDecodeError:
                    tool_args = {}

                print(
                    f"[TOOL CALL] "
                    f"{tool_name}({tool_args})"
                )

                tool_result = await self.call_tool(
                    tool_name,
                    tool_args
                )

                messages.append(
                    {
                        "role": "tool",
                        "tool_call_id": tool_call.id,
                        "content": tool_result,
                    }
                )

            return await self.chat_turn(messages)

        return message.content or ""

    async def close(self):
        await self.exit_stack.aclose()

    async def run_cli(self):

        await self.connect()

        messages = [
            {
                "role": "system",
                "content": SYSTEM_PROMPT,
            }
        ]

        print("=" * 60)
        print(" INVENTORY MANAGEMENT AGENT ")
        print("=" * 60)

        print("\nExample Queries:\n")

        print("Show details of LAPTOP-001")
        print("Which products are low in stock?")
        print("Show all HP products")
        print("Show products in Warehouse-A")
        print("Find monitor products")
        print("What is the total inventory value?")
        print("Which products should be reordered?")
        print("Provide inventory health summary")
        print("\nType 'exit' to quit\n")

        try:

            while True:

                user_input = input("You: ").strip()

                if user_input.lower() in {
                    "exit",
                    "quit",
                }:
                    break

                if not user_input:
                    continue

                messages.append(
                    {
                        "role": "user",
                        "content": user_input,
                    }
                )

                answer = await self.chat_turn(
                    messages
                )

                print(f"\nAgent: {answer}\n")

        finally:

            await self.close()


async def main():

    client = InventoryAgentClient()

    await client.run_cli()


if __name__ == "__main__":
    asyncio.run(main())