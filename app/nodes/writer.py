from app.prompts import WRITER_PROMPT
from app.state import ResearchState


def writer_node(state: ResearchState, llm) -> dict:
    prompt = f"""
{WRITER_PROMPT}

Topic:
{state['topic']}

Checked Summary:
{state['checked_summary']}
""".strip()

    response = llm.invoke(prompt)
    return {"final_report": response.content}