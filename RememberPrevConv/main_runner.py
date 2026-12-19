from openai import OpenAI
from dotenv import load_dotenv
#allows  to load environment variables from a .env file

import os

load_dotenv() #loads everything from .env file to the python programme

def connect_client():
    client = OpenAI(
        base_url=os.getenv("BASE_URL"),
        api_key=os.getenv("API_KEY")
    )
    return client

def ai_session(client: OpenAI):
    running = True
    msgs = []
    while running:
        user_input = input('Enter your query or "Q" to exit: ')
        msgs.append({
            "role": "user",
            "content": user_input
        })
        print()
        if user_input == 'Q' or user_input == 'q':
            print('Bye There!')
            break
        response = client.chat.completions.create(
            model=os.getenv("MODEL"),
            messages=msgs
        )

        resp_msg = response.choices[0].message.content
        print(resp_msg)
        msgs.append({
            "role": "assitent",
            "content": resp_msg
        })

if __name__ == '__main__':
    client = connect_client()
    ai_session(client=client)
    client.close()
