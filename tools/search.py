from tavily import TavilyClient
from config import TAVILY_API_KEY

client = TavilyClient(api_key=TAVILY_API_KEY)

def search_web(query: str, max_results: int = 5) -> str:
    try:
        results = client.search(query=query, max_results=max_results)
        output = []
        for r in results.get("results", []):
            output.append(f"Title: {r['title']}\nURL: {r['url']}\nContent: {r['content']}\n")
        return "\n".join(output) if output else "No results found."
    except Exception as e:
        return f"Search error: {str(e)}"

def search_leads(niche: str, location: str = "") -> list:
    query = f"{niche} businesses {location} contact email site:linkedin.com OR site:yelp.com OR site:google.com"
    try:
        results = client.search(query=query, max_results=10)
        leads = []
        for r in results.get("results", []):
            leads.append({
                "title": r.get("title", ""),
                "url": r.get("url", ""),
                "content": r.get("content", "")
            })
        return leads
    except Exception as e:
        return []
