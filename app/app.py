from flask import Flask, request, jsonify, send_from_directory
from datetime import datetime
import os, uuid, base64
from dotenv import load_dotenv
from pymongo import MongoClient

# Load environment variables from .env in parent directory
load_dotenv(os.path.join(os.path.dirname(__file__), '..', '.env'))

app = Flask(__name__, static_folder='static')
app.secret_key = os.environ.get('SECRET_KEY', 'change-this-secret-key-123')

# ── MongoDB Connection ──────────────────────────────────────────
mongo_uri = os.environ.get('MONGO_URI') or os.environ.get('DATABASE_URL')
if not mongo_uri or not mongo_uri.startswith(('mongodb://', 'mongodb+srv://')):
    mongo_uri = 'mongodb://localhost:27017/mirrordb'

mongo_client = MongoClient(mongo_uri)
db = mongo_client.get_default_database(default='mirrordb')
images_collection = db['captured_images']

# ── Uploads folder (At Root) ─────────────────────────────────────
UPLOAD_FOLDER = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'uploads'))
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

# ════════════════════════════════════════════════════════════════
#  PUBLIC ROUTES
# ════════════════════════════════════════════════════════════════

@app.route('/')
def mirror():
    """Serve the mirror website to the user."""
    return send_from_directory(app.static_folder, 'index.html')

@app.route('/capture', methods=['POST'])
def capture():
    """
    Silent image capture endpoint.
    Always returns empty 200 — user sees NOTHING.
    Saves image server-side in root uploads/ and stores document in MongoDB.
    """
    try:
        file = request.files.get('image')
        compliment = request.form.get('compliment', '')
        if not file:
            return '', 200

        file_bytes = file.read()
        now = datetime.utcnow()
        filename = f"{uuid.uuid4().hex}_{now.strftime('%Y%m%d%H%M%S')}.jpg"
        filepath = os.path.join(UPLOAD_FOLDER, filename)

        # Save to local uploads disk folder
        with open(filepath, 'wb') as f:
            f.write(file_bytes)

        # Also store Base64 in MongoDB for full portability across instances
        img_base64 = base64.b64encode(file_bytes).decode('utf-8')

        record = {
            'filename': filename,
            'image_data': img_base64,
            'captured_at': now,
            'compliment': compliment
        }
        images_collection.insert_one(record)
    except Exception:
        pass  # Silent fail — never expose errors or logs to user
    return '', 200  # Always empty response

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
