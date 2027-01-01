from coding_agent import write_code
from research_agent import research
from reviewer_agent import review

def run_manager(task):
    print("\nManager -> Research Agent")

    research_result = research(task)

    print("\nManager -> Coding Agent")

    code_result = write_code(task, research_result)

    print("\nManager -> Review Agent")

    reviev_result = review(task, code_result)

    return {
        "research": research_result,
        "code": code_result,
        "review": reviev_result
    }