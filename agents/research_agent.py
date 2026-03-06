from llm import get_llm
from tools.search import search_web
from tools.scraper import scrape_url

def generate_market_report(topic: str, industry: str = "") -> str:
    llm = get_llm(temperature=0.3)
    research1 = search_web(f"{topic} market research trends 2024 2025")
    research2 = search_web(f"{topic} {industry} statistics data analysis")
    research3 = search_web(f"{topic} competitors market share")

    prompt = f"""You are a professional market research analyst. Create a comprehensive market research report.

Topic: {topic}
Industry: {industry}

Research Data:
{research1}

{research2}

{research3}

Write a professional market research report including:
1. Executive Summary
2. Market Overview & Size
3. Key Trends (2024-2025)
4. Competitive Landscape
5. Target Audience Analysis
6. Opportunities & Threats
7. Recommendations
8. Conclusion

Make it professional, data-driven, and actionable. Minimum 1500 words."""

    response = llm.invoke(prompt)
    return response.content

def competitor_analysis(competitor_url: str, your_niche: str) -> str:
    llm = get_llm(temperature=0.3)
    page = scrape_url(competitor_url)
    extra = search_web(f"{competitor_url} reviews pricing customers")

    prompt = f"""Analyze this competitor and provide actionable insights.

Competitor: {competitor_url}
Your Niche: {your_niche}

Competitor Content:
{page[:3000]}

Additional Data:
{extra[:2000]}

Provide:
1. Business Model Analysis
2. Pricing Strategy
3. Content & Marketing Strategy
4. Strengths & Weaknesses
5. How to Beat Them
6. Opportunities They're Missing

Be strategic and specific."""

    response = llm.invoke(prompt)
    return response.content
