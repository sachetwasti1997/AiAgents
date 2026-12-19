from agent_tools import read_text_file
from openai import OpenAI
from dotenv import load_dotenv
#allows  to load environment variables from a .env file

import os

load_dotenv() #loads everything from .env file to the python programme

def connect_client():
    api_key = os.getenv("API_KEY")
    base_url = os.getenv("BASE_URL")
    print(api_key, base_url)
    client = OpenAI(
        base_url=base_url,
        api_key=api_key
    )
    return client

def upload_new_file(msgs: list[str]):
    print("-------------------------------------------------")
    msgs.append({
                   "role": "system",
                   "content": "You are a Q&A supporter system. A document will be provided to you, summarise it and answer all user Q&A"
    })
    file_name = input("Upload the input file to this location /Users/sachetwasti/ai-agents-dev/FileReading/docs, and provide file name: ")
    file_location = f"/Users/sachetwasti/ai-agents-dev/FileReading/docs/{file_name}"
    text = read_text_file(file_location)
    prompt = f"""Summarise the document so that you can answer all questions based on the document, 
            if the topic is not present in document say to the user: The question asked is not given in document. The user document is {text}"""
    msgs.append({
                "role": "user",
                "content": prompt
    })
    response = client.chat.completions.create(
            model=os.getenv("MODEL"),
            messages=msgs
    )
    msgs.append({
            "role": "assistent",
            "content": response.choices[0].message.content
    })


def user_choice_processing(client: OpenAI, msgs: list[str]):
    print(client)
    
    while True:
        print("------------------------------------------------")
        user_option = input("To Enter your query press 'Q' or 'E' to exit. If you want to read a new file press 'N': ")
        if user_option not in ["Q", "q", "N", "n", "E", "e"]:
            print("Invalid choice")
            continue
        if user_option == "E" or user_option == "e":
            break
        if user_option == "N" or user_option == "n":
            msgs.clear()
            upload_new_file(msgs)
        user_queries = input("Enter your query: ")
        msgs.append({
            "role": "user",
            "content": user_queries
        })
        res = client.chat.completions.create(
            model=os.getenv("MODEL"),
            messages=msgs
        )
        print(res.choices[0].message.content)
        msgs.pop()
    

def ai_session_to_read_file(filename: str, client: OpenAI):
    print("This tool allows to perform certain operation in file: ")
    msgs = []
    upload_new_file(msgs)
    user_choice_processing(client, msgs)


if __name__ == "__main__":
    client = connect_client()
    ai_session_to_read_file("/Users/sachetwasti/ai-agents-dev/Day06/notes.txt", client=client)
    client.close()
        