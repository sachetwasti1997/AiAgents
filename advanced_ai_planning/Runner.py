from openai import OpenAI
from dotenv import load_dotenv
from mcp_client import *
from planner import planner, format_answer, build_tool_description
from loop import run_agent_loop
from executor import execute_action
from task_decomposer import decompose_task
import asyncio

import os

load_dotenv()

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
    mcp_client = await connect_mcp_server()

    await run_agent_loop(user_request, planner, execute_action, format_answer, await discover_tools(mcp_client), openAi_client, os.getenv("MODEL"), mcp_client)


if __name__ == '__main__':
    asyncio.run(main_runner())
    # user_request = "Create a new password, tell current date and time and explain python"
    # tasks = decompose_task(user_request, connect_client(), os.getenv("MODEL"))
    # print(tasks)