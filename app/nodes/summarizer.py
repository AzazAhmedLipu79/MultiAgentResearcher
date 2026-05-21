from app.prompts import SUMMARIZER_PROMPT
from app.state import ResearchState


def summarizer_node(state: ResearchState, llm) -> dict:
    prompt = f"""
{SUMMARIZER_PROMPT}

Research Notes:
{state['research_notes']}
""".strip()

    response = llm.invoke(prompt)
    return {"summary": response.content}