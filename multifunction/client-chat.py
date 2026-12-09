from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client
from openai import AzureOpenAI
import asyncio
import json
import asyncio
import pprint
import os


from dotenv import load_dotenv
load_dotenv()
azure_oai_key = os.getenv("AZURE_OAI_KEY")
azure_oai_endpoint = os.getenv("AZURE_OAI_ENDPOINT")
azure_oai_deployment = os.getenv("AZURE_OAI_DEPLOYMENT")
azure_api_version = os.getenv("AZURE_OAI_API_VERSION")


server_params = StdioServerParameters(
    command="python",
    args=["agent.py"],  # your tool server
    env=None
)

conversation_history = [
    {"role": "system", "content": """You are a helpful AI assistant answering user query.
    """}
]

async def run():
    # Start the server as a subprocess and get stdio read/write functions
    async with stdio_client(server_params) as (read, write):
        # Create a client session to communicate with the server
        async with ClientSession(read, write) as session:
            # Initialize the connection to the server
            await session.initialize()

            # List tools from MCP server
            tools = await session.list_tools()
            print("\n=== Available Tools ===")
            for tool in tools:
                print(f"- {tool}")
            print("========================\n")

            pprint.pp(tools)  # inspecting structure of list of tool

            # Dynamically build tools_for_oai
            tools_for_oai = []
            for tool in tools.tools:  # iterate over Tool objects
                tool_schema = {
                    "type": "function",
                    "function": {
                        "name": tool.name,
                        "description": tool.description or "",
                        "parameters": tool.inputSchema or {
                            "type": "object",
                            "properties": {}
                        },
                    },
                }
                tools_for_oai.append(tool_schema)

            # Azure OpenAI client
            client = AzureOpenAI(
                azure_endpoint=azure_oai_endpoint,
                api_key=azure_oai_key,
                api_version=azure_api_version,
            )

            # === Conversation Loop ===
            while True:
                user_query = input("You: ")
                if user_query.lower().strip() == "quit":
                    print("Conversation ended.")
                    break

                # Add user message
                conversation_history.append({"role": "user", "content": user_query})

                # Send query with tools
                response = client.chat.completions.create(
                    model=azure_oai_deployment,
                    messages=conversation_history,
                    tools=tools_for_oai,
                )

                choice = response.choices[0].message

                # If the model wants to call a tool
                if choice.tool_calls:
                    tool_call = choice.tool_calls[0]
                    tool_name = tool_call.function.name
                    tool_input = json.loads(tool_call.function.arguments)

                    print(f"\n Tool requested: {tool_name}, Input: {tool_input}")

                    try:
                        # Call MCP tool
                        result = await session.call_tool(tool_name, arguments=tool_input)

                        # Send tool result back to model
                        follow_up_response = client.chat.completions.create(
                            model=azure_oai_deployment,
                            messages=conversation_history + [
                                choice,  # assistant tool_call message
                                {
                                    "role": "tool",
                                    "tool_call_id": tool_call.id,
                                    "content": str(result),
                                },
                            ],
                        )

                        final_answer = follow_up_response.choices[0].message.content

                        # Add assistant + tool messages to history
                        conversation_history.append(choice)
                        conversation_history.append({
                            "role": "tool",
                            "tool_call_id": tool_call.id,
                            "content": str(result),
                        })
                        conversation_history.append({"role": "assistant", "content": final_answer})

                    except Exception as e:
                        final_answer = f"Error calling tool: {e}"
                        conversation_history.append({"role": "assistant", "content": final_answer})

                else:
                    # Normal model response
                    final_answer = choice.content
                    conversation_history.append({"role": "assistant", "content": final_answer})

                print("\n=== Assistant’s Response ===")
                print(final_answer)
                print("============================\n")


if __name__ == "__main__":
    asyncio.run(run())
