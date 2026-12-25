from state import *
import ast

async def run_agent_loop(
        user_req, planner, execute_action, format_answer, tools, client, openAI_model, mcp_client
):
    state = create_state(user_request=user_req)
    # print                           (f"USER REQUEST: {user_req}")
    # print(f"PLANNER: {planner}")
    # print(f"EXECUTE_ACTIONS: {execute_action}")
    # print(f"FORMAT ANSWER: {format_answer}")
    # print(f"TOOLS {tools}")
    # print(f"OPEN AI CLIENT {client}")
    # print(f"MODEL: {openAI_model}")         
    while can_continue(state):
        action = planner(state, tools, client, openAI_model)
        print(action)
        if action != "FINISH":
            action_obj = ast.literal_eval(action)
            print(f"Palnned for following action {action_obj["task_selected"]}")
        next_step(state)
        if action == "FINISH":
            print("Generating user output!")
            answer = format_answer(state, openAI_model, client)
            print(answer)
            finish(state, answer)
            break
        observation = await execute_action(action_obj["tool_selected"], state, mcp_client)
        record_observation(state, action, observation)
        add_action(
            state,
            action
        ) 