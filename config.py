import os
from dotenv import load_dotenv

load_dotenv()

# ── SWITCH PROVIDER HERE ──────────────────────────────
PROVIDER = os.getenv("PROVIDER", "anthropic")
MODEL    = os.getenv("MODEL", "claude-sonnet-4-6")
# ─────────────────────────────────────────────────────

ANTHROPIC_API_KEY  = os.getenv("ANTHROPIC_API_KEY")
OPENAI_API_KEY     = os.getenv("OPENAI_API_KEY")
TAVILY_API_KEY     = os.getenv("TAVILY_API_KEY")
FIRECRAWL_API_KEY  = os.getenv("FIRECRAWL_API_KEY")

STRIPE_SECRET_KEY        = os.getenv("STRIPE_SECRET_KEY")
STRIPE_WEBHOOK_SECRET    = os.getenv("STRIPE_WEBHOOK_SECRET")
STRIPE_STARTER_PRICE_ID  = os.getenv("STRIPE_STARTER_PRICE_ID")
STRIPE_GROWTH_PRICE_ID   = os.getenv("STRIPE_GROWTH_PRICE_ID")
STRIPE_AGENCY_PRICE_ID   = os.getenv("STRIPE_AGENCY_PRICE_ID")

SENDGRID_API_KEY = os.getenv("SENDGRID_API_KEY")
FROM_EMAIL       = os.getenv("FROM_EMAIL", "hello@contentflowai.com")
FROM_NAME        = os.getenv("FROM_NAME", "ContentFlow AI")

SECRET_KEY    = os.getenv("SECRET_KEY", "changeme")
APP_URL       = os.getenv("APP_URL", "http://localhost:8000")
BUSINESS_NAME = os.getenv("BUSINESS_NAME", "ContentFlow AI")

PLANS = {
    "starter": {
        "name": "Starter",
        "price": 99,
        "price_id": STRIPE_STARTER_PRICE_ID,
        "blogs_per_month": 8,
        "social_posts": 0,
        "seo_reports": 0,
        "description": "8 blog posts per month"
    },
    "growth": {
        "name": "Growth",
        "price": 299,
        "price_id": STRIPE_GROWTH_PRICE_ID,
        "blogs_per_month": 8,
        "social_posts": 20,
        "seo_reports": 1,
        "description": "8 blogs + 20 social posts + SEO analysis"
    },
    "agency": {
        "name": "Agency",
        "price": 599,
        "price_id": STRIPE_AGENCY_PRICE_ID,
        "blogs_per_month": 16,
        "social_posts": 60,
        "seo_reports": 4,
        "description": "Full content machine + market research"
    }
}
