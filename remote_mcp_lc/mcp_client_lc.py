import asyncio
from langchain_mcp_adapters.client import MultiServerMCPClient

from langchain_openai import AzureChatOpenAI
from langchain_core.messages import HumanMessage
import os
from dotenv import load_dotenv

# Load .env file
load_dotenv()
api_key = os.getenv("AZURE_OPENAI_API_KEY")
endpoint = os.getenv("AZURE_OPENAI_ENDPOINT")
deployment = os.getenv("AZURE_OPENAI_DEPLOYMENT")
api_version = os.getenv("AZURE_OPENAI_API_VERSION")


async def main():
    # Initialize the model
    model = AzureChatOpenAI(
        azure_endpoint=endpoint,
        api_key=api_key,
        api_version=api_version,
        deployment_name=deployment,
    )
# https://learn.microsoft.com/en-us/training/support/mcp
    client = MultiServerMCPClient(
        {
            "MSLearn": {
                "url": "https://learn.microsoft.com/api/mcp",
                "transport": "streamable_http",
            }
        }
    )

    
    tools = await client.get_tools()
    model_with_tools = model.bind_tools(tools)

    # Read prompt from keyboard without blocking event loop
    messages = [HumanMessage(content="Hello, can you tell me about the Microsoft Certified Professional (MCP) program?")]

    # Prepare message(s)
    # messages = [HumanMessage(content=prompt)]

    # Try common async/sync call methods used by LangChain-like wrappers.
    # This attempts async generation first, then falls back to other common names.

        # Common async generation API that returns a "ChatGeneration" structure
    resp = await model_with_tools.agenerate([[messages[0]]])
        # Access text depending on common return structure
    text = resp.generations[0][0].text
    

    print("\n--- Model response ---\n")
    print(text)
    print("\n----------------------\n")


if __name__ == "__main__":
    asyncio.run(main())
