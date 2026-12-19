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

def user_choice_processing(filename: str, choice: str, client: OpenAI, 
                           summary: str, thrd_choice: str, msgs: list[str]):
    print(client)
    text = read_text_file(filename)
    if len(msgs) == 0:
        msgs.append({
            "role": "system",
            "content": "You are a concise text summarizer. Summarize the content of the file. Also answer any user questions related to the content of the file"
        })
    if choice == "1":
        print(text)
        return ""
    elif choice == "2" or choice == "3":
        
        if summary == "":
            prompt = f"""
                Summarise the Document: {text}
            """
            msgs.append({
                "role": "user",
                "content": prompt
            })
            res = client.chat.completions.create(
                model=os.getenv("MODEL"),
                messages=msgs
            )
            summary = res.choices[0].message.content
            msgs.append({
                "role": "assistent",
                "content": summary
            })
        if choice == "3":
            msgs.append({
                "role": "user",
                "content": thrd_choice
            })
            res = client.chat.completions.create(
                model=os.getenv("MODEL"),
                messages=msgs
            )
            response = res.choices[0].message.content
            print(response)
            msgs.append({
                "role": "assitant",
                "content": response
            })
        elif choice == "2":
            print(summary)
    return summary

def ai_session_to_read_file(filename: str, client: OpenAI):
    print("This tool allows to perform certain operation in file: ")
    msgs = []
    summary = ""
    while True:
        print("1. Open text file and Display Contents!")
        print("2. Summerise content of the text file!")
        print("3. Answer any other questions related to the Content!")
        user_input = input("Enter your choice(1,2,..) or 'Q' to exit:")
        if user_input == "Q" or user_input == "q":
            print("Bye There")
            break
        if user_input not in ["1", "2" , "3"]:
            print("Invalid Input. Please provide a choice: 1, 2 or 3")
            continue
        third_choice = ""
        if user_input == "3":
            ch = input("Please enter your query")
            if len(ch) == 0:
                print("Please enter a valid query")
                continue
            third_choice = ch
        summary = user_choice_processing(filename, user_input, client, summary, third_choice, msgs)

if __name__ == "__main__":
    client = connect_client()
    ai_session_to_read_file("/Users/sachetwasti/ai-agents-dev/Day06/notes.txt", client=client)
    client.close()
        