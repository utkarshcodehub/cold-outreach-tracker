# Cold Outreach Tracker + Personalizer

> Track every cold outreach, AI-personalize each message using recipient context, and never send a generic LinkedIn DM again.


---

## Overview

Cold outreach has a near-zero response rate when it's generic. The difference between a message that gets a reply and one that gets ignored is specificity — referencing something real about the person, their work, or their company.

Cold Outreach Tracker + Personalizer combines a persistent CRM for tracking outreach status with an AI personalization engine. Paste the recipient's LinkedIn bio, recent work, or any context, and the AI generates a tailored message. Track where each conversation stands across your entire pipeline.

---

## Features

- **Three personalized variants** — formal, casual, and bold messages based on recipient context
- **Per-account outreach pipeline** — persisted drafts with status, selected variant, and timestamps
- **Pipeline controls** — filter by status and search by recipient, role, or company
- **AI analytics** — summarize your own recorded outreach history
- **Privacy by default** — sign-in required; server and database enforce per-user ownership

---

## Tech Stack

| Layer | Technology |
|-------|-----------|
| Frontend | React + Vite + Tailwind CSS |
| Backend | FastAPI (Python) |
| AI | Groq API — Llama 3.3 70B |
| Database | Supabase (PostgreSQL) |
| Deployment | Vercel (frontend) + Render (backend) |

---

## Architecture

```
Signed-in user
      ↓ Supabase access token
React → FastAPI verifies token → Supabase Auth
      ↓
FastAPI queries with the user's token → Postgres RLS scopes rows by auth.uid()
```

---

## Database Schema

```sql
create table public.outreaches (
  id uuid primary key default gen_random_uuid(),
  user_id uuid references auth.users(id) on delete cascade not null,
  target_name text not null,
  target_role text not null,
  target_company text not null,
  context text not null,
  variant_formal jsonb,
  variant_casual jsonb,
  variant_bold jsonb,
  selected_variant text,
  status text not null default 'draft',
  notes text,
  sent_at timestamptz,
  replied_at timestamptz,
  created_at timestamptz not null default now()
);
```

---

## Security

The application requires a signed-in Supabase user for generation and all
pipeline operations. Every stored row belongs to its creator, and Supabase
Row Level Security enforces that ownership at the database boundary. Do not
configure the backend with a service-role key.

## Setup

Use Node.js 20.19 or newer for the frontend.

### Backend

```bash
cd backend
pip install -r requirements.txt
cp .env.example .env
uvicorn main:app --reload
```

### Frontend

```bash
cd frontend
npm install
cp .env.example .env
npm run dev
```

### Environment Variables

**Backend `.env`:**
```
GROQ_API_KEY=your_groq_api_key
SUPABASE_URL=your_supabase_url
SUPABASE_KEY=your_supabase_anon_key
```

**Frontend `.env`:**
```
VITE_API_URL=http://localhost:8000
VITE_SUPABASE_URL=your_supabase_url
VITE_SUPABASE_ANON_KEY=your_supabase_anon_key
```

Enable Supabase Email auth and run `backend/migrations/001_outreach_ownership.sql`
in the Supabase SQL Editor before deploying. The migration adds an owner column
and Row Level Security; existing rows without an owner remain inaccessible until
you explicitly assign them. The backend requires a valid Supabase access token
for generation, reads, analytics, updates, and deletion. Use only the anon key
for `SUPABASE_KEY`, never a service-role key.

---

## API Reference

All routes that access outreach data require `Authorization: Bearer <Supabase access token>`.

### `POST /generate`
Generate three message variants and save a draft owned by the signed-in user.

### `GET /outreaches`
List only the signed-in user's outreach records. Optional `status` and `search` filters are supported.

### `PATCH /outreaches/{id}/status` and `PATCH /outreaches/{id}/select`
Update a record only when it belongs to the signed-in user.

### `DELETE /outreaches/{id}` and `POST /analyze`
Delete or analyze only the signed-in user's records.

---

## Project Structure

```
cold-outreach-tracker/
├── backend/
│   ├── main.py
│   ├── migrations/
│   │   └── 001_outreach_ownership.sql
│   └── requirements.txt
└── frontend/
    └── src/
        ├── App.jsx
        └── lib/
            └── supabase.js
```

---


