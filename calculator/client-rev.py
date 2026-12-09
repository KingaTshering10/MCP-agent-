from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client
from openai import AzureOpenAI
import asyncio
import json
import asyncio
import pprint
from dotenv import load_dotenv
import os

# Load environment variables
load_dotenv()

# Get values from .env
api_key = os.getenv("AZURE_OAI_KEY")
endpoint = os.getenv("AZURE_OAI_ENDPOINT")
deployment = os.getenv("AZURE_OAI_DEPLOYMENT")
api_version = os.getenv("AZURE_OAI_API_VERSION")




# MCP server params
# Define server parameters to run the calculator server
server_params = StdioServerParameters(
    command="python",
    args=["cal-server.py"],  # your tool server
    env=None
)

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


            # Get user query
            user_query = input("Ask me a question (e.g., 'What’s 5 times 7?'): ")

            # Azure OpenAI client
            client = AzureOpenAI(
                azure_endpoint=endpoint,
                api_key=api_key,
                api_version=api_version,
            )

            # Send query with tools
            response = client.chat.completions.create(
                model=deployment,
                messages=[{"role": "user", "content": user_query}],
                tools=tools_for_oai,
            )

            choice = response.choices[0].message

            # If the model wants to call a tool
            if choice.tool_calls:
                tool_call = choice.tool_calls[0]
                tool_name = tool_call.function.name
                tool_input = json.loads(tool_call.function.arguments)

                print(f"Tool requested: {tool_name}, Input: {tool_input}")

                try:
                    # Call MCP tool
                    result = await session.call_tool(tool_name, arguments=tool_input)

                    # Send tool result back to model
                    follow_up_response = client.chat.completions.create(
                        model=deployment,
                        messages=[
                            {"role": "user", "content": user_query},
                            choice,  # assistant tool_call message
                            {
                                "role": "tool",
                                "tool_call_id": tool_call.id,
                                "content": str(result),
                            },
                        ],
                    )

                    final_answer = follow_up_response.choices[0].message.content

                except Exception as e:
                    final_answer = f"Error calling tool: {e}"
            else:
                # Normal model response
                final_answer = choice.content

            print("\n=== Assistant’s Response ===")
            print(final_answer)
            print("============================\n")

if __name__ == "__main__":
    asyncio.run(run())
