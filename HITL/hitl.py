
# sample prompts
# tell me the temperature in New Delhi today
# tell me the temperature in Paro today. If temperature falls below 25 degree celcius, raise a support ticket to pbk@gmail.com. The ticket description is: temperature too cold.
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client
from openai import AzureOpenAI

import asyncio
import json
import os
import pprint

from dotenv import load_dotenv

load_dotenv()

azure_oai_key = os.getenv("AZURE_OAI_KEY")
azure_oai_endpoint = os.getenv("AZURE_OAI_ENDPOINT")
azure_oai_deployment = os.getenv("AZURE_OAI_DEPLOYMENT")
azure_api_version = os.getenv("AZURE_OAI_API_VERSION")


# MCP server configuration
server_params = StdioServerParameters(
    command="python",
    args=["agent.py"],
    env=None
)


# Conversation history
conversation_history = [
    {
        "role": "system",
        "content": """
        You are a helpful AI assistant answering user queries.
        Use available tools when required to fulfill the user's request.
        """
    }
]


def get_human_approval(tool_name, tool_input):
    """
    Request human approval before executing a sensitive tool.
    Returns True if approved, otherwise False.
    """

    print("\n=== Human Approval Required ===")
    print(f"Tool: {tool_name}")
    print("Proposed input:")
    pprint.pp(tool_input)

    while True:
        approval = input(
            "\nDo you approve this action? (Y/N): "
        ).strip().upper()

        if approval == "Y":
            print("Approval granted.")
            return True

        elif approval == "N":
            print("Action rejected by the user.")
            return False

        else:
            print("Invalid input. Please enter Y or N.")


async def run():

    # Start the MCP server subprocess
    async with stdio_client(server_params) as (read, write):

        # Create MCP client session
        async with ClientSession(read, write) as session:

            # Initialize MCP connection
            await session.initialize()

            # Discover available MCP tools
            tools = await session.list_tools()

            print("\n=== Available Tools ===")

            for tool in tools.tools:
                print(f"- {tool.name}: {tool.description}")

            print("=======================\n")
            pprint.pp(tools)

            # Convert MCP tools to Azure OpenAI function tools
            tools_for_oai = []

            for tool in tools.tools:
                tool_schema = {
                    "type": "function",
                    "function": {
                        "name": tool.name,
                        "description": tool.description or "",
                        "parameters": tool.inputSchema or {
                            "type": "object",
                            "properties": {}
                        }
                    }
                }

                tools_for_oai.append(tool_schema)

            # Azure OpenAI client
            client = AzureOpenAI(
                azure_endpoint=azure_oai_endpoint,
                api_key=azure_oai_key,
                api_version=azure_api_version
            )

            # Conversation loop
            while True:

                user_query = input("\nYou: ").strip()

                if user_query.lower() == "quit":
                    print("Conversation ended.")
                    break

                if not user_query:
                    continue

                # Add user message
                conversation_history.append({
                    "role": "user",
                    "content": user_query
                })

                # Initial model request
                response = client.chat.completions.create(
                    model=azure_oai_deployment,
                    messages=conversation_history,
                    tools=tools_for_oai
                )

                choice = response.choices[0].message

                # Process tool calls if requested
                if choice.tool_calls:

                    # Convert assistant message into a serializable dict
                    assistant_tool_message = choice.model_dump(
                        exclude_none=True
                    )

                    # Preserve the assistant's tool-call request
                    conversation_history.append(
                        assistant_tool_message
                    )

                    # Process every requested tool call
                    for tool_call in choice.tool_calls:

                        tool_name = tool_call.function.name
                        tool_input = json.loads(
                            tool_call.function.arguments
                        )

                        print(
                            f"\nTool requested: {tool_name}"
                        )
                        print(f"Input: {tool_input}")

                        # Default: tool execution is allowed
                        approved = True

                        # Human-in-the-loop check for this specific tool
                        if tool_name == "ticket_agent":
                            approved = get_human_approval(
                                tool_name,
                                tool_input
                            )

                        if not approved:

                            # Do not execute the MCP tool
                            tool_result_content = (
                                "The user declined this action. "
                                "The submit_support_ticket tool "
                                "was NOT executed. Inform the user "
                                "that the support ticket was not submitted."
                            )

                        else:
                            try:
                                # Execute the MCP tool
                                result = await session.call_tool(
                                    tool_name,
                                    arguments=tool_input
                                )

                                # Serialize the MCP result
                                tool_result_content = json.dumps(
                                    result.model_dump(
                                        exclude_none=True
                                    ),
                                    default=str
                                )

                            except Exception as e:
                                tool_result_content = json.dumps({
                                    "error": str(e)
                                })

                        # Return the tool result to the model
                        conversation_history.append({
                            "role": "tool",
                            "tool_call_id": tool_call.id,
                            "content": tool_result_content
                        })

                    # Ask the model to formulate its final response
                    follow_up_response = (
                        client.chat.completions.create(
                            model=azure_oai_deployment,
                            messages=conversation_history,
                            tools=tools_for_oai
                        )
                    )

                    final_message = (
                        follow_up_response.choices[0].message
                    )

                    final_answer = final_message.content or ""

                    # Preserve the assistant's final response
                    conversation_history.append({
                        "role": "assistant",
                        "content": final_answer
                    })

                else:
                    # Normal response without tool calls
                    final_answer = choice.content or ""

                    conversation_history.append({
                        "role": "assistant",
                        "content": final_answer
                    })

                print("\n=== Assistant's Response ===")
                print(final_answer)
                print("============================")


if __name__ == "__main__":
    asyncio.run(run())
