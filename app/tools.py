import os

from tavily import TavilyClient


def search_web(topic: str) -> tuple[str, list[str]]:
    api_key = os.getenv("TAVILY_API_KEY", "").strip()
    if not api_key:
        warning = "TAVILY_API_KEY is not set. Live search is disabled, so outputs will rely on model knowledge only."
        fallback = f"No live sources were fetched for topic: {topic}\n\nWarning: {warning}"
        return fallback, [warning]

    client = TavilyClient(api_key=api_key)
    results = client.search(query=topic, max_results=5)

    chunks = []
    for item in results.get("results", []):
        title = item.get("title", "Untitled")
        url = item.get("url", "")
        content = item.get("content", "")
        chunks.append(f"Title: {title}\nURL: {url}\nContent: {content}")

    if not chunks:
        warning = "Live search returned no results."
        return f"No source results found for topic: {topic}", [warning]

    return "\n\n".join(chunks), []