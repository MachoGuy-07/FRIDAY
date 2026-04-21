from ddgs import DDGS

def search_web(query: str, max_results: int = 4) -> list[dict]:
    """
    Searches DuckDuckGo for a query.
    Returns a list of dicts with 'title', 'body', and 'href' keys.
    No API key needed.
    """
    try:
        with DDGS() as ddgs:
            results = list(ddgs.text(query, max_results=max_results))
        return results
    except Exception as e:
        print(f"[Web Search Error] {e}")
        return []

def search_news(query: str = "", max_results: int = 5) -> list[dict]:
    """
    Searches DuckDuckGo News for recent articles.
    If no query given, returns top general news.
    """
    try:
        with DDGS() as ddgs:
            results = list(ddgs.news(query or "top news today", max_results=max_results))
        return results
    except Exception as e:
        print(f"[News Search Error] {e}")
        return []

def format_search_results(results: list[dict]) -> str:
    """Formats search results into a readable text block for the AI."""
    if not results:
        return "No results found."
    
    lines = []
    for i, r in enumerate(results, 1):
        title = r.get("title", "")
        body = r.get("body", r.get("excerpt", ""))
        lines.append(f"[Result {i}] {title}: {body}")
    
    return "\n".join(lines)


if __name__ == "__main__":
    # Quick test
    results = search_web("India weather today")
    print(format_search_results(results))
