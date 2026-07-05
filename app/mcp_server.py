# eldercare-concierge MCP Server

"""MCP server exposing domain tools for the eldercare-concierge project.

The server runs on the port defined in `config.AgentConfig.mcp_server_port`
(default 8090) and registers a small set of utility tools that can be
invoked via the MCP protocol from any agent in the same process.
"""

import os
from mcp import MCPServer, MCPTool
from .config import config
from .agent import get_weather, get_current_time

def echo(message: str) -> str:
    """Simple echo tool useful for testing the MCP transport."""
    return f"Echo: {message}"

# Define the toolset – the name must be unique across the project.
TOOLS = [
    MCPTool(name="get_weather", func=get_weather),
    MCPTool(name="get_current_time", func=get_current_time),
    MCPTool(name="echo", func=echo),
]

def start_mcp_server() -> MCPServer:
    """Create and start the MCP server.

    Returns the `MCPServer` instance so callers can keep a reference
    (e.g., for graceful shutdown). The server runs in the background
    using the standard `serve_forever()` method provided by the SDK.
    """
    server = MCPServer(tools=TOOLS, port=config.mcp_server_port)
    # The `serve_forever` call blocks, so we launch it in a daemon thread.
    import threading
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    print(f"MCP server listening on port {config.mcp_server_port}")
    return server

if __name__ == "__main__":
    # Running this file directly will start the server and block.
    start_mcp_server()
    # Keep the main thread alive so the background thread stays up.
    import time
    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        print("MCP server stopped by user.")
