from openai import OpenAI

def get_response(
    client: OpenAI,
    openai_model: str,
    roles_queries,
    temperature: int
):
    messages_list = []
    for key, value in roles_queries.items():
        messages_list.append({
            "role": key,
            "content": value
        })
    return client.chat.completions.create(
        model=openai_model,
        messages=messages_list,
        temperature=temperature
    ).choices[0].message.content
    
