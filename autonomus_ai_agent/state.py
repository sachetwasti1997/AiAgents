def create_state(user_request, max_steps = 10):
    return {
        "user_request": user_request,
        "max_attempts": max_steps,
        "current_step": 0,
        "actions": [],
        "observations": [],
        "finished": False,
        "final_answer": "               "
    }

def add_action(state, action: str):
    state["actions"].append(action)

def record_observation(state, action: str, result: str):
    state["observations"].append({
        "step": state["current_step"],
        "action": action,
        "observation": result
    })

def next_step(state):
    state["current_step"] += 1

def can_continue(state):
    return not state["finished"] and state["current_step"] < state["max_attempts"]

def finish(state, answer):
    state["final_answer"] = answer
    state["finished"] = True