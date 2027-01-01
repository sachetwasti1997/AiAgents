from state import *
import ast

async def run_agent_loop(
        user_req, planner, execute_action, format_answer, tools, client, openAI_model, tool_registry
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
        mcp_client = None
        for entry in tool_registry.values():
            if entry["tool"] == action["tool"]:
                mcp_client = entry["client"]
        # if action != "FINISH":
            # action_obj = ast.literal_eval(action)
            # print(f"Palnned for following action {action["tool"]}")
        next_step(state)
        if action["tool"] == "FINISH":
            print("Generating user output!")
            answer = format_answer(state, openAI_model, client)
            print(answer)
            finish(state, answer)
            break
        args = {}
        for key, value in action["arguments"].items():
            args[key] = value
        observation = await execute_action(tool_registry, action["tool"], args)
        record_observation(state, action, observation)
        add_action(
            state,
            action
        ) 