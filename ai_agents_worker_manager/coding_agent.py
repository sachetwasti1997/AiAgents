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

def write_code(task, research, feedback = ""):

    prompt = f"""
        You are a Coding Agent.
        Write Python Code based on task and research.
        Task: {task}
        Research: {research}
        Previous Reviewer Feedback: {feedback}

        if reviewer feedback is provided, correct the identified problems

        Return:
        1. Short Explanation
        2. Complete Python Code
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

    print(f"\nCODING RESULT {res.choices[0].message.content[0:100]}...")
    
    return res.choices[0].message.content