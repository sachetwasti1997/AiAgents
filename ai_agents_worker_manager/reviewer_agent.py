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

    client = connect_client()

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
    """

    res = client.chat.completions.create(
                model=os.getenv("MODEL"),
                messages=[
                    {
                        "role": "user",
                        "content": prompt
                    }
                ]
            )
        
    return res.choices[0].message.content