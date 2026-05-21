from typing import List, TypedDict


class ResearchState(TypedDict):
    topic: str
    source_dump: str
    research_notes: str
    summary: str
    checked_summary: str
    final_report: str
    warnings: List[str]