from flask import Flask, render_template, request, redirect, url_for, session, jsonify, send_from_directory, flash
from werkzeug.security import generate_password_hash, check_password_hash
from werkzeug.utils import secure_filename
from database import get_db, init_db
from functools import wraps
import os, uuid, mimetypes

# ── CONFIG ──────────────────────────────────────────────────────────────────
ADMIN_ID  = "RAZAFILALAOMiranto"
ADMIN_PWD = "rinakely2004miranto2006"

UPLOAD_FOLDER  = os.path.join(os.path.dirname(__file__), 'static', 'uploads')
ALLOWED_EXTENSIONS = {'pdf','doc','docx','xls','xlsx','ppt','pptx','zip','rar','7z',
                      'png','jpg','jpeg','gif','txt','csv','mp4','mp3'}

app = Flask(__name__)
app.secret_key = "L2eco-UNIVantananarivo-secret-2024"
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
app.config['MAX_CONTENT_LENGTH'] = 200 * 1024 * 1024  # 200 MB

os.makedirs(UPLOAD_FOLDER, exist_ok=True)

# ── HELPERS ─────────────────────────────────────────────────────────────────
def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

def login_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        if 'user_id' not in session:
            return redirect(url_for('auth'))
        return f(*args, **kwargs)
    return decorated

def admin_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        if session.get('user_id') != 'admin':
            return redirect(url_for('auth'))
        return f(*args, **kwargs)
    return decorated

def human_size(path):
    try:
        b = os.path.getsize(path)
        for unit in ['o','Ko','Mo','Go']:
            if b < 1024: return f"{b:.1f} {unit}"
            b /= 1024
        return f"{b:.1f} To"
    except:
        return '—'

def file_icon(ext):
    ext = ext.lower()
    if ext in ('pdf',):            return '📄'
    if ext in ('zip','rar','7z'):  return '📦'
    if ext in ('doc','docx'):      return '📝'
    if ext in ('xls','xlsx'):      return '📊'
    if ext in ('ppt','pptx'):      return '📋'
    if ext in ('png','jpg','jpeg','gif'): return '🖼️'
    if ext in ('mp4','mp3'):       return '🎬'
    return '📁'

# ── ROUTES AUTH ─────────────────────────────────────────────────────────────
@app.route('/', methods=['GET'])
def index():
    if 'user_id' in session:
        if session['user_id'] == 'admin':
            return redirect(url_for('admin_dashboard'))
        return redirect(url_for('home'))
    return redirect(url_for('auth'))

@app.route('/auth', methods=['GET'])
def auth():
    if 'user_id' in session:
        return redirect(url_for('index'))
    return render_template('auth.html')

@app.route('/login', methods=['POST'])
def login():
    username = request.form.get('username','').strip()
    password = request.form.get('password','')

    # Admin check
    if username == ADMIN_ID and password == ADMIN_PWD:
        session['user_id']   = 'admin'
        session['user_name'] = 'Administrateur'
        session['is_admin']  = True
        return redirect(url_for('admin_dashboard'))

    db   = get_db()
    user = db.execute('SELECT * FROM users WHERE username=? AND is_active=1', (username,)).fetchone()
    db.close()

    if user and check_password_hash(user['password'], password):
        session['user_id']   = user['id']
        session['user_name'] = user['full_name']
        session['is_admin']  = False
        return redirect(url_for('home'))

    flash('Identifiant ou mot de passe incorrect.', 'error')
    return redirect(url_for('auth'))

@app.route('/register', methods=['POST'])
def register():
    username   = request.form.get('username','').strip()
    full_name  = request.form.get('full_name','').strip()
    birth_date = request.form.get('birth_date','').strip()
    password   = request.form.get('password','')
    confirm    = request.form.get('confirm','')

    if not all([username, full_name, birth_date, password, confirm]):
        flash('Tous les champs sont obligatoires.', 'error')
        return redirect(url_for('auth') + '?tab=register')
    if password != confirm:
        flash('Les mots de passe ne correspondent pas.', 'error')
        return redirect(url_for('auth') + '?tab=register')
    if len(password) < 6:
        flash('Mot de passe trop court (minimum 6 caractères).', 'error')
        return redirect(url_for('auth') + '?tab=register')
    if username == ADMIN_ID:
        flash('Cet identifiant est réservé.', 'error')
        return redirect(url_for('auth') + '?tab=register')

    db = get_db()
    existing = db.execute('SELECT id FROM users WHERE username=?', (username,)).fetchone()
    if existing:
        db.close()
        flash('Cet identifiant est déjà utilisé.', 'error')
        return redirect(url_for('auth') + '?tab=register')

    hashed = generate_password_hash(password)
    db.execute('INSERT INTO users (username, full_name, birth_date, password) VALUES (?,?,?,?)',
               (username, full_name, birth_date, hashed))
    db.commit()
    db.close()

    flash('Compte créé avec succès ! Vous pouvez vous connecter.', 'success')
    return redirect(url_for('auth'))

@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('auth'))

# ── ROUTES APP ──────────────────────────────────────────────────────────────
@app.route('/home')
@login_required
def home():
    db    = get_db()
    files = db.execute('SELECT * FROM files ORDER BY uploaded_at DESC').fetchall()
    db.close()
    files_data = []
    for f in files:
        ext  = f['filename'].rsplit('.',1)[-1] if '.' in f['filename'] else 'fichier'
        icon = file_icon(ext)
        files_data.append({**dict(f), 'ext': ext.upper(), 'icon': icon})
    return render_template('home.html', files=files_data,
                           user_name=session.get('user_name'), is_admin=session.get('is_admin'))

@app.route('/download/<int:file_id>')
@login_required
def download_file(file_id):
    db   = get_db()
    file = db.execute('SELECT * FROM files WHERE id=?', (file_id,)).fetchone()
    if not file:
        db.close()
        flash('Fichier introuvable.', 'error')
        return redirect(url_for('home'))

    # Log
    user_id = session.get('user_id')
    if user_id != 'admin':
        db.execute('INSERT INTO download_logs (file_id, user_id) VALUES (?,?)', (file_id, user_id))
    db.execute('UPDATE files SET downloads=downloads+1 WHERE id=?', (file_id,))
    db.commit()
    db.close()

    return send_from_directory(app.config['UPLOAD_FOLDER'], file['filename'],
                               as_attachment=True, download_name=file['original_name'])

# ── ROUTES ADMIN ─────────────────────────────────────────────────────────────
@app.route('/admin')
@admin_required
def admin_dashboard():
    db         = get_db()
    file_count = db.execute('SELECT COUNT(*) as c FROM files').fetchone()['c']
    user_count = db.execute('SELECT COUNT(*) as c FROM users').fetchone()['c']
    dl_count   = db.execute('SELECT COUNT(*) as c FROM download_logs').fetchone()['c']
    recent     = db.execute('SELECT * FROM users ORDER BY created_at DESC LIMIT 6').fetchall()
    db.close()
    return render_template('admin/dashboard.html',
                           file_count=file_count, user_count=user_count,
                           dl_count=dl_count, recent_users=recent,
                           user_name=session.get('user_name'))

@app.route('/admin/files')
@admin_required
def admin_files():
    db    = get_db()
    files = db.execute('SELECT * FROM files ORDER BY uploaded_at DESC').fetchall()
    db.close()
    files_data = []
    for f in files:
        ext = f['filename'].rsplit('.',1)[-1] if '.' in f['filename'] else 'fichier'
        files_data.append({**dict(f), 'ext': ext.upper(), 'icon': file_icon(ext)})
    return render_template('admin/files.html', files=files_data, user_name=session.get('user_name'))

@app.route('/admin/upload', methods=['POST'])
@admin_required
def admin_upload():
    if 'file' not in request.files:
        flash('Aucun fichier sélectionné.', 'error')
        return redirect(url_for('admin_files'))

    file = request.files['file']
    if file.filename == '':
        flash('Aucun fichier sélectionné.', 'error')
        return redirect(url_for('admin_files'))
    if not allowed_file(file.filename):
        flash('Type de fichier non autorisé.', 'error')
        return redirect(url_for('admin_files'))

    original_name = secure_filename(file.filename)
    ext           = original_name.rsplit('.',1)[-1].lower()
    unique_name   = f"{uuid.uuid4().hex}.{ext}"
    save_path     = os.path.join(app.config['UPLOAD_FOLDER'], unique_name)
    file.save(save_path)

    size = human_size(save_path)
    name = request.form.get('name','').strip() or original_name
    desc = request.form.get('description','').strip()
    cat  = request.form.get('category','Général').strip()

    db = get_db()
    db.execute('''INSERT INTO files (name, description, category, file_type, file_size, filename, original_name)
                  VALUES (?,?,?,?,?,?,?)''',
               (name, desc, cat, ext, size, unique_name, original_name))
    db.commit()
    db.close()

    flash(f'Fichier « {name} » uploadé avec succès !', 'success')
    return redirect(url_for('admin_files'))

@app.route('/admin/delete/<int:file_id>', methods=['POST'])
@admin_required
def admin_delete_file(file_id):
    db   = get_db()
    file = db.execute('SELECT * FROM files WHERE id=?', (file_id,)).fetchone()
    if file:
        try:
            os.remove(os.path.join(app.config['UPLOAD_FOLDER'], file['filename']))
        except:
            pass
        db.execute('DELETE FROM download_logs WHERE file_id=?', (file_id,))
        db.execute('DELETE FROM files WHERE id=?', (file_id,))
        db.commit()
    db.close()
    flash('Fichier supprimé.', 'success')
    return redirect(url_for('admin_files'))

@app.route('/admin/users')
@admin_required
def admin_users():
    db    = get_db()
    users = db.execute('''
        SELECT u.*, COUNT(d.id) as dl_count
        FROM users u
        LEFT JOIN download_logs d ON d.user_id = u.id
        GROUP BY u.id
        ORDER BY u.created_at DESC
    ''').fetchall()
    db.close()
    return render_template('admin/users.html', users=users, user_name=session.get('user_name'))

@app.route('/admin/delete-user/<int:user_id>', methods=['POST'])
@admin_required
def admin_delete_user(user_id):
    db = get_db()
    db.execute('DELETE FROM download_logs WHERE user_id=?', (user_id,))
    db.execute('DELETE FROM users WHERE id=?', (user_id,))
    db.commit()
    db.close()
    flash('Utilisateur supprimé.', 'success')
    return redirect(url_for('admin_users'))

# ── MAIN ─────────────────────────────────────────────────────────────────────
if __name__ == '__main__':
    init_db()
    app.run(debug=True, port=5000)
