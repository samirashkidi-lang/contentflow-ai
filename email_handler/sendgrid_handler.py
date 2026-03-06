from sendgrid import SendGridAPIClient
from sendgrid.helpers.mail import Mail
from config import SENDGRID_API_KEY, FROM_EMAIL, FROM_NAME, BUSINESS_NAME, APP_URL

def send_email(to_email: str, subject: str, body: str, html: bool = False) -> bool:
    try:
        if not html:
            body = body.replace('\n', '<br>')
            body = f"<p>{body}</p><br><small><a href='{APP_URL}/unsubscribe?email={to_email}'>Unsubscribe</a></small>"

        message = Mail(
            from_email=(FROM_EMAIL, FROM_NAME),
            to_emails=to_email,
            subject=subject,
            html_content=body
        )
        sg = SendGridAPIClient(SENDGRID_API_KEY)
        sg.send(message)
        return True
    except Exception as e:
        print(f"Email error: {e}")
        return False

def send_welcome_email(to_email: str, name: str, plan: str) -> bool:
    subject = f"Welcome to {BUSINESS_NAME}! Your account is ready"
    body = f"""
<h2>Welcome to {BUSINESS_NAME}, {name}!</h2>
<p>Your <strong>{plan.title()} Plan</strong> is now active.</p>
<p>Here's how to get started:</p>
<ol>
<li>Log into your dashboard at <a href="{APP_URL}/dashboard">{APP_URL}/dashboard</a></li>
<li>Submit your first content request</li>
<li>Receive your content within 48 hours</li>
</ol>
<p>Need help? Just reply to this email or use the support chat in your dashboard.</p>
<p>Best,<br>The {BUSINESS_NAME} Team</p>
"""
    return send_email(to_email, subject, body, html=True)

def send_job_complete_email(to_email: str, name: str, job_type: str, dashboard_url: str) -> bool:
    subject = f"Your {job_type} is ready!"
    body = f"""
<h2>Your content is ready, {name}!</h2>
<p>Your <strong>{job_type}</strong> has been completed and is ready to download.</p>
<p><a href="{dashboard_url}" style="background:#4F46E5;color:white;padding:12px 24px;border-radius:6px;text-decoration:none;">View Your Content</a></p>
<p>Best,<br>The {BUSINESS_NAME} Team</p>
"""
    return send_email(to_email, subject, body, html=True)

def send_outreach_email(to_email: str, subject: str, body: str) -> bool:
    return send_email(to_email, subject, body)
