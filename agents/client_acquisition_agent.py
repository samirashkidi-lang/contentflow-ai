import json
import re
from datetime import datetime, timedelta
from llm import get_llm
from tools.search import search_web
from tools.scraper import scrape_url
from database import SessionLocal, Lead
from email_handler.sendgrid_handler import send_outreach_email
from config import BUSINESS_NAME, APP_URL

# ── STEP 1: Find businesses that need content ────────────────────
def find_potential_clients(niche: str, location: str = "", count: int = 20) -> list:
    llm = get_llm(temperature=0.2)

    queries = [
        f"{niche} business blog website {location}",
        f"{niche} company \"contact us\" email {location}",
        f"{niche} small business owner {location} site:linkedin.com",
        f"best {niche} businesses {location} need content marketing",
    ]

    all_results = []
    for query in queries:
        results = search_web(query, max_results=5)
        all_results.append(results)

    combined = "\n".join(all_results)

    prompt = f"""You are a lead generation expert. Extract potential business leads from this search data.

Search Data:
{combined[:4000]}

Extract up to {count} unique businesses. For each one return a JSON array:
[
  {{
    "business_name": "name of business",
    "website": "their website url",
    "email": "their email if found, else null",
    "niche": "{niche}",
    "description": "one sentence about their business"
  }}
]

Only include real businesses with a website. Return ONLY the JSON array, nothing else."""

    try:
        response = llm.invoke(prompt)
        content = response.content.strip()
        # Extract JSON from response
        match = re.search(r'\[.*\]', content, re.DOTALL)
        if match:
            leads = json.loads(match.group())
            return [l for l in leads if l.get("website")]
    except Exception as e:
        print(f"Lead extraction error: {e}")
    return []

# ── STEP 2: Find email from website ─────────────────────────────
def find_email_from_website(website: str, business_name: str) -> str:
    try:
        content = scrape_url(website)
        # Look for email pattern
        emails = re.findall(r'[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}', content)
        # Filter out common non-contact emails
        filtered = [e for e in emails if not any(x in e.lower() for x in ['example', 'test', 'placeholder', 'sentry', 'noreply'])]
        if filtered:
            return filtered[0]
    except:
        pass

    # Try contact page
    try:
        contact_url = website.rstrip('/') + '/contact'
        content = scrape_url(contact_url)
        emails = re.findall(r'[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}', content)
        filtered = [e for e in emails if not any(x in e.lower() for x in ['example', 'test', 'noreply'])]
        if filtered:
            return filtered[0]
    except:
        pass

    return None

# ── STEP 3: Write personalized email ─────────────────────────────
def write_personalized_email(business_name: str, website: str, description: str, niche: str, is_followup: bool = False) -> dict:
    llm = get_llm(temperature=0.8)

    if is_followup:
        prompt = f"""Write a short friendly follow-up cold email for {business_name} ({niche} business).

We offer AI content writing at {BUSINESS_NAME} - blogs, social media, SEO.
This is follow-up #2, sent 3 days after first email.

Rules:
- Max 4 sentences
- Reference previous email briefly
- Offer something free (free blog post sample)
- One clear CTA
- Sound human, not salesy

Return JSON only: {{"subject": "", "body": ""}}"""
    else:
        # Scrape their website for personalization
        try:
            site_content = scrape_url(website)[:1000]
        except:
            site_content = description

        prompt = f"""Write a highly personalized cold outreach email to {business_name}.

Their business: {description}
Their website content: {site_content[:500]}
Niche: {niche}

Our service: {BUSINESS_NAME} - AI-powered content writing
- Blog posts, social media, SEO analysis
- Delivered in 48 hours
- Starting at $99/month
- Free sample post offer

Rules:
- Reference something SPECIFIC about their business in the opening
- Show you understand their industry
- Clear value: save time + get more traffic
- Offer a FREE sample blog post (no strings attached)
- Under 150 words
- Sound like a real human, not a robot
- Include this CTA: reply to claim free blog post

Return JSON only: {{"subject": "", "body": ""}}"""

    try:
        response = llm.invoke(prompt)
        content = response.content.strip()
        match = re.search(r'\{.*\}', content, re.DOTALL)
        if match:
            return json.loads(match.group())
    except Exception as e:
        print(f"Email writing error: {e}")

    # Fallback email
    return {
        "subject": f"Free blog post for {business_name}?",
        "body": f"""Hi there,

I help {niche} businesses like {business_name} get more website traffic with AI-powered blog posts and social media content.

I'd love to send you a FREE sample blog post — no strings attached — so you can see the quality before committing to anything.

Interested? Just reply "yes" and I'll have it ready within 48 hours.

Best,
{BUSINESS_NAME} Team

P.S. We work with 100+ businesses. Plans start at $99/month.

Unsubscribe: {APP_URL}/unsubscribe"""
    }

# ── STEP 4: Save lead to database ────────────────────────────────
def save_lead(business_name: str, email: str, website: str, niche: str, description: str) -> bool:
    db = SessionLocal()
    try:
        existing = db.query(Lead).filter(Lead.email == email).first()
        if existing:
            return False
        lead = Lead(
            email=email,
            business=business_name,
            website=website,
            status="new"
        )
        db.add(lead)
        db.commit()
        return True
    except:
        return False
    finally:
        db.close()

# ── MASTER FUNCTION: Run full acquisition campaign ───────────────
def run_acquisition_campaign(niches: list = None, location: str = "", daily_limit: int = 50) -> dict:
    if not niches:
        niches = [
            "restaurant", "real estate agent", "fitness gym",
            "dental clinic", "law firm", "e-commerce store",
            "hair salon", "accounting firm", "marketing agency",
            "construction company"
        ]

    results = {
        "leads_found": 0,
        "emails_found": 0,
        "emails_sent": 0,
        "errors": 0
    }

    sent_count = 0

    for niche in niches:
        if sent_count >= daily_limit:
            break

        print(f"Searching for {niche} leads...")
        leads = find_potential_clients(niche, location, count=10)

        for lead in leads:
            if sent_count >= daily_limit:
                break

            business_name = lead.get("business_name", "")
            website = lead.get("website", "")
            description = lead.get("description", "")
            email = lead.get("email")

            if not email and website:
                print(f"Finding email for {business_name}...")
                email = find_email_from_website(website, business_name)

            if not email:
                results["errors"] += 1
                continue

            results["leads_found"] += 1
            results["emails_found"] += 1

            # Save to database
            is_new = save_lead(business_name, email, website, niche, description)
            if not is_new:
                continue  # Already contacted

            # Write personalized email
            print(f"Writing email for {business_name}...")
            email_data = write_personalized_email(business_name, website, description, niche)

            # Send email
            sent = send_outreach_email(email, email_data["subject"], email_data["body"])
            if sent:
                results["emails_sent"] += 1
                sent_count += 1
                print(f"Email sent to {business_name} ({email})")

                # Update lead status in DB
                db2 = SessionLocal()
                lead_db = db2.query(Lead).filter(Lead.email == email).first()
                if lead_db:
                    lead_db.status = "emailed"
                    lead_db.email_count = 1
                    lead_db.last_emailed = datetime.now()
                    db2.commit()
                db2.close()
            else:
                print(f"Failed to send to {email}")
                results["errors"] += 1

    print(f"\nCampaign complete: {results}")
    return results

# ── FOLLOW-UP CAMPAIGN ───────────────────────────────────────────
def run_followup_campaign() -> dict:
    db = SessionLocal()
    results = {"followups_sent": 0, "errors": 0}

    try:
        three_days_ago = datetime.utcnow() - timedelta(days=3)
        leads = db.query(Lead).filter(
            Lead.status == "emailed",
            Lead.email_count == 1,
            Lead.last_emailed <= three_days_ago
        ).limit(20).all()

        for lead in leads:
            email_data = write_personalized_email(
                lead.business or "there",
                lead.website or "",
                "",
                "business",
                is_followup=True
            )
            sent = send_outreach_email(lead.email, email_data["subject"], email_data["body"])
            if sent:
                lead.email_count = 2
                lead.last_emailed = datetime.utcnow()
                lead.status = "followed_up"
                db.commit()
                results["followups_sent"] += 1
            else:
                results["errors"] += 1
    finally:
        db.close()

    return results
