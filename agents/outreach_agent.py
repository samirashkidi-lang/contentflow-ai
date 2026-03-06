from llm import get_llm
from tools.search import search_leads
from config import BUSINESS_NAME, APP_URL

def find_leads(niche: str, location: str = "", count: int = 10) -> list:
    raw_leads = search_leads(niche, location)
    llm = get_llm(temperature=0.2)

    leads = []
    for lead in raw_leads[:count]:
        prompt = f"""Extract business contact info from this search result.

Title: {lead['title']}
URL: {lead['url']}
Content: {lead['content']}

Extract and return ONLY a JSON object with these fields (use null if not found):
{{"business_name": "", "website": "", "email": "", "description": ""}}

Return only the JSON, nothing else."""

        try:
            response = llm.invoke(prompt)
            import json
            data = json.loads(response.content.strip())
            if data.get("website") or data.get("email"):
                leads.append(data)
        except:
            pass

    return leads

def write_outreach_email(business_name: str, business_description: str = "", follow_up: bool = False) -> dict:
    llm = get_llm(temperature=0.7)

    if follow_up:
        prompt = f"""Write a short, friendly follow-up cold email for {business_name}.

We offer AI-powered content writing services at {BUSINESS_NAME}.
This is a follow-up to our first email sent 3 days ago.

Requirements:
- Very short (3-4 sentences max)
- Reference the previous email briefly
- Create urgency with a limited offer
- Include a clear CTA

Return JSON: {{"subject": "", "body": ""}}"""
    else:
        prompt = f"""Write a personalized cold outreach email to {business_name}.

Business: {business_description or "a local business"}
Our service: AI-powered content writing — blogs, social media, SEO

Requirements:
- Personalized opening referencing their business
- Clear value proposition (save time, get more traffic)
- Social proof (mention we serve 100+ businesses)
- Soft CTA (free trial or free sample post)
- Professional but conversational tone
- Under 150 words

Return JSON: {{"subject": "", "body": ""}}
Return only the JSON, nothing else."""

    try:
        import json
        response = llm.invoke(prompt)
        return json.loads(response.content.strip())
    except:
        return {
            "subject": f"Free content sample for {business_name}",
            "body": f"Hi,\n\nI help businesses like {business_name} get more traffic with AI-powered blog posts and social media content.\n\nCan I send you a free sample post?\n\nBest,\n{BUSINESS_NAME} Team\n\nUnsubscribe: {APP_URL}/unsubscribe"
        }
