import asyncio

from mcp_client import connect, disconnect, discover_tools, execute_tool


async def main():
    client = await connect()
    try:
        tools = await discover_tools(client)

        print()
        print("Available Tools")
        print("----------------")

        for tool in tools:
            print(tool.name)

        print()

        result = await execute_tool(client, "roll_dice")

        print("Dice Result:", result.content[0].text)
    finally:
        await disconnect(client)


if __name__ == "__main__":
    asyncio.run(main())
