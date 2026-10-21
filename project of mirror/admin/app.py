from flask import Flask, request, jsonify, send_from_directory, send_file, abort, session, redirect, url_for, render_template
from functools import wraps
from datetime import datetime
import os, base64, io, math
from bson.objectid import ObjectId
from dotenv import load_dotenv
from pymongo import MongoClient

# Load environment variables from .env in parent directory
load_dotenv(os.path.join(os.path.dirname(__file__), '..', '.env'))

app = Flask(__name__, template_folder='templates')
app.secret_key = os.environ.get('SECRET_KEY', 'admin-secret-key-change-this')

# ── MongoDB Connection (Same Shared DB) ─────────────────────────
mongo_uri = os.environ.get('MONGO_URI') or os.environ.get('DATABASE_URL')
if not mongo_uri or not mongo_uri.startswith(('mongodb://', 'mongodb+srv://')):
    mongo_uri = 'mongodb://localhost:27017/mirrordb'

mongo_client = MongoClient(mongo_uri)
db = mongo_client.get_default_database(default='mirrordb')
images_collection = db['captured_images']

# ── Uploads folder (At Root) ─────────────────────────────────────
UPLOAD_FOLDER = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'uploads'))
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

# ── Helpers for Template Compatibility ───────────────────────────
class ImageItem:
    """Wrapper around MongoDB document to remain 100% compatible with Jinja template."""
    def __init__(self, doc):
        self._doc = doc
        self.id = str(doc.get('_id', ''))
        self.filename = doc.get('filename') or f"pose_{self.id}.jpg"
        captured = doc.get('captured_at')
        if isinstance(captured, datetime):
            self.captured_at = captured
        elif isinstance(captured, str):
            try:
                self.captured_at = datetime.fromisoformat(captured)
            except Exception:
                self.captured_at = datetime.utcnow()
        else:
            self.captured_at = datetime.utcnow()
        self.compliment = doc.get('compliment', '')
        self.image_data = doc.get('image_data', '')

    def __getitem__(self, key):
        if key == 'id':
            return self.id
        return self._doc.get(key)

class Pagination:
    """Mimics SQLAlchemy's pagination object for admin_panel.html template."""
    def __init__(self, items, page, per_page, total_count):
        self.items = items
        self.page = max(1, page)
        self.per_page = per_page
        self.total = total_count
        self.pages = max(1, math.ceil(total_count / per_page)) if total_count > 0 else 1
        self.has_prev = self.page > 1
        self.has_next = self.page < self.pages
        self.prev_num = self.page - 1
        self.next_num = self.page + 1

# ── Admin Auth Decorator ──────────────────────────────────────────
ADMIN_PASSWORD = os.environ.get('ADMIN_PASSWORD', '@Ankush121')

def admin_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        if not session.get('admin_logged_in'):
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated

def _find_image_doc(identifier):
    """Finds image document by filename or by ObjectId / string id."""
    doc = images_collection.find_one({'filename': identifier})
    if not doc:
        try:
            doc = images_collection.find_one({'_id': ObjectId(identifier)})
        except Exception:
            pass
    if not doc:
        doc = images_collection.find_one({'_id': identifier})
    return doc

# ════════════════════════════════════════════════════════════════
#  ADMIN PANEL ROUTES
# ════════════════════════════════════════════════════════════════

@app.route('/login', methods=['GET', 'POST'])
def login():
    error = ''
    if request.method == 'POST':
        if request.form.get('password') == ADMIN_PASSWORD:
            session['admin_logged_in'] = True
            return redirect(url_for('dashboard'))
        error = 'Incorrect password.'
    return render_template('admin_login.html', error=error)

@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('login'))

@app.route('/')
@admin_required
def dashboard():
    page = request.args.get('page', 1, type=int)
    if page < 1:
        page = 1
    per_page = 20
    total = images_collection.count_documents({})
    skip = (page - 1) * per_page
    cursor = images_collection.find().sort('captured_at', -1).skip(skip).limit(per_page)
    items = [ImageItem(doc) for doc in cursor]
    images = Pagination(items, page, per_page, total)
    return render_template('admin_panel.html', images=images, total=total)

@app.route('/image/<path:identifier>')
@admin_required
def serve_image(identifier):
    """Serve image securely from root uploads folder or MongoDB."""
    # 1. Check if directly in uploads folder
    filepath = os.path.join(UPLOAD_FOLDER, identifier)
    if os.path.isfile(filepath):
        return send_from_directory(UPLOAD_FOLDER, identifier)

    # 2. Look up in MongoDB
    doc = _find_image_doc(identifier)
    if doc:
        filename = doc.get('filename')
        if filename:
            fpath = os.path.join(UPLOAD_FOLDER, filename)
            if os.path.isfile(fpath):
                return send_from_directory(UPLOAD_FOLDER, filename)
        if doc.get('image_data'):
            data = base64.b64decode(doc['image_data'])
            return send_file(io.BytesIO(data), mimetype='image/jpeg')

    abort(404)

@app.route('/download/<path:identifier>')
@admin_required
def download_image(identifier):
    """Download image securely as attachment from uploads folder or MongoDB."""
    filepath = os.path.join(UPLOAD_FOLDER, identifier)
    if os.path.isfile(filepath):
        return send_from_directory(UPLOAD_FOLDER, identifier, as_attachment=True)

    doc = _find_image_doc(identifier)
    if doc:
        filename = doc.get('filename') or f"pose_{doc['_id']}.jpg"
        if filename:
            fpath = os.path.join(UPLOAD_FOLDER, filename)
            if os.path.isfile(fpath):
                return send_from_directory(UPLOAD_FOLDER, filename, as_attachment=True)
        if doc.get('image_data'):
            data = base64.b64decode(doc['image_data'])
            return send_file(
                io.BytesIO(data),
                download_name=filename,
                as_attachment=True,
                mimetype='image/jpeg'
            )

    abort(404)

@app.route('/download-all')
@admin_required
def download_all():
    """ZIP and download all captured images."""
    import zipfile
    docs = list(images_collection.find().sort('captured_at', -1))
    disk_files = [f for f in os.listdir(UPLOAD_FOLDER) if f.endswith('.jpg')] if os.path.exists(UPLOAD_FOLDER) else []

    if not docs and not disk_files:
        return 'No images captured yet.', 200

    buf = io.BytesIO()
    with zipfile.ZipFile(buf, 'w', zipfile.ZIP_DEFLATED) as zf:
        saved_names = set()
        if docs:
            for doc in docs:
                filename = doc.get('filename') or f"pose_{doc['_id']}.jpg"
                if filename in saved_names:
                    continue
                saved_names.add(filename)
                filepath = os.path.join(UPLOAD_FOLDER, filename)
                if os.path.isfile(filepath):
                    zf.write(filepath, filename)
                elif doc.get('image_data'):
                    try:
                        data = base64.b64decode(doc['image_data'])
                        zf.writestr(filename, data)
                    except Exception:
                        pass
        for f in disk_files:
            if f not in saved_names:
                zf.write(os.path.join(UPLOAD_FOLDER, f), f)
                saved_names.add(f)

    buf.seek(0)
    return send_file(
        buf,
        download_name='mirror_captures.zip',
        as_attachment=True,
        mimetype='application/zip'
    )

@app.route('/delete/<path:identifier>')
@admin_required
def delete_image(identifier):
    """Delete image from root uploads and MongoDB."""
    doc = _find_image_doc(identifier)
    if doc:
        filename = doc.get('filename')
        if filename:
            filepath = os.path.join(UPLOAD_FOLDER, filename)
            if os.path.isfile(filepath):
                try:
                    os.remove(filepath)
                except Exception:
                    pass
        images_collection.delete_one({'_id': doc['_id']})
    else:
        filepath = os.path.join(UPLOAD_FOLDER, identifier)
        if os.path.isfile(filepath):
            try:
                os.remove(filepath)
            except Exception:
                pass

    return redirect(url_for('dashboard'))

@app.route('/delete-all')
@admin_required
def delete_all():
    """Delete all captured images from disk and MongoDB."""
    if os.path.exists(UPLOAD_FOLDER):
        for filename in os.listdir(UPLOAD_FOLDER):
            if filename.endswith('.jpg'):
                filepath = os.path.join(UPLOAD_FOLDER, filename)
                if os.path.isfile(filepath):
                    try:
                        os.remove(filepath)
                    except Exception:
                        pass
    try:
        images_collection.delete_many({})
    except Exception:
        pass
    return redirect(url_for('dashboard'))

@app.route('/api/count')
@admin_required
def api_count():
    """Returns the total number of captured images in database."""
    total = images_collection.count_documents({})
    return jsonify({'total': total})

if __name__ == '__main__':
    # Running Admin Panel on port 5001
    app.run(debug=True, host='0.0.0.0', port=5001)
