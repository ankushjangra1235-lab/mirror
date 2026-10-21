# Mirror Project — Setup Guide

## Folder Structure
```
mirror-project/
├── app/
│   ├── static/
│   │   ├── index.html       ← Mirror website (user sees this)
│   │   └── models/          ← Tiny face detector weights
│   └── app.py               ← Flask user mirror server (Port 5000)
├── admin/
│   ├── templates/           ← Admin dashboard & login templates
│   └── app.py               ← Flask admin panel server (Port 5001)
├── uploads/                 ← Captured images (protected server-side storage)
├── .env                     ← Secrets and MongoDB connection URI
├── requirements.txt         ← Python dependencies (Flask, PyMongo, etc.)
├── Procfile                 ← Deployment process configuration
├── runtime.txt
└── railway.json
```

## Local Setup

### 1. Install Python packages
```bash
pip install -r requirements.txt
```

### 2. Setup MongoDB
Make sure MongoDB is installed and running locally:
- Local default: `mongodb://localhost:27017/mirrordb`
- Or use MongoDB Atlas (Cloud) connection string:
  `mongodb+srv://<user>:<password>@cluster.mongodb.net/mirrordb`

### 3. Configure .env
Edit `.env` file:
```env
SECRET_KEY=any-random-long-string
MONGO_URI=mongodb://localhost:27017/mirrordb
ADMIN_PASSWORD=choose_a_strong_password
```

### 4. Run locally
- Start user mirror server:
  ```bash
  cd app
  python app.py
  ```
  Open: **http://localhost:5000**

- Start admin panel server:
  ```bash
  cd admin
  python app.py
  ```
  Open: **http://localhost:5001** (Login with `ADMIN_PASSWORD`)

---

## Deploy on Cloud / Railway

1. Push this folder to your Git repository.
2. In your cloud provider (e.g. Railway, Render, etc.), attach a MongoDB instance or use MongoDB Atlas.
3. Configure environment variables:
   - `SECRET_KEY` = your random secret string
   - `MONGO_URI` = your MongoDB connection URI
   - `ADMIN_PASSWORD` = your chosen admin password

---

## How It Works

| Feature | Detail |
|---|---|
| Mirror UI | index.html — runs in user's browser with camera feed |
| Face detection | face-api.js — client-side lightweight face detection |
| Night glow | Detects ambient room brightness, activates vanity ring light |
| Compliments | Displayed subtly upon face detection |
| Silent capture | Background POST to `/capture` every 2s without notifying user |
| Database | MongoDB stores capture metadata, timestamps, and portable base64 |
| Image storage | Uploads saved to server storage and synced with MongoDB |
| Admin panel | Password-protected portal to browse, preview, download, and delete captures |
| Zip download | One-click ZIP download of all captured poses |
