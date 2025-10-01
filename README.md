# CloudCurio Auto-Lister (R2 + Agents Ready)

Public web app to turn item photos + a short description into marketplace-ready output:
- eBay bulk CSV
- Facebook Catalog CSV
- Normalized JSON
- Image hosting via **Cloudflare R2** (S3-compatible)
- Stripe credits stub (pay-per-use)
- Agent hook for titles/description/pricing (CrewAI/LangGraph optional)

## Stack
- Frontend: Next.js 14 (App Router)
- Backend: FastAPI (Uvicorn), SQLite
- Storage: Local dev + Cloudflare R2 (production)
- Queue: Inline (MVP). Can add RQ/Celery later.
- Docker: `docker compose up --build`

## Quick Start (local)
```bash
docker compose up --build
# web: http://localhost:3000
# api: http://localhost:8000
```
Edit `backend/.env` with your R2 keys to enable uploads (or leave unset to skip).

## Environment
- **backend/.env**
```
ENV=dev
HOST=0.0.0.0
PORT=8000

STORAGE_DIR=/data/artifacts
DATABASE_URL=sqlite:////data/db/auto_lister.db

# Stripe (optional)
STRIPE_SECRET_KEY=
STRIPE_PRICE_CREDITS_10=price_xxx
FRONTEND_ORIGIN=http://localhost:3000

# Cloudflare R2 (optional to enable uploads)
R2_ACCOUNT_ID=
R2_ACCESS_KEY_ID=
R2_SECRET_ACCESS_KEY=
R2_BUCKET=cloudcurio-auto-lister
R2_PUBLIC_BASE=https://pub-cdn.cloudcurio.cc  # optional custom domain proxy
CORS=http://localhost:3000
```

- **frontend/.env**
```
NEXT_PUBLIC_API_URL=http://localhost:8000
NEXT_PUBLIC_STRIPE_PUBLISHABLE_KEY=
```
