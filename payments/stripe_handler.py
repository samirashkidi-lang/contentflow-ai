import stripe
from config import STRIPE_SECRET_KEY, STRIPE_WEBHOOK_SECRET, APP_URL, PLANS

stripe.api_key = STRIPE_SECRET_KEY

def create_checkout_session(plan: str, customer_email: str) -> str:
    plan_data = PLANS.get(plan)
    if not plan_data:
        raise ValueError(f"Invalid plan: {plan}")

    session = stripe.checkout.Session.create(
        payment_method_types=["card"],
        mode="subscription",
        customer_email=customer_email,
        line_items=[{"price": plan_data["price_id"], "quantity": 1}],
        success_url=f"{APP_URL}/payment/success?session_id={{CHECKOUT_SESSION_ID}}",
        cancel_url=f"{APP_URL}/pricing",
        metadata={"plan": plan}
    )
    return session.url

def create_customer(email: str, name: str) -> str:
    customer = stripe.Customer.create(email=email, name=name)
    return customer.id

def cancel_subscription(subscription_id: str) -> bool:
    try:
        stripe.Subscription.cancel(subscription_id)
        return True
    except Exception as e:
        print(f"Cancel error: {e}")
        return False

def construct_webhook_event(payload: bytes, sig_header: str):
    return stripe.Webhook.construct_event(payload, sig_header, STRIPE_WEBHOOK_SECRET)
