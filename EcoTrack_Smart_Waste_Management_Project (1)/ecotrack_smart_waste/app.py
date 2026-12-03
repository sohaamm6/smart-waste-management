import os, sqlite3, uuid
from functools import wraps
from datetime import datetime
from flask import Flask, render_template, request, redirect, url_for, flash, session, abort
from werkzeug.security import generate_password_hash, check_password_hash
from werkzeug.utils import secure_filename

BASE_DIR = os.path.abspath(os.path.dirname(__file__))
DB_PATH = os.path.join(BASE_DIR, "ecotrack.db")
UPLOAD_FOLDER = os.path.join(BASE_DIR, "static", "uploads")
ALLOWED_EXTENSIONS = {"png", "jpg", "jpeg", "webp"}

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "change-this-development-secret")
app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER
app.config["MAX_CONTENT_LENGTH"] = 4 * 1024 * 1024

STATUSES = ["Pending", "Assigned", "In Progress", "Resolved"]
PRIORITIES = ["Low", "Medium", "High"]

def connect_db():
    con = sqlite3.connect(DB_PATH)
    con.row_factory = sqlite3.Row
    con.execute("PRAGMA foreign_keys = ON")
    return con

def init_db():
    with connect_db() as con:
        con.executescript("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL,
            role TEXT NOT NULL DEFAULT 'citizen',
            created_at TEXT NOT NULL
        );
        CREATE TABLE IF NOT EXISTS complaints (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            tracking_code TEXT UNIQUE NOT NULL,
            user_id INTEGER NOT NULL,
            title TEXT NOT NULL,
            description TEXT NOT NULL,
            waste_type TEXT NOT NULL,
            location TEXT NOT NULL,
            priority TEXT NOT NULL DEFAULT 'Medium',
            photo TEXT,
            status TEXT NOT NULL DEFAULT 'Pending',
            assigned_worker TEXT,
            admin_note TEXT,
            created_at TEXT NOT NULL,
            updated_at TEXT NOT NULL,
            FOREIGN KEY(user_id) REFERENCES users(id)
        );
        """)
        admin = con.execute("SELECT id FROM users WHERE email = ?", ("admin@ecotrack.local",)).fetchone()
        if not admin:
            con.execute(
                "INSERT INTO users(name,email,password_hash,role,created_at) VALUES(?,?,?,?,?)",
                ("EcoTrack Admin", "admin@ecotrack.local",
                 generate_password_hash("Admin@123"), "admin", datetime.now().isoformat(timespec="minutes"))
            )

def login_required(fn):
    @wraps(fn)
    def wrapper(*args, **kwargs):
        if not session.get("user_id"):
            flash("Please log in to continue.", "warning")
            return redirect(url_for("login"))
        return fn(*args, **kwargs)
    return wrapper

def admin_required(fn):
    @wraps(fn)
    def wrapper(*args, **kwargs):
        if session.get("role") != "admin":
            abort(403)
        return fn(*args, **kwargs)
    return wrapper

def allowed_file(filename):
    return "." in filename and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS

@app.route("/")
def index():
    with connect_db() as con:
        stats = {
            "total": con.execute("SELECT COUNT(*) FROM complaints").fetchone()[0],
            "resolved": con.execute("SELECT COUNT(*) FROM complaints WHERE status='Resolved'").fetchone()[0],
            "pending": con.execute("SELECT COUNT(*) FROM complaints WHERE status IN ('Pending','Assigned','In Progress')").fetchone()[0]
        }
        recent = con.execute("""
            SELECT c.tracking_code,c.title,c.location,c.status,c.created_at
            FROM complaints c ORDER BY c.id DESC LIMIT 5
        """).fetchall()
    return render_template("index.html", stats=stats, recent=recent)

@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        name = request.form.get("name", "").strip()
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        if not name or not email or len(password) < 8:
            flash("Enter your name, a valid email and a password of at least 8 characters.", "danger")
            return render_template("register.html")
        try:
            with connect_db() as con:
                con.execute(
                    "INSERT INTO users(name,email,password_hash,role,created_at) VALUES(?,?,?,?,?)",
                    (name, email, generate_password_hash(password), "citizen",
                     datetime.now().isoformat(timespec="minutes"))
                )
            flash("Account created. Please log in.", "success")
            return redirect(url_for("login"))
        except sqlite3.IntegrityError:
            flash("That email address is already registered.", "danger")
    return render_template("register.html")

@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        with connect_db() as con:
            user = con.execute("SELECT * FROM users WHERE email=?", (email,)).fetchone()
        if user and check_password_hash(user["password_hash"], password):
            session.clear()
            session["user_id"] = user["id"]
            session["name"] = user["name"]
            session["role"] = user["role"]
            return redirect(url_for("admin_dashboard" if user["role"] == "admin" else "my_complaints"))
        flash("Incorrect email or password.", "danger")
    return render_template("login.html")

@app.route("/logout")
def logout():
    session.clear()
    flash("You have been logged out.", "info")
    return redirect(url_for("index"))

@app.route("/report", methods=["GET", "POST"])
@login_required
def report():
    if request.method == "POST":
        title = request.form.get("title", "").strip()
        description = request.form.get("description", "").strip()
        waste_type = request.form.get("waste_type", "")
        location = request.form.get("location", "").strip()
        priority = request.form.get("priority", "Medium")
        photo_name = None
        upload = request.files.get("photo")

        if not title or not description or not location or waste_type not in ["Household", "Plastic", "Construction", "Organic", "Electronic", "Other"] or priority not in PRIORITIES:
            flash("Please complete all required fields with valid selections.", "danger")
            return render_template("report.html")

        if upload and upload.filename:
            if not allowed_file(upload.filename):
                flash("Photo must be PNG, JPG, JPEG or WEBP.", "danger")
                return render_template("report.html")
            ext = secure_filename(upload.filename).rsplit(".", 1)[1].lower()
            photo_name = f"{uuid.uuid4().hex}.{ext}"
            upload.save(os.path.join(app.config["UPLOAD_FOLDER"], photo_name))

        now = datetime.now().isoformat(timespec="minutes")
        tracking = "ECO-" + uuid.uuid4().hex[:8].upper()
        with connect_db() as con:
            con.execute("""
                INSERT INTO complaints(tracking_code,user_id,title,description,waste_type,location,priority,photo,status,created_at,updated_at)
                VALUES(?,?,?,?,?,?,?,?,?,?,?)
            """, (tracking, session["user_id"], title, description, waste_type, location,
                  priority, photo_name, "Pending", now, now))
        flash(f"Report submitted. Your tracking ID is {tracking}.", "success")
        return redirect(url_for("track", code=tracking))
    return render_template("report.html")

@app.route("/my-complaints")
@login_required
def my_complaints():
    with connect_db() as con:
        rows = con.execute("SELECT * FROM complaints WHERE user_id=? ORDER BY id DESC",
                           (session["user_id"],)).fetchall()
    return render_template("complaints.html", complaints=rows, heading="My Reports")

@app.route("/track", methods=["GET", "POST"])
def track_form():
    if request.method == "POST":
        code = request.form.get("tracking_code", "").strip().upper()
        return redirect(url_for("track", code=code))
    return render_template("track_form.html")

@app.route("/track/<code>")
def track(code):
    with connect_db() as con:
        complaint = con.execute("""
            SELECT c.*, u.name AS reporter FROM complaints c
            JOIN users u ON u.id=c.user_id WHERE c.tracking_code=?
        """, (code.upper(),)).fetchone()
    return render_template("track.html", complaint=complaint)

@app.route("/admin")
@login_required
@admin_required
def admin_dashboard():
    with connect_db() as con:
        stats = {
            "total": con.execute("SELECT COUNT(*) FROM complaints").fetchone()[0],
            "pending": con.execute("SELECT COUNT(*) FROM complaints WHERE status='Pending'").fetchone()[0],
            "active": con.execute("SELECT COUNT(*) FROM complaints WHERE status IN ('Assigned','In Progress')").fetchone()[0],
            "resolved": con.execute("SELECT COUNT(*) FROM complaints WHERE status='Resolved'").fetchone()[0]
        }
        complaints = con.execute("""
            SELECT c.*,u.name AS reporter FROM complaints c
            JOIN users u ON u.id=c.user_id ORDER BY c.id DESC
        """).fetchall()
    return render_template("admin.html", stats=stats, complaints=complaints, statuses=STATUSES)

@app.route("/admin/update/<int:complaint_id>", methods=["POST"])
@login_required
@admin_required
def update_complaint(complaint_id):
    status = request.form.get("status")
    worker = request.form.get("worker", "").strip()
    note = request.form.get("admin_note", "").strip()
    if status not in STATUSES:
        abort(400)
    with connect_db() as con:
        result = con.execute("""
            UPDATE complaints SET status=?, assigned_worker=?, admin_note=?, updated_at=?
            WHERE id=?
        """, (status, worker or None, note or None, datetime.now().isoformat(timespec="minutes"), complaint_id))
        if result.rowcount == 0:
            abort(404)
    flash("Complaint updated successfully.", "success")
    return redirect(url_for("admin_dashboard"))

@app.errorhandler(403)
def forbidden(_):
    return render_template("message.html", title="Access denied", message="Administrator access is required."), 403

@app.errorhandler(404)
def not_found(_):
    return render_template("message.html", title="Not found", message="The requested page or complaint does not exist."), 404

if __name__ == "__main__":
    os.makedirs(UPLOAD_FOLDER, exist_ok=True)
    init_db()
    app.run(debug=True)
