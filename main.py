from fastapi import FastAPI, Request, Depends, HTTPException, Form, Cookie
from fastapi.responses import HTMLResponse, RedirectResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session
from datetime import datetime
from typing import Optional
import os

from database import init_db, get_db, User, Job, Lead, SupportTicket
from auth import hash_password, verify_password, create_token, decode_token
from config import PLANS, BUSINESS_NAME, APP_URL
from scheduler import start_scheduler

app = FastAPI(title=BUSINESS_NAME)
app.mount("/static", StaticFiles(directory="static"), name="static")
templates = Jinja2Templates(directory="templates")

init_db()
scheduler = start_scheduler()

def get_current_user(request: Request, db: Session = Depends(get_db)) -> Optional[User]:
    token = request.cookies.get("token")
    if not token:
        return None
    try:
        data = decode_token(token)
        return db.query(User).filter(User.id == data["sub"]).first()
    except:
        return None

# ── LANDING PAGE ─────────────────────────────────────
@app.get("/", response_class=HTMLResponse)
async def landing(request: Request):
    return templates.TemplateResponse("landing.html", {"request": request, "plans": PLANS, "business": BUSINESS_NAME})

@app.get("/pricing", response_class=HTMLResponse)
async def pricing(request: Request):
    return templates.TemplateResponse("landing.html", {"request": request, "plans": PLANS, "business": BUSINESS_NAME})

# ── AUTH ─────────────────────────────────────────────
@app.get("/signup", response_class=HTMLResponse)
async def signup_page(request: Request):
    return templates.TemplateResponse("signup.html", {"request": request, "business": BUSINESS_NAME})

@app.post("/signup")
async def signup(request: Request, name: str = Form(...), email: str = Form(...),
                 password: str = Form(...), plan: str = Form("starter"), db: Session = Depends(get_db)):
    existing = db.query(User).filter(User.email == email).first()
    if existing:
        return templates.TemplateResponse("signup.html", {"request": request, "error": "Email already registered", "business": BUSINESS_NAME})

    user = User(email=email, name=name, password_hash=hash_password(password), plan=plan)
    db.add(user)
    db.commit()

    try:
        from email_handler.sendgrid_handler import send_welcome_email
        send_welcome_email(email, name, plan)
    except:
        pass

    token = create_token({"sub": user.id})
    response = RedirectResponse(url="/dashboard", status_code=302)
    response.set_cookie("token", token, httponly=True, max_age=604800)
    return response

@app.get("/login", response_class=HTMLResponse)
async def login_page(request: Request):
    return templates.TemplateResponse("login.html", {"request": request, "business": BUSINESS_NAME})

@app.post("/login")
async def login(request: Request, email: str = Form(...), password: str = Form(...), db: Session = Depends(get_db)):
    user = db.query(User).filter(User.email == email).first()
    if not user or not verify_password(password, user.password_hash):
        return templates.TemplateResponse("login.html", {"request": request, "error": "Invalid email or password", "business": BUSINESS_NAME})

    token = create_token({"sub": user.id})
    response = RedirectResponse(url="/dashboard", status_code=302)
    response.set_cookie("token", token, httponly=True, max_age=604800)
    return response

@app.get("/logout")
async def logout():
    response = RedirectResponse(url="/")
    response.delete_cookie("token")
    return response

# ── DASHBOARD ────────────────────────────────────────
@app.get("/dashboard", response_class=HTMLResponse)
async def dashboard(request: Request, db: Session = Depends(get_db)):
    user = get_current_user(request, db)
    if not user:
        return RedirectResponse(url="/login")
    jobs = db.query(Job).filter(Job.user_id == user.id).order_by(Job.created_at.desc()).limit(20).all()
    plan = PLANS.get(user.plan, PLANS["starter"])
    return templates.TemplateResponse("dashboard.html", {"request": request, "user": user, "jobs": jobs, "plan": plan, "business": BUSINESS_NAME})

@app.post("/dashboard/request")
async def request_job(request: Request, job_type: str = Form(...), topic: str = Form(...), db: Session = Depends(get_db)):
    user = get_current_user(request, db)
    if not user:
        return RedirectResponse(url="/login")
    job = Job(user_id=user.id, job_type=job_type, topic=topic)
    db.add(job)
    db.commit()
    return RedirectResponse(url="/dashboard", status_code=302)

@app.get("/job/{job_id}", response_class=HTMLResponse)
async def view_job(job_id: str, request: Request, db: Session = Depends(get_db)):
    user = get_current_user(request, db)
    if not user:
        return RedirectResponse(url="/login")
    job = db.query(Job).filter(Job.id == job_id, Job.user_id == user.id).first()
    if not job:
        raise HTTPException(status_code=404)
    return templates.TemplateResponse("job.html", {"request": request, "job": job, "user": user, "business": BUSINESS_NAME})

# ── SUPPORT CHAT ─────────────────────────────────────
@app.post("/support")
async def support(request: Request, message: str = Form(...), db: Session = Depends(get_db)):
    user = get_current_user(request, db)
    if not user:
        return JSONResponse({"reply": "Please log in to get support."})

    from agents.support_agent import handle_support
    reply = handle_support(message, user.plan, user.name)

    ticket = SupportTicket(user_id=user.id, message=message, response=reply, resolved=True)
    db.add(ticket)
    db.commit()
    return JSONResponse({"reply": reply})

# ── PAYMENT ──────────────────────────────────────────
@app.get("/checkout/{plan}")
async def checkout(plan: str, request: Request, db: Session = Depends(get_db)):
    user = get_current_user(request, db)
    if not user:
        return RedirectResponse(url=f"/signup?plan={plan}")
    try:
        from payments.stripe_handler import create_checkout_session
        url = create_checkout_session(plan, user.email)
        return RedirectResponse(url=url)
    except Exception as e:
        return HTMLResponse(f"Payment setup error. Please add Stripe keys. Error: {e}")

@app.post("/webhook/stripe")
async def stripe_webhook(request: Request, db: Session = Depends(get_db)):
    payload = await request.body()
    sig = request.headers.get("stripe-signature", "")
    try:
        from payments.stripe_handler import construct_webhook_event
        event = construct_webhook_event(payload, sig)
        if event["type"] == "checkout.session.completed":
            session = event["data"]["object"]
            user = db.query(User).filter(User.email == session["customer_email"]).first()
            if user:
                user.plan = session["metadata"]["plan"]
                user.stripe_customer_id = session["customer"]
                user.stripe_subscription_id = session["subscription"]
                db.commit()
    except Exception as e:
        raise HTTPException(status_code=400)
    return JSONResponse({"status": "ok"})

@app.get("/payment/success", response_class=HTMLResponse)
async def payment_success(request: Request):
    return templates.TemplateResponse("success.html", {"request": request, "business": BUSINESS_NAME})

# ── CLIENT ACQUISITION ──────────────────────────────
@app.post("/admin/run-acquisition")
async def run_acquisition(request: Request):
    from agents.client_acquisition_agent import run_acquisition_campaign
    import asyncio
    results = run_acquisition_campaign(daily_limit=50)
    return JSONResponse({"status": "done", "results": results})

# ── UNSUBSCRIBE ──────────────────────────────────────
@app.get("/unsubscribe")
async def unsubscribe(email: str, db: Session = Depends(get_db)):
    lead = db.query(Lead).filter(Lead.email == email).first()
    if lead:
        lead.status = "unsubscribed"
        db.commit()
    return HTMLResponse("<h2>You have been unsubscribed. Sorry to see you go!</h2>")

# ── ADMIN ────────────────────────────────────────────
@app.get("/admin", response_class=HTMLResponse)
async def admin(request: Request, db: Session = Depends(get_db)):
    users = db.query(User).order_by(User.created_at.desc()).all()
    jobs = db.query(Job).order_by(Job.created_at.desc()).limit(50).all()
    leads = db.query(Lead).order_by(Lead.created_at.desc()).limit(50).all()
    total_revenue = sum(PLANS.get(u.plan, {}).get("price", 0) for u in users if u.is_active)
    return templates.TemplateResponse("admin.html", {
        "request": request, "users": users, "jobs": jobs,
        "leads": leads, "revenue": total_revenue, "business": BUSINESS_NAME
    })
