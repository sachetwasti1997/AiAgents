from openai import OpenAI
from dotenv import load_dotenv
from mcp_manager import *
from planner import planner, format_answer, build_tool_description
from loop import run_agent_loop
from executor import execute_action
from task_decomposer import decompose_task
import asyncio
from pathlib import Path

import os

load_dotenv()

servers = [
    f"{Path(__file__).resolve().parent }/time-mcp-server/server.py",
    f"{Path(__file__).resolve().parent }/weather-mcp-server/server.py"
]

def connect_client():
    api_key = os.getenv("API_KEY")
    base_url = os.getenv("BASE_URL")
    print(api_key, base_url)
    client = OpenAI(
        base_url=base_url,
        api_key=api_key
    )
    return client

def connect_mcp_server():
    return connect()

async def main_runner():
    user_request = input("Enter your query: ")
    openAi_client = connect_client()
    mcp_clients, tool_registry = await create_tool_registry(servers)
    tools = [entry["tool"] for entry in tool_registry.values()]

    await run_agent_loop(user_request, planner, run_tool, format_answer, tools, openAi_client, os.getenv("MODEL"), tool_registry)


if __name__ == '__main__':
    asyncio.run(main_runner())
    # user_request = "Create a new password, tell current date and time and explain python"
    # tasks = decompose_task(user_request, connect_client(), os.getenv("MODEL"))
    # print(tasks)