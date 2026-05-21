from app.prompts import FACT_CHECKER_PROMPT
from app.state import ResearchState


def fact_checker_node(state: ResearchState, llm) -> dict:
    prompt = f"""
{FACT_CHECKER_PROMPT}

Source Material:
{state['source_dump']}

Summary:
{state['summary']}
""".strip()

    response = llm.invoke(prompt)
    return {"checked_summary": response.content}