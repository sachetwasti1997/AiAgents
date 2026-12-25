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
        Your job is to select the next task and the best tool to complete it.
        User Request:
        {state["user_request"]}
        Tasks:
        {state["tasks"]}
        Completed Actions:
        {state["actions"]}
        Previous Observations:
        {state["observations"]}
        Intermediate Results:
        {state["results"]}
        Available Tools:
        {tool_description}
        Rules:
        1. Choose only ONE pending task.
        2. Select the best available tool to complete the task.
        3. Do not select the tasks that has already been completed.
        4. Use the previous observations and tasks to decide what is still required.
        5. If an action failed reconsider the plan.
        6. If the user's request has been completely satisfied return FINISH.
        7. Return exactly a dictionary with following key in string format:
        "task_selected", "tool_selected"
        8. Do not explain anything else. 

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
    return response.choices[0].message.content.strip()