from llm import call_llm

messages = [
    {
        "role": "user",
        "content": "Explain in one sentence what an AI agent is."
    }
]

try:
    result = call_llm(messages)
    print(result)
except RuntimeError as e:
    print("Agent could not contact the LLM.")
    print("Reason:", e)
