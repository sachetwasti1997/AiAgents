from datetime import datetime
from fastmcp import FastMCP
from random import randint
import secrets
import string

mcp = FastMCP(
    "Time Server"
)

@mcp.tool
def current_date_time():
    """
    Return the current date and time
    """
    return datetime.now().strftime(" %d-%m-%Y %H:%M:%S ")

@mcp.tool
def roll_dice():
    """
    Generate a random number between and including 1 and 6 so that we can stimulate a dice roll
    """
    return randint(1, 6)

@mcp.tool
def create_password(length=12):
    """
    Generate a unique password that can be used as secret text
    """
    characters = (
        string.ascii_letters+
        string.digits+
        string.punctuation
    )
    password = ""
    for _ in range(length):
        password += secrets.choice(characters)
    return password

if __name__ == '__main__':
    print("Starting the MCP server...")
    mcp.run()