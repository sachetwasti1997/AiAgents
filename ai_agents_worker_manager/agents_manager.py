from openai import OpenAI
from dotenv import load_dotenv
import os

from coding_agent import write_code
from research_agent import research
from reviewer_agent import review
from state import create_state

load_dotenv()

def connect_client():
    client = OpenAI(
        base_url=os.getenv("BASE_URL"),
        api_key=os.getenv("API_KEY")
    )
    return client

def choose_worker(state):
    MAX_REVISION = 3
    prompt = f"""
        You are a Manager Agent.
        Your job is to decide which worker agent should act NEXT.
        Original Task: {state["task"]}
        Research: {state["research"]}
        Code: {state["code"]}
        Review: {state["review"]}
        History: {state["history"]}
        Revisions Done So Far: {state["revisions"]}
        Max Revisions Allowed: {MAX_REVISION}
        Available Workers:
        research
        coding
        review
        1. Choose research if ressearch is needed and has not been completed
        2. Choose coding when research is completed but coding is not available
        3. Choose review when code is available and but review is not available
        4. If the review status is "needs_revision" choose `coding` again, to revise the code produced.
        5. If the previous review requested revision and new code has been generated, choose review again
        6. Choose finish when research, code and review are all completed.
        7. Choose finish if `Revisions Done So Far` exceeds `Max Revisions Allowed` by 2
        Return only one of the following words
        research
        coding 
        review
        finish
    """
    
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
    
        
    return res.choices[0].message.content.strip().lower()

def run_manager(task):
    state = create_state(task)
    while True:
        worker = choose_worker(state)
        print(f"worker choosed {worker}")
        if worker == "research":
            print("Started Research for User's Request")
            research_result = research(task)
            state["research"] = research_result
            state["history"].append("research")
        elif worker == "coding":
            print("Started Producing code for User's Request")
            coding_result = write_code(task, state["research"], state["review"])
            state["code"] = coding_result
            state["history"].append("coding")
        elif worker == "review":
            print("Started Review of code generated")
            review_result = review(task, state["code"])
            state["review"] = review_result
            state["history"].append("review")
            state["revisions"] += 1 
        elif worker == "finish":
            break
    return state