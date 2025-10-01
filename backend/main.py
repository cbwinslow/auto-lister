from fastapi import FastAPI, UploadFile, Form, File, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from pathlib import Path
import shutil, uuid, json

from .settings import get_settings
from .models import init_db, SessionLocal, User, Job
from .agents import suggest_title, suggest_price
from .csv_builders import Product, write_ebay_csv, write_facebook_csv
from .r2_uploader import upload_images_to_r2

import stripe

app = FastAPI(title="Auto-Lister API (R2)")
settings = get_settings()

app.add_middleware(
    CORSMiddleware,
    allow_origins=[o.strip() for o in settings.CORS.split(',')],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

STORAGE = Path(settings.STORAGE_DIR)
(STORAGE / "jobs").mkdir(parents=True, exist_ok=True)
(STORAGE / "public").mkdir(parents=True, exist_ok=True)
init_db()

def get_or_create_user(client_id: str) -> User:
    db = SessionLocal()
    try:
        u = db.query(User).filter(User.client_id == client_id).first()
        if not u:
            u = User(client_id=client_id)
            db.add(u)
            db.commit()
            db.refresh(u)
        return u
    finally:
        db.close()

@app.get("/health")
def health():
    return {"ok": True}

@app.post("/generate")
def generate_listing(
    client_id: str = Form(...),
    notes: str = Form(""),
    price_override: float | None = Form(None),
    images: list[UploadFile] = File(...),
):
    user = get_or_create_user(client_id)
    if user.credits <= 0:
        return JSONResponse({"error":"No credits. Buy more to continue."}, status_code=402)

    job_id = uuid.uuid4().hex[:8]
    job_dir = STORAGE / "jobs" / f"{job_id}"
    img_dir = job_dir / "images"
    out_dir = job_dir / "out"
    img_dir.mkdir(parents=True, exist_ok=True)
    out_dir.mkdir(parents=True, exist_ok=True)

    local_paths = []
    for ix, f in enumerate(images):
        suf = f.filename.split(".")[-1].lower() if f.filename else "jpg"
        p = img_dir / f"{ix:02d}.{suf}"
        with open(p, "wb") as w:
            shutil.copyfileobj(f.file, w)
        local_paths.append(p)

    image_urls = upload_images_to_r2(local_paths)

    title = suggest_title(notes)
    price = price_override if price_override is not None else suggest_price(notes, completeness_bonus=True)
    sku = f"CC-{job_id}"

    med_flag = any(k in notes.lower() for k in ["doppler","medical","fetal","ultrasound"])
    disclaimer = ("Regulatory notice: This sale may be subject to FDA/state regulation. Only authorized purchasers may buy. "
                  "Buyer responsible for calibration/certification. Not patient-ready.") if med_flag else ""
    description = (notes + "\n\n" + disclaimer).strip()

    prod = Product(sku=sku, title=title, description=description, price=price, image_urls=image_urls)

    ebay_csv = write_ebay_csv(out_dir, prod)
    fb_csv = write_facebook_csv(out_dir, prod)
    json_path = out_dir / f"{sku}.json"
    json_path.write_text(json.dumps({
        "sku": sku, "title": title, "price": price, "description": description, "images": image_urls
    }, indent=2))

    db = SessionLocal()
    try:
        u = db.query(User).filter(User.client_id == client_id).first()
        if u:
            u.credits -= 1
            db.add(u)
            j = Job(client_id=client_id, sku=sku, title=title, price=f"{price:.2f}", out_dir=str(out_dir))
            db.add(j)
            db.commit()
    finally:
        db.close()

    return {
        "sku": sku,
        "title": title,
        "price": price,
        "credits_left": max(user.credits-1, 0),
        "artifacts": {
            "ebay_csv": ebay_csv.as_posix(),
            "facebook_csv": fb_csv.as_posix(),
            "json": json_path.as_posix(),
            "images": image_urls,
        }
    }

@app.post("/checkout")
def create_checkout_session(client_id: str = Form(...)):
    if not settings.STRIPE_SECRET_KEY or not settings.STRIPE_PRICE_CREDITS_10:
        raise HTTPException(500, "Stripe not configured")
    stripe.api_key = settings.STRIPE_SECRET_KEY
    session = stripe.checkout.Session.create(
        mode="payment",
        line_items=[{"price": settings.STRIPE_PRICE_CREDITS_10, "quantity": 1}],
        success_url=f"{settings.FRONTEND_ORIGIN}/?success=1",
        cancel_url=f"{settings.FRONTEND_ORIGIN}/?canceled=1",
        metadata={"client_id": client_id, "credits": 10},
    )
    return {"url": session.url}
