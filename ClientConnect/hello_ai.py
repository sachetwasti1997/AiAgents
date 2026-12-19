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
    while running:
        user_input = input('Enter your query or "Q" to exit: ')
        print()
        if user_input == 'Q' or user_input == 'q':
            print('Bye There!')
            break
        response = client.chat.completions.create(
            model=os.getenv("MODEL"),
            messages=[
                {
                    "role": "user",
                    "content": user_input
                }
            ]
        )

        print(response.choices[0].message.content)

if __name__ == '__main__':
    client = connect_client()
    ai_session(client=client)
    client.close()
