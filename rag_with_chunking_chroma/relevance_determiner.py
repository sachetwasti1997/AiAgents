from openai import OpenAI
from ai_response_fetch import get_response

def re_ranker(
    model_openai: str,
    client: OpenAI,
    query: str,
    candidates,
    top_k: int = 5
):
    # print(f"{candidates}")
    scored = []
    for candidate in candidates:
        print("RERANKING")
        prompt = f"""
        
            You are a document relevance evaluator.
            You are provided with following user query,
            {query}
            Following is the text in question that answers the user query,
            {candidate["text"]}
            Give a relevance score from 0 to 100.
            100 = directly answers the question.
            0 = completly irrelevant
            Return only numbers
        
        """
        
        messages = {}
        messages["user"] = prompt
        score_text = get_response(client, model_openai, messages, 0)
        # score_text = response.choices[0].message.content

        try:
            score = float(score_text)
        except ValueError:
            print("The score is not a float value")
            score = 0

        scored.append({
            **candidate,
            "re_rank": score
        })
    # print(scored)
    scored.sort(key=lambda item: item["re_rank"], reverse=True)
    scored = scored[:top_k]
        # print(scored)
    return scored