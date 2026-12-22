import asyncio

from openai import OpenAI
from dotenv import load_dotenv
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

from mcp_client import connect, disconnect, discover_tools, execute_tool

def user_input():
    user_request = input("User: ")
    return user_request

def build_tool_description(tools):
    descriptions = ""
    for tool in tools:
        descriptions += f"""
        Tool: {tool.name}
        Description: {tool.description}
        {"-"*40}    
        """
    return descriptions

def generate_response(user_request, tool_result, openAI_client):
    prompt = f"""
    The user asked:
    {user_request}
    The tool returned:
    {tool_result}
    Respond to the user in natural, conversational way.
    Use the tool result as the factual source.
    Transform raw tool output into human friendly answer
    """

    res = openAi_client.chat.completions.create(
        model = os.getenv("MODEL"),
        messages=[
            {
                "role": "user",
                "content": prompt
            }
        ]
    )
    return res.choices[0].message.content

def planner(user_request, tool):
    description = build_tool_description(tool)
    prompt = f"""
    You are an AI planner
    Available tools:
    {description}
    Instructions:
    1. Select the best too to calculate user query
    2. Reply only with the tool name.
    3. Do not explain
    User Request: {user_request}
    """
    response = connect_client().chat.completions.create(
        model=os.getenv("MODEL"),
        messages=[
            {
                "role": "user",
                "content": prompt
            }
        ]
    )
    tool_name = response.choices[0].message.content
    return tool_name.strip()

async def main(openAI_client: OpenAI):
    mcp_client = await connect()
    tools = await discover_tools(
        client= mcp_client
    )
    print()
    request = user_input()
    tool_name = planner(request, tools)
    tool_res = await execute_tool(client=mcp_client, tool_name=tool_name)

    print(generate_response(request, tool_res, openAi_client))

    await disconnect(mcp_client)

if __name__ == '__main__':
    openAi_client = connect_client()
    asyncio.run(main(openAi_client))
