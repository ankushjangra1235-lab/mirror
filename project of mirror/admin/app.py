from flask import Flask, request, jsonify, send_from_directory, send_file, abort, session, redirect, url_for, render_template
from flask_sqlalchemy import SQLAlchemy
from functools import wraps
from datetime import datetime
import os

from dotenv import load_dotenv

# Load environment variables from .env in parent directory
load_dotenv(os.path.join(os.path.dirname(__file__), '..', '.env'))

app = Flask(__name__, template_folder='templates')
app.secret_key = os.environ.get('SECRET_KEY', 'admin-secret-key-change-this')

# ── Database (Same Shared DB) ────────────────────────────────────
db_url = os.environ.get('DATABASE_URL')
if not db_url or 'yourpassword' in db_url or 'postgres:password' in db_url:
    # Fallback to sqlite at root
    db_url = 'sqlite:///' + os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'mirror.db'))
app.config['SQLALCHEMY_DATABASE_URI'] = db_url
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

# ── Uploads folder (At Root) ─────────────────────────────────────
UPLOAD_FOLDER = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'uploads'))
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

db = SQLAlchemy(app)

# ── Database model (Same Shared Table) ────────────────────────────
class CapturedImage(db.Model):
    __tablename__ = 'captured_images'
    id          = db.Column(db.Integer, primary_key=True)
    filename    = db.Column(db.String(200), nullable=False)
    captured_at = db.Column(db.DateTime, default=datetime.utcnow)
    compliment  = db.Column(db.String(200), nullable=True)

    def to_dict(self):
        return {
            'id':          self.id,
            'filename':    self.filename,
            'captured_at': self.captured_at.strftime('%Y-%m-%d %H:%M:%S'),
            'compliment':  self.compliment,
        }

# ── Admin Auth Decorator ──────────────────────────────────────────
ADMIN_PASSWORD = os.environ.get('ADMIN_PASSWORD', 'admin123')

def admin_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        if not session.get('admin_logged_in'):
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated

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
    page   = request.args.get('page', 1, type=int)
    images = CapturedImage.query.order_by(
        CapturedImage.captured_at.desc()
    ).paginate(page=page, per_page=20, error_out=False)
    total  = CapturedImage.query.count()
    return render_template('admin_panel.html', images=images, total=total)

@app.route('/image/<filename>')
@admin_required
def serve_image(filename):
    """Serve image securely from root uploads folder."""
    return send_from_directory(UPLOAD_FOLDER, filename)

@app.route('/download/<filename>')
@admin_required
def download_image(filename):
    """Download image securely as attachment."""
    return send_from_directory(UPLOAD_FOLDER, filename, as_attachment=True)

@app.route('/download-all')
@admin_required
def download_all():
    """ZIP and download all captured images."""
    import zipfile, io
    files = [f for f in os.listdir(UPLOAD_FOLDER) if f.endswith('.jpg')]
    if not files:
        return 'No images captured yet.', 200
    
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, 'w', zipfile.ZIP_DEFLATED) as zf:
        for f in files:
            zf.write(os.path.join(UPLOAD_FOLDER, f), f)
    buf.seek(0)
    return send_file(
        buf,
        download_name='mirror_captures.zip',
        as_attachment=True,
        mimetype='application/zip'
    )

@app.route('/delete/<int:img_id>')
@admin_required
def delete_image(img_id):
    """Delete image from root uploads and DB."""
    img = CapturedImage.query.get_or_404(img_id)
    filepath = os.path.join(UPLOAD_FOLDER, img.filename)
    if os.path.exists(filepath):
        try:
            os.remove(filepath)
        except Exception:
            pass
    db.session.delete(img)
    db.session.commit()
    return redirect(url_for('dashboard'))

@app.route('/delete-all')
@admin_required
def delete_all():
    """Delete all captured images from disk and database."""
    # Delete all jpg files from uploads folder
    for filename in os.listdir(UPLOAD_FOLDER):
        if filename.endswith('.jpg'):
            filepath = os.path.join(UPLOAD_FOLDER, filename)
            if os.path.exists(filepath):
                try:
                    os.remove(filepath)
                except Exception:
                    pass
    try:
        # Delete all records from database
        db.session.query(CapturedImage).delete()
        db.session.commit()
    except Exception:
        db.session.rollback()
    return redirect(url_for('dashboard'))

@app.route('/api/count')
@admin_required
def api_count():
    """Returns the total number of captured images in database."""
    total = CapturedImage.query.count()
    return jsonify({'total': total})

if __name__ == '__main__':
    # Running Admin Panel on port 5001
    app.run(debug=True, host='0.0.0.0', port=5001)
