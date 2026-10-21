# How to Run the Mirror Project Locally

## The Problem
If you just double-click `index.html` and open it in a browser,
the camera will NOT work. Browsers block camera access on `file://` URLs.

You MUST run it through Flask (a local server).

---

## Step 1 — Install Python
Make sure Python is installed. Open terminal/cmd and type:
```bash
python --version
```
Should show Python 3.x.

---

## Step 2 — MongoDB Setup
Make sure MongoDB is installed and running.
- **Local MongoDB**: By default, MongoDB runs on `mongodb://localhost:27017/mirrordb`.
- **MongoDB Atlas (Cloud)**: You can also use a free MongoDB Atlas connection string:
  `mongodb+srv://<username>:<password>@cluster.mongodb.net/mirrordb`

---

## Step 3 — Install packages
Open terminal, go to the mirror-project folder:
```bash
pip install -r requirements.txt
```

---

## Step 4 — Setup .env file
Open the `.env` file and configure it:
```env
SECRET_KEY=anyrandomlongstring123
MONGO_URI=mongodb://localhost:27017/mirrordb
ADMIN_PASSWORD=@Ankush121
```

---

## Step 5 — Run the Application

### 1. Run User Mirror (Port 5000):
Open a terminal:
```bash
cd app
python app.py
```
Mirror website runs at: **http://localhost:5000**

### 2. Run Admin Panel (Port 5001):
Open a second terminal:
```bash
cd admin
python app.py
```
Admin Dashboard runs at: **http://localhost:5001**

---

## Step 6 — Open in browser
- **Mirror website** → http://localhost:5000
- **Admin panel**   → http://localhost:5001 (Password: `@Ankush121`)

Camera will now work because it's running on http://localhost (not file://).

---

## Common Errors & Fixes

| Error | Fix |
|---|---|
| `ModuleNotFoundError: flask` / `pymongo` | Run `pip install -r requirements.txt` again |
| `ServerSelectionTimeoutError` | MongoDB is not running. Start MongoDB service or verify `MONGO_URI` in `.env` |
| Camera not working | Make sure you opened http://localhost:5000 not the HTML file directly |
| Port already in use | Change port in `app/app.py` or `admin/app.py` |
