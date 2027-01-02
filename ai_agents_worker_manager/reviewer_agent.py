from openai import OpenAI
from dotenv import load_dotenv
import os

load_dotenv()

def connect_client():
    client = OpenAI(
        base_url=os.getenv("BASE_URL"),
        api_key=os.getenv("API_KEY")
    )
    return client

def review(task, code):

    prompt = f"""
        Review the following solution, to the given task.

        Task: {task}
        Solution: {code}

        Check:
        1. Correctness
        2. Python Syntax
        3. Logic
        4. Missing issues
        5. Possible Improvements
        Return only valid Json in following format:
        {{
            "status": "approved",
            "feedback": "The solution is correct"
        }}
        OR
        {{
            "status": "needs_revision",
            "feedback": "Explain what needs to change"
        }}
        Use "approved" as status only when the solution is acceptable.
        Use "needs_revision" as status when the solution requires correction.
    """

    try:
        client = connect_client()
        res = client.chat.completions.create(
                model=os.getenv("MODEL"),
                messages=[
                    {
                        "role": "user",
                        "content": prompt
                    }
                ]
            )
    finally:
        client.close()

    print(f"\nREVIEW RESULT {res.choices[0].message.content[0:100]}...")
        
    return res.choices[0].message.content