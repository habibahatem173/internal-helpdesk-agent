from src.agent.state import AgentState
from src.agent.llm import get_llm
import re, json



def _extract_json(text: str):
    m = re.search(r"\{.*\}", text, re.S)
    return json.loads(m.group(0)) if m else {}

def critic(state: AgentState):
    prompt = (
            "You are a strict reviewer. Score the findings for completeness vs the goal.\n"
            'Return ONLY JSON: {"score": <0..1 float>, "gaps": "<one sentence>"}.\n'
            f"Goal: {state['request']}\nFindings: {state['findings'].chunks}\n"
        )

    try:
        llm = get_llm()
        data = _extract_json(llm.invoke(prompt).content)
        score = float(data.get("score", 0.5))
        gaps = str(data.get("gaps", ""))
    except Exception:
        score, gaps = 0.5, "Could not parse critic output; treat as incomplete."

    print(f"\U0001F9D0 Critic -> quality_score = {round(score,2)}" + (f' | gap: {gaps[:100]}' if gaps else ""))
    return {"quality_score": score, "critique": gaps}

