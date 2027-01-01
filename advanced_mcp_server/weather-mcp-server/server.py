from datetime import datetime
from fastmcp import FastMCP
from random import randint
import secrets
import string

mcp = FastMCP(
    "Weather Server"
)

@mcp.tool
def current_weather(city_name: str):
    """
    Return the current weather of given city
    """
    return f"Weather now at {city_name} is XXX"


if __name__ == '__main__':
    print("Starting the MCP server...")
    mcp.run()