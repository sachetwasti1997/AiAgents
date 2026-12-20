from datetime import datetime
from random import randint
import secrets
import string

def get_current_time():
    now = datetime.now()
    year = now.year
    month = now.month
    day = now.day
    hour = now.hour
    mins = now.minute
    sec = now.second
    return f"{year}-{month}-{day} {hour}-{mins}-{sec}"  

def roll_dice():
    return randint(1, 6)

def create_password(length=12):
    characters = (
        string.ascii_letters+
        string.digits+
        string.punctuation
    )
    password = ""
    for _ in range(length):
        password += secrets.choice(characters)
    return password

def read_text_file(filename):
    try:
        with open(filename, "r") as file:
            return file.read()
    except FileNotFoundError:
        return "Error: File Not Found"