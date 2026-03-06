from firecrawl import FirecrawlApp
from config import FIRECRAWL_API_KEY

app = FirecrawlApp(api_key=FIRECRAWL_API_KEY)

def scrape_url(url: str) -> str:
    try:
        result = app.scrape_url(url, formats=["markdown"])
        return result.get("markdown", "Could not scrape page.")
    except Exception as e:
        return f"Scrape error: {str(e)}"
