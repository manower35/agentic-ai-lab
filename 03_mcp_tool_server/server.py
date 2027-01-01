import json
import os
import re
from pathlib import Path


def validate_file_path(path: str, allowed_base: str = ".") -> str:
    """Validate file path to prevent directory traversal."""
    if ".." in path or path.startswith("/"):
        raise ValueError("Directory traversal attempt detected")
    if not re.match(r"^[a-zA-Z0-9_/\-\.]+$", path):
        raise ValueError("Invalid characters in path")
    full_path = os.path.join(allowed_base, path)
    real_path = os.path.realpath(full_path)
    if not real_path.startswith(os.path.realpath(allowed_base)):
        raise ValueError("Path outside allowed directory")
    return real_path


def read_safe_file(path: str, start: int = 1, allowed_base: str = ".") -> str:
    """Read up to 100 lines of a validated file."""
    real_path = validate_file_path(path, allowed_base=allowed_base)
    lines = Path(real_path).read_text(encoding="utf-8").splitlines()
    window = lines[start - 1 : start + 99]
    return json.dumps({"lines": window, "total_lines": len(lines)})


if __name__ == "__main__":
    # Minimal stdio MCP server example (requires `pip install mcp`)
    from mcp.server import Server
    from mcp.types import CallToolResult, ListToolsResult, TextContent, Tool
    import mcp.server.stdio
    import asyncio

    server = Server("lab-filesystem-server")

    @server.list_tools()
    async def list_tools() -> ListToolsResult:
        return ListToolsResult(
            tools=[
                Tool(
                    name="read_file",
                    description="Read up to 100 lines of a file inside the workspace.",
                    inputSchema={
                        "type": "object",
                        "properties": {
                            "path": {"type": "string"},
                            "start": {"type": "integer", "minimum": 1, "default": 1},
                        },
                        "required": ["path"],
                    },
                )
            ]
        )

    @server.call_tool()
    async def call_tool(name: str, arguments: dict) -> CallToolResult:
        if name == "read_file":
            try:
                result = read_safe_file(
                    arguments["path"], start=arguments.get("start", 1)
                )
                return CallToolResult(content=[TextContent(type="text", text=result)])
            except Exception as e:
                return CallToolResult(
                    content=[TextContent(type="text", text=f"Error: {e}")],
                    isError=True,
                )
        return CallToolResult(
            content=[TextContent(type="text", text=f"Unknown tool: {name}")],
            isError=True,
        )

    async def main():
        async with mcp.server.stdio.stdio_server() as (read_stream, write_stream):
            await server.run(
                read_stream, write_stream, server.create_initialization_options()
            )

    asyncio.run(main())
