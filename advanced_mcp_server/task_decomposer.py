from openai import OpenAI

def decompose_task(user_request: str, client: OpenAI, model: str):
    prompt = f"""

    You are an AI task planner. Break the user's request into smaller tasks.
    Rules:
    1. Create only the task necessary to complete the request.
    2. Put the task in correct execution order.
    3. Each task should be a short action.
    4. Return one task per line.
    5. Do not number the tasks.
    6. Do not explain anything.
    User Request:
    {user_request}

    """
    response = client.chat.completions.create(
        model=model,
        messages=[
            {
                "role": "system",
                "content": "You are an AI task planner!"
            },
            {
                "role": "user",
                "content": prompt
            }
        ]
    )

    result = response.choices[0].message.content
    tasks = []
    for line in result.splitlines():
        line = line.strip()
        if line:
            tasks.append(line)
    return tasks

if __name__ == '__main__':
    user_request = "Create a new password and tell current date and time"
    