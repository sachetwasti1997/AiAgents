from agents_manager import run_manager

def main():
    print("--"*50)
    print("MULTI AGENT AI SYSTEM!")
    print("--"*50)
    task = input ("\nEnter your task, that you want the AI to handle, press q to exit: ")

    state = run_manager(task)

    print(" RESEARCH ")
    print("--"*50)
    print(state["research"])
    
    print("\n"+"--"*50)
    print("CODE")
    print("--"*50)
    print(state["code"])
    
    print("\n"+"--"*50)
    print("REVIEW")
    print("--"*50)
    print(state["review"])
        

if __name__ == "__main__":
    main()

