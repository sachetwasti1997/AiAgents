def create_state(user_request, max_steps = 10):
    return {
        "user_request": user_request,
        "max_attempts": max_steps,
        "tasks": [],
        "results": [],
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

def add_task(state, task):
    state["tasks"].append({
        "task": task,
        "state": "pending"
    })

def complete_task(state, task):
    for item in state["tasks"]:
        if item["task"] == task:
            item["state"] = "completed"
            return

def add_result(state, result):
    state["results"].append(result)

def get_pending_tasks(state):
    return [item["task"] for item in state["tasks"] if item["state"] == "pending"]

def all_task_completed(state):
    return [item["task"] for item in state["tasks"] if item["state"] == "completed"]

def next_step(step):
    step["current_step"] += 1