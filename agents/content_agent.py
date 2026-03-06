from llm import get_llm
from tools.search import search_web

def write_blog_post(topic: str, business_name: str = "", tone: str = "professional") -> str:
    llm = get_llm(temperature=0.7)
    search_results = search_web(f"{topic} latest trends 2024")

    prompt = f"""You are an expert content writer. Write a high-quality, SEO-optimized blog post.

Topic: {topic}
{"Business: " + business_name if business_name else ""}
Tone: {tone}

Research data:
{search_results}

Requirements:
- 800-1200 words
- Include H2 and H3 headings
- SEO optimized with natural keyword usage
- Engaging introduction and strong conclusion
- Actionable tips where relevant
- Professional and human-sounding

Write the full blog post now:"""

    response = llm.invoke(prompt)
    return response.content

def write_social_posts(topic: str, platform: str = "all", count: int = 5) -> str:
    llm = get_llm(temperature=0.8)

    prompt = f"""You are a social media expert. Create {count} engaging social media posts about: {topic}

Platforms: {platform}

For each post include:
- The post text (platform-appropriate length)
- 5 relevant hashtags
- Best time to post

Format each post clearly numbered. Make them engaging, shareable, and professional."""

    response = llm.invoke(prompt)
    return response.content

def write_email_newsletter(topic: str, business_name: str = "") -> str:
    llm = get_llm(temperature=0.7)

    prompt = f"""Write a professional email newsletter about: {topic}
{"For business: " + business_name if business_name else ""}

Include:
- Catchy subject line
- Engaging preview text
- Main body with value
- Clear call to action
- Professional sign-off

Format it ready to send."""

    response = llm.invoke(prompt)
    return response.content
