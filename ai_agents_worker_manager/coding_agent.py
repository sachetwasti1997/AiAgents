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

def write_code(task, research):

    client = connect_client()

    prompt = f"""
        You are a Coding Agent.
        Write Python Code based on task and research.
        Task: {task}
        Research: {research}
        Return:
        1. Short Explanation
        2. Complete Python Code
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