from mcp_client import execute_tool

async def execute_action(action, state, client):
    res = await execute_tool(
        client,
        action   
    )

    if hasattr(res, "content"):
        if res.content:
            return res.content[0].text

    return str(res)