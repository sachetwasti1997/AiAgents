from openai import OpenAI

def build_tool_description(tools):
    descriptions = ""
    for tool in tools:
        descriptions += f"""
        Tool: {tool.name}
        Description: {tool.description}
        {"-"*40}    
        """
    return descriptions

def format_answer(state, model: str, client: OpenAI):
    prompt = f"""

        The user asked:
        {state["user_request"]}
        Actions Performed:
        {state["actions"]}
        Observations:
        {state["observations"]}
        Answer the user naturally.
        Do not mention internal planning.
        Do not mention state.
        Do not mention tools.

    """
    return client.chat.completions.create(
        model=model,
        messages=[
            {
                "role": "user",
                "content": prompt
            }
        ]
    ).choices[0].message.content

def planner(state, tools, client: OpenAI, model: str):
    tool_description = build_tool_description(tools)
    prompt = f"""

        You are an AI planner.
        Your job is to only decide the next action.
        User Request:
        {state["user_request"]}
        Completed Actions:
        {state["actions"]}
        Previous Observations:
        {state["observations"]}
        Available Tools:
        {tool_description}
        Rules:
        1. Choose only ONE next action.
        2. Never repeat an action that has already been completed.
        3. Use the observations to decide what is still required.
        4. If the user's request has been completely satisfied return FINISH.
        5. Return only tool name or FINISH.
        6. Do not explain your answer. 

    """

    response = client.chat.completions.create(
        model=model,
        messages=[
            {
                "role": "user",
                "content": prompt
            }
        ]
    )
    return response.choices[0].message.content