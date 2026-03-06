from llm import get_llm
from tools.search import search_web
from tools.scraper import scrape_url

def analyze_seo(website_url: str, target_keyword: str = "") -> str:
    llm = get_llm(temperature=0.3)
    page_content = scrape_url(website_url)
    competitor_data = search_web(f"{target_keyword} best ranking websites SEO strategy")

    prompt = f"""You are an expert SEO analyst. Analyze this website and provide a detailed SEO report.

Website: {website_url}
Target Keyword: {target_keyword}

Page Content:
{page_content[:3000]}

Competitor Analysis:
{competitor_data[:2000]}

Provide a comprehensive SEO report including:
1. Current SEO Score (0-100)
2. Title & Meta Description Analysis
3. Keyword Usage Analysis
4. Content Quality Score
5. Top 10 Specific Improvements (prioritized)
6. Competitor Insights
7. 30-day Action Plan

Be specific, actionable, and professional."""

    response = llm.invoke(prompt)
    return response.content

def find_keywords(niche: str, count: int = 20) -> str:
    llm = get_llm(temperature=0.3)
    search_results = search_web(f"best keywords for {niche} high traffic low competition")

    prompt = f"""You are an SEO keyword research expert.

Niche: {niche}
Research Data: {search_results}

Generate {count} high-value keywords including:
- Primary keywords (high volume)
- Long-tail keywords (easier to rank)
- Question-based keywords
- Commercial intent keywords

For each keyword provide: search intent, difficulty (1-10), estimated monthly searches, and content idea.

Format as a clean table."""

    response = llm.invoke(prompt)
    return response.content
