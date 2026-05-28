import sys
from ddgs import DDGS


def web_search(query: str, max_results: int = 5) -> str:
    if not query or not isinstance(query, str):
        return "Error: No search query provided."

    query = query.strip()
    if not query:
        return "Error: Empty search query."

    try:
        with DDGS() as ddgs:
            results = ddgs.text(query, max_results=max_results)

        if not results:
            return f"No results found for: '{query}'"

        parts = []
        for r in results:
            title = r.get("title", "").strip()
            body = r.get("body", "").strip()
            url = r.get("href", "")
            if body:
                parts.append(f"{title}\n{body}\nSource: {url}")

        return "\n\n".join(parts) if parts else f"No results found for: '{query}'"

    except Exception as e:
        return f"Search error: {e}"


# ====================== Command-line usage ======================
# if __name__ == "__main__":
#     if len(sys.argv) > 1:
#         query = " ".join(sys.argv[1:])
#     else:
#         query = input("Enter search query: ").strip()

#     print(f"Query: {query}\n")
#     print(web_search(query))
