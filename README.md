<p align="center"><img src="docs/mcp-banner.svg" alt="MCP Agent Demos" width="960"></p>

<p align="center">
  <a href="#quick-start"><strong>Quick start</strong></a> · <a href="#explore-the-demos">Explore the demos</a> · <a href="#how-a-tool-call-works">How a tool call works</a>
</p>

## Explore the demos

| Demo | What you’ll learn | Run from the demo folder |
| --- | --- | --- |
| [**Calculator**](calculator/) | Start a local MCP server, discover its tools, and call one directly. An Azure OpenAI client variant is also included. | `python client_basic.py` |
| [**Weather and support tickets**](multifunction/) | Let an Azure OpenAI client choose between a weather lookup and writing a local support ticket. | `python client-chat.py` |
| [**Human approval**](HITL/) | Pause for a terminal confirmation before the client calls the ticket tool. | `python hitl.py` |
| [**Remote MCP with LangChain**](remote_mcp_lc/) | Discover tools from the Microsoft Learn MCP endpoint over Streamable HTTP and bind them to an Azure OpenAI model. | `python mcp_client_lc.py` |
| [**Inventory assistant**](IMS/readme.md) | Query simulated inventory for stock levels, low-stock products, and reorder recommendations. | `python client/agent_client.py` |

## Quick start

Try the calculator first. The basic client calls its local MCP server without an Azure OpenAI account.

```bash
git clone https://github.com/KingaTshering10/MCP-agent-.git
cd MCP-agent-
python -m venv .venv
source .venv/bin/activate
cd calculator
python -m pip install -r requirements.txt
python client_basic.py
```

On Windows PowerShell, activate the environment with `.\.venv\Scripts\Activate.ps1`.

For an Azure OpenAI demo, enter its folder, install its `requirements.txt`, and copy `.env.example` to `.env`. Fill in your Azure OpenAI endpoint, API key, deployment, and API version, then run the command in the table. The calculator’s Azure OpenAI variant runs with `python client-rev.py`.

> [!IMPORTANT]
> Run the calculator locally with trusted expressions. Its sample server evaluates Python expressions.

## How a tool call works

```mermaid
sequenceDiagram
    participant Client as MCP client
    participant Server as Local MCP server
    Client->>Server: Discover available tools
    Server-->>Client: Return tool names and input schemas
    Client->>Server: Call the selected tool
    Server-->>Client: Return the result
```

The local clients launch their servers over standard input and output. The remote LangChain client connects to the Microsoft Learn endpoint over HTTP.

## Try the inventory assistant

> Which products are low in stock, and what should we reorder?

The inventory server works with a simulated dataset. The [inventory walkthrough](IMS/readme.md) covers tool discovery, expected outputs, and additional prompts. The [tool test cases](IMS/server/inventory_mcp_test_cases.json) provide example inputs for the MCP Inspector.
