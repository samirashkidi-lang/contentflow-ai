from llm import get_llm
from config import BUSINESS_NAME, PLANS

def handle_support(message: str, user_plan: str = "starter", user_name: str = "") -> str:
    llm = get_llm(temperature=0.5)

    plan_info = PLANS.get(user_plan, PLANS["starter"])

    prompt = f"""You are a friendly, professional customer support agent for {BUSINESS_NAME}.

Customer Name: {user_name or "Valued Customer"}
Their Plan: {plan_info['name']} (${plan_info['price']}/month) - {plan_info['description']}

Customer Message: {message}

Company Policies:
- Refunds available within 7 days if no work delivered
- Content delivered within 48 hours of request
- Revisions: 2 free revisions per piece
- Cancel anytime, no questions asked
- Upgrade/downgrade plan anytime

Respond in a helpful, empathetic, and professional tone.
- If they want a refund: acknowledge and tell them it will be processed in 3-5 business days
- If they have a complaint: apologize sincerely and offer a solution
- If they want to cancel: acknowledge, offer to pause instead, but respect their decision
- If technical issue: reassure and say team is on it within 2 hours
- Keep response concise and solution-focused

Your response:"""

    response = llm.invoke(prompt)
    return response.content

def classify_ticket(message: str) -> str:
    llm = get_llm(temperature=0)
    prompt = f"""Classify this support message into one category.
Message: {message}
Categories: refund, complaint, cancel, upgrade, technical, question, other
Reply with just the category word."""
    response = llm.invoke(prompt)
    return response.content.strip().lower()
