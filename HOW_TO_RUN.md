# How to Run the Mirror Project Locally

## The Problem
If you just double-click `index.html` and open it in browser,
the camera will NOT work. Browsers block camera on `file://` URLs.

You MUST run it through Flask (a local server).

---

## Step 1 — Install Python
Make sure Python is installed. Open terminal/cmd and type:
```
python --version
```
Should show Python 3.x. If not, download from https://python.org

---

## Step 2 — Install PostgreSQL
Download and install from: https://www.postgresql.org/download/
During install, set a password for the `postgres` user. Remember it.

After install, open pgAdmin or psql and create the database:
```sql
CREATE DATABASE mirrordb;
```

---

## Step 3 — Install packages
Open terminal, go to the mirror-project folder:
```
cd path/to/mirror-project
pip install -r requirements.txt
```

---

## Step 4 — Setup .env file
Open the `.env` file and fill it in:
```
SECRET_KEY=anyrandomlongstring123
DATABASE_URL=postgresql://postgres:YOURPASSWORD@localhost:5432/mirrordb
ADMIN_PASSWORD=choose_any_password
```
Replace YOURPASSWORD with what you set in Step 2.

---

## Step 5 — Run Flask
```
cd app
python app.py
```

You will see:
```
* Running on http://0.0.0.0:5000
```

---

## Step 6 — Open in browser
- Mirror website → http://localhost:5000
- Admin panel   → http://localhost:5000/admin/

Camera will now work because it's running on http://localhost (not file://)

---

## Common Errors

| Error | Fix |
|---|---|
| `ModuleNotFoundError: flask` | Run `pip install -r requirements.txt` again |
| `could not connect to server` | PostgreSQL is not running. Start it first |
| `database mirrordb does not exist` | Create it: `CREATE DATABASE mirrordb;` in psql |
| Camera not working | Make sure you opened http://localhost:5000 not the file directly |
| Port already in use | Change port in app.py from 5000 to 5001 |

