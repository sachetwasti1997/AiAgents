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

def research(task):

    prompt = f"""
        You are a research agent.
        Your job is to provide a research on the following task,
        TASK: {task}
        Provide:
        1. Important Concepts
        2. Key facts
        3. Relevant examples
        Keep the response concise and useful for another AI Agent to follow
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

    return res.choices[0].message.content