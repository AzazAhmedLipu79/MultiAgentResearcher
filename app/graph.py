from langgraph.graph import END, START, StateGraph

from app.llm import get_llm
from app.nodes.fact_checker import fact_checker_node
from app.nodes.researcher import researcher_node
from app.nodes.summarizer import summarizer_node
from app.nodes.writer import writer_node
from app.state import ResearchState
from app.tools import search_web


def build_graph(progress_callback=None):
    llm = get_llm()
    graph = StateGraph(ResearchState)

    def report(stage: str, status: str) -> None:
        if progress_callback:
            progress_callback(stage, status)

    def researcher(state: ResearchState) -> dict:
        report("researcher", "start")
        try:
            source_dump, warnings = search_web(state["topic"])
            result = researcher_node(state, llm, source_dump, warnings)
            report("researcher", "done")
            return result
        except Exception:
            report("researcher", "error")
            raise

    def summarizer(state: ResearchState) -> dict:
        report("summarizer", "start")
        try:
            result = summarizer_node(state, llm)
            report("summarizer", "done")
            return result
        except Exception:
            report("summarizer", "error")
            raise

    def fact_checker(state: ResearchState) -> dict:
        report("fact_checker", "start")
        try:
            result = fact_checker_node(state, llm)
            report("fact_checker", "done")
            return result
        except Exception:
            report("fact_checker", "error")
            raise

    def writer(state: ResearchState) -> dict:
        report("writer", "start")
        try:
            result = writer_node(state, llm)
            report("writer", "done")
            return result
        except Exception:
            report("writer", "error")
            raise

    graph.add_node("researcher", researcher)
    graph.add_node("summarizer", summarizer)
    graph.add_node("fact_checker", fact_checker)
    graph.add_node("writer", writer)

    graph.add_edge(START, "researcher")
    graph.add_edge("researcher", "summarizer")
    graph.add_edge("summarizer", "fact_checker")
    graph.add_edge("fact_checker", "writer")
    graph.add_edge("writer", END)

    return graph.compile()