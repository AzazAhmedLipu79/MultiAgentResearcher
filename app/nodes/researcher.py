from app.prompts import RESEARCHER_PROMPT
from app.state import ResearchState


def researcher_node(state: ResearchState, llm, source_dump: str, warnings: list[str]) -> dict:
    prompt = f"""
{RESEARCHER_PROMPT}

Topic:
{state['topic']}

Source Material:
{source_dump}
""".strip()

    response = llm.invoke(prompt)
    return {
        "source_dump": source_dump,
        "research_notes": response.content,
        "warnings": warnings,
    }