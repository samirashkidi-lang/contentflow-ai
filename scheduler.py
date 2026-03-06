from apscheduler.schedulers.background import BackgroundScheduler
from apscheduler.triggers.cron import CronTrigger
from database import SessionLocal, User, Job, Lead
from datetime import datetime, timedelta
import logging

logger = logging.getLogger(__name__)

def process_pending_jobs():
    from agents.content_agent import write_blog_post, write_social_posts
    from agents.seo_agent import analyze_seo
    from agents.research_agent import generate_market_report
    from email_handler.sendgrid_handler import send_job_complete_email
    from config import APP_URL

    db = SessionLocal()
    try:
        pending = db.query(Job).filter(Job.status == "pending").limit(5).all()
        for job in pending:
            job.status = "running"
            db.commit()
            try:
                if job.job_type == "blog":
                    result = write_blog_post(job.topic)
                elif job.job_type == "social":
                    result = write_social_posts(job.topic)
                elif job.job_type == "seo":
                    result = analyze_seo(job.topic)
                elif job.job_type == "research":
                    result = generate_market_report(job.topic)
                else:
                    result = "Unknown job type"

                job.result = result
                job.status = "done"
                job.completed_at = datetime.utcnow()
                db.commit()

                user = db.query(User).filter(User.id == job.user_id).first()
                if user:
                    send_job_complete_email(
                        user.email, user.name,
                        job.job_type.title(),
                        f"{APP_URL}/dashboard"
                    )
            except Exception as e:
                job.status = "failed"
                job.result = str(e)
                db.commit()
                logger.error(f"Job {job.id} failed: {e}")
    finally:
        db.close()

def run_outreach():
    from agents.outreach_agent import find_leads, write_outreach_email
    from email_handler.sendgrid_handler import send_outreach_email

    db = SessionLocal()
    try:
        new_leads = db.query(Lead).filter(Lead.status == "new").limit(20).all()
        for lead in new_leads:
            if not lead.email or "@" not in lead.email:
                continue
            email_data = write_outreach_email(
                lead.business or lead.email,
                lead.business or ""
            )
            sent = send_outreach_email(lead.email, email_data["subject"], email_data["body"])
            if sent:
                lead.status = "emailed"
                lead.email_count = 1
                lead.last_emailed = datetime.utcnow()
                db.commit()

        three_days_ago = datetime.utcnow() - timedelta(days=3)
        follow_ups = db.query(Lead).filter(
            Lead.status == "emailed",
            Lead.email_count == 1,
            Lead.last_emailed <= three_days_ago
        ).limit(10).all()

        for lead in follow_ups:
            email_data = write_outreach_email(lead.business or lead.email, follow_up=True)
            sent = send_outreach_email(lead.email, email_data["subject"], email_data["body"])
            if sent:
                lead.email_count = 2
                lead.last_emailed = datetime.utcnow()
                db.commit()
    finally:
        db.close()

def run_client_acquisition():
    from agents.client_acquisition_agent import run_acquisition_campaign, run_followup_campaign
    logger.info("Starting client acquisition campaign...")
    run_acquisition_campaign(daily_limit=50)
    run_followup_campaign()
    logger.info("Client acquisition campaign complete")

def start_scheduler():
    scheduler = BackgroundScheduler()
    scheduler.add_job(process_pending_jobs, CronTrigger(minute="*/5"))
    scheduler.add_job(run_client_acquisition, CronTrigger(hour=9, minute=0))
    scheduler.start()
    logger.info("Scheduler started")
    return scheduler
