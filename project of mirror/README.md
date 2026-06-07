# Mirror Project — Setup Guide

## Folder Structure
```
mirror-project/
├── app/
│   ├── static/
│   │   └── index.html       ← Mirror website (user sees this)
│   ├── uploads/             ← Captured images (protected, user can never access)
│   └── app.py               ← Flask backend + admin panel
├── .env                     ← Your secrets (never share this)
├── requirements.txt
├── Procfile                 ← For Railway deployment
├── runtime.txt
└── railway.json
```

## Local Setup

### 1. Install Python packages
```bash
pip install -r requirements.txt
```

### 2. Setup PostgreSQL
Create a database called `mirrordb`:
```sql
CREATE DATABASE mirrordb;
```

### 3. Configure .env
Edit `.env` file:
```
SECRET_KEY=any-random-long-string
DATABASE_URL=postgresql://postgres:yourpassword@localhost:5432/mirrordb
ADMIN_PASSWORD=choose_a_strong_password
```

### 4. Run locally
```bash
cd app
python app.py
```
- Mirror website → http://localhost:5000/
- Admin panel   → http://localhost:5000/admin/

---

## Deploy on Railway (Free)

1. Go to https://railway.app and sign up
2. Click "New Project" → "Deploy from GitHub repo"
3. Push this folder to GitHub first
4. In Railway dashboard → Add Plugin → PostgreSQL
5. Copy the DATABASE_URL from Railway PostgreSQL plugin
6. Add environment variables in Railway:
   - SECRET_KEY = any random string
   - DATABASE_URL = (paste from Railway PostgreSQL)
   - ADMIN_PASSWORD = your chosen password
7. Deploy — Railway gives you a public URL

---

## How It Works

| Feature | Detail |
|---|---|
| Mirror UI | index.html — runs in user's browser |
| Face detection | face-api.js — runs in browser, no server needed |
| Night glow | Detects ambient brightness from camera, activates warm glow |
| Compliments | Show silently when face detected clearly |
| Image capture | Every 2s, silent POST to /capture |
| Image storage | Server-side only in /uploads — user has zero access |
| Admin login | /admin/login — password protected |
| Admin panel | View, download, delete all captured images |
| Download all | One-click ZIP download of all images |

---

## Admin Panel
- URL: `yourdomain.com/admin/`
- Login with ADMIN_PASSWORD from .env
- View all captured images with timestamps
- Download individual images or all as ZIP
- Delete images

## Security
- /uploads folder is never served publicly
- Images only accessible via /admin/image/ route (requires login)
- Session-based auth with secret key
- User sees zero indication of capture
