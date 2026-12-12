import os, io, re, uuid, hashlib, sqlite3
from datetime import datetime
from contextlib import contextmanager
from functools import wraps

from flask import Flask, request, redirect, url_for, session, flash, jsonify, render_template_string, send_file, abort
from werkzeug.security import generate_password_hash, check_password_hash
from werkzeug.utils import secure_filename

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = os.environ.get("DCAS_DATA_DIR", os.path.join(BASE_DIR, "instance"))
UPLOAD_DIR = os.path.join(DATA_DIR, "uploads")
os.makedirs(UPLOAD_DIR, exist_ok=True)
DB_PATH = os.environ.get("DATABASE_PATH", os.path.join(DATA_DIR, "dcas.sqlite3"))
ALLOWED = {"pdf", "docx", "txt"}
MAX_BYTES = 16 * 1024 * 1024
CATEGORIES = ["Technology", "Sports", "Politics", "Business", "Entertainment", "Science", "Health", "Education"]

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY")
if not app.secret_key:
    # Local-only fallback; production startup refuses to use it.
    if os.environ.get("RENDER"):
        raise RuntimeError("SECRET_KEY must be set in the Render environment")
    app.secret_key = "local-development-only-change-me"
app.config["MAX_CONTENT_LENGTH"] = MAX_BYTES

@contextmanager
def db():
    conn = sqlite3.connect(DB_PATH, timeout=20)
    conn.row_factory = sqlite3.Row
    try:
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()

def init_db():
    with db() as c:
        c.executescript("""
        CREATE TABLE IF NOT EXISTS users(
          id INTEGER PRIMARY KEY AUTOINCREMENT, username TEXT UNIQUE NOT NULL,
          email TEXT UNIQUE NOT NULL, password_hash TEXT NOT NULL,
          role TEXT NOT NULL DEFAULT 'user', created_at TEXT NOT NULL);
        CREATE TABLE IF NOT EXISTS documents(
          id INTEGER PRIMARY KEY AUTOINCREMENT, user_id INTEGER NOT NULL,
          filename TEXT NOT NULL, stored_filename TEXT NOT NULL UNIQUE,
          file_type TEXT NOT NULL, file_size INTEGER NOT NULL, file_hash TEXT NOT NULL,
          extracted_text TEXT NOT NULL, category TEXT NOT NULL, confidence REAL NOT NULL,
          summary TEXT NOT NULL, keywords TEXT NOT NULL, created_at TEXT NOT NULL,
          FOREIGN KEY(user_id) REFERENCES users(id));
        """)
init_db()

# Small, transparent baseline training corpus. This is a demo model, not a benchmark-quality model.
def build_classifier():
    try:
        from sklearn.feature_extraction.text import TfidfVectorizer
        from sklearn.naive_bayes import MultinomialNB
        examples = {
          "Technology": ["software computer artificial intelligence machine learning python database network cybersecurity cloud processor smartphone technology","programming code algorithm application internet server data science robotics"],
          "Sports": ["football cricket basketball tennis player team tournament coach match goal score stadium olympics","athlete sports league championship running swimming fitness competition"],
          "Politics": ["government election parliament president minister policy voting political party democracy law campaign","senate congress public administration diplomacy legislation"],
          "Business": ["company market finance investment revenue profit economy stock trade startup banking business","sales customer management accounting entrepreneur industry"],
          "Entertainment": ["movie film actor actress music song concert television celebrity cinema theatre game","streaming series director producer entertainment art"],
          "Science": ["research experiment physics chemistry biology space astronomy scientist laboratory discovery","climate energy mathematics engineering scientific study"],
          "Health": ["health hospital doctor patient medicine disease treatment vaccine medical care nutrition","mental health diagnosis symptoms clinical public health"],
          "Education": ["school student university college teacher classroom examination learning course education","curriculum academic research scholarship textbook training"]
        }
        x, y = [], []
        for label, texts in examples.items():
            for t in texts:
                x.append(t); y.append(label)
        vec = TfidfVectorizer(ngram_range=(1,2), stop_words="english")
        matrix = vec.fit_transform(x)
        model = MultinomialNB().fit(matrix, y)
        return vec, model
    except Exception:
        return None, None
VECTORIZER, MODEL = build_classifier()

def classify(text):
    if VECTORIZER is None:
        return "Unclassified", 0.0, ""
    features = VECTORIZER.transform([text[:100000]])
    probs = MODEL.predict_proba(features)[0]
    idx = probs.argmax()
    terms = VECTORIZER.get_feature_names_out()
    row = features.toarray()[0]
    keywords = ", ".join([terms[i] for i in row.argsort()[-6:][::-1] if row[i] > 0][:6])
    return MODEL.classes_[idx], float(probs[idx]), keywords

def extract_text(path, ext):
    if ext == "txt":
        return open(path, "r", encoding="utf-8", errors="ignore").read()
    if ext == "pdf":
        import fitz
        doc = fitz.open(path)
        return "\n".join(page.get_text() for page in doc)
    if ext == "docx":
        from docx import Document
        doc = Document(path)
        return "\n".join(p.text for p in doc.paragraphs)
    return ""

def login_required(fn):
    @wraps(fn)
    def wrapper(*args, **kwargs):
        if not session.get("user_id"):
            return redirect(url_for("home"))
        return fn(*args, **kwargs)
    return wrapper

PAGE = """<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>DCAS | Document Intelligence</title>
<style>
:root{--bg:#f4f6fb;--card:#fff;--ink:#182235;--muted:#65728a;--accent:#635bff;--line:#e6eaf2}
*{box-sizing:border-box}body{margin:0;background:var(--bg);font:15px Inter,system-ui,Arial;color:var(--ink)}header{background:#111a2e;color:white;padding:18px max(5vw,20px);display:flex;justify-content:space-between;align-items:center}header b{font-size:20px;letter-spacing:.4px}.wrap{max-width:1100px;margin:32px auto;padding:0 18px}.muted{color:var(--muted)}.grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(210px,1fr));gap:16px}.card{background:var(--card);border:1px solid var(--line);border-radius:16px;padding:20px;margin-bottom:18px;box-shadow:0 5px 24px #1a2b4a08}.metric{font-size:30px;font-weight:750;margin-top:8px}.btn{border:0;border-radius:9px;background:var(--accent);color:white;padding:11px 16px;font-weight:650;cursor:pointer;text-decoration:none;display:inline-block}.btn.alt{background:#eef0ff;color:#4540c8}input{padding:12px;border:1px solid var(--line);border-radius:9px;width:100%;margin:6px 0 14px}label{font-weight:650;font-size:13px}table{width:100%;border-collapse:collapse}td,th{text-align:left;padding:12px;border-bottom:1px solid var(--line)}th{font-size:12px;color:var(--muted);text-transform:uppercase}.notice{padding:12px;border-radius:9px;background:#eef0ff;margin:12px 0}.danger{background:#fff0ee;color:#9a3024}.row{display:flex;gap:12px;align-items:center;flex-wrap:wrap}.right{margin-left:auto}a{color:#514be0}.small{font-size:12px}.pill{background:#eef0ff;color:#4944c5;border-radius:30px;padding:5px 9px;font-size:12px}
</style></head><body><header><b>▦ DCAS <span class="small">DOCUMENT INTELLIGENCE</span></b><div>{% if user %}<span class="small">Signed in as {{user}}</span> &nbsp; <a style="color:white" href="/logout">Sign out</a>{% endif %}</div></header><main class="wrap">
{% with messages=get_flashed_messages() %}{% if messages %}<div class="notice">{{messages[0]}}</div>{% endif %}{% endwith %}
{% if not user %}
<div class="grid"><section class="card"><h2>Organize documents with AI</h2><p class="muted">Upload PDF, DOCX or TXT files. DCAS extracts text, predicts a category and builds a searchable document library.</p><p class="small muted">Demo baseline classifier: TF-IDF + Multinomial Naive Bayes trained on a small built-in sample corpus.</p></section><section class="card"><h2>Sign in</h2><form method="post" action="/login"><label>Email</label><input name="email" type="email" required><label>Password</label><input name="password" type="password" required><button class="btn">Sign in</button></form><hr><h3>Create account</h3><form method="post" action="/register"><label>Username</label><input name="username" required minlength="3"><label>Email</label><input name="email" type="email" required><label>Password (8+ characters)</label><input name="password" type="password" required minlength="8"><button class="btn alt">Register</button></form></section></div>
{% else %}
<div class="row"><div><h1>Dashboard</h1><p class="muted">Your document workspace and classification overview.</p></div><a class="btn right" href="#upload">＋ Upload document</a></div>
<div class="grid">{% for label,value in metrics %}<div class="card"><div class="muted">{{label}}</div><div class="metric">{{value}}</div></div>{% endfor %}</div>
<section class="card" id="upload"><h2>Upload a document</h2><form method="post" action="/upload" enctype="multipart/form-data"><input type="file" name="file" accept=".pdf,.docx,.txt" required><button class="btn">Upload and classify</button></form><p class="small muted">PDF, DOCX, TXT · 16 MB maximum. Scanned PDFs without selectable text require OCR and are not supported in this demo.</p></section>
<section class="card"><div class="row"><h2>Recent documents</h2><form class="right" method="get"><input style="width:210px;margin:0" name="q" placeholder="Search filename or category" value="{{q}}"></form></div>
{% if docs %}<table><thead><tr><th>Document</th><th>Category</th><th>Confidence</th><th>Uploaded</th></tr></thead><tbody>{% for d in docs %}<tr><td><b>{{d.filename}}</b><div class="small muted">{{d.file_type|upper}} · {{(d.file_size/1024)|round(1)}} KB</div></td><td><span class="pill">{{d.category}}</span></td><td>{{(d.confidence*100)|round(1)}}%</td><td>{{d.created_at[:16]}}</td></tr>{% endfor %}</tbody></table>{% else %}<p class="muted">No documents yet. Upload a file to get started.</p>{% endif %}</section>
{% endif %}</main></body></html>"""

@app.get("/")
def home():
    user = session.get("username")
    if not user:
        return render_template_string(PAGE, user=None, metrics=[], docs=[], q="")
    q = request.args.get("q", "").strip()
    with db() as c:
        rows = c.execute("SELECT * FROM documents WHERE user_id=? AND (filename LIKE ? OR category LIKE ?) ORDER BY id DESC LIMIT 100",
                         (session["user_id"], f"%{q}%", f"%{q}%")).fetchall()
        total = c.execute("SELECT COUNT(*) n FROM documents WHERE user_id=?", (session["user_id"],)).fetchone()["n"]
        cats = c.execute("SELECT COUNT(DISTINCT category) n FROM documents WHERE user_id=?", (session["user_id"],)).fetchone()["n"]
        latest = c.execute("SELECT created_at FROM documents WHERE user_id=? ORDER BY id DESC LIMIT 1", (session["user_id"],)).fetchone()
    return render_template_string(PAGE, user=user, docs=rows, q=q,
        metrics=[("Total documents", total), ("Categories used", cats), ("Latest upload", latest["created_at"][:10] if latest else "—")])

@app.post("/register")
def register():
    username=request.form.get("username","").strip()
    email=request.form.get("email","").strip().lower()
    password=request.form.get("password","")
    if len(username)<3 or len(password)<8 or "@" not in email:
        flash("Enter a valid username, email and password of at least 8 characters."); return redirect("/")
    try:
        with db() as c:
            cur=c.execute("INSERT INTO users(username,email,password_hash,created_at) VALUES(?,?,?,?)",
                          (username,email,generate_password_hash(password),datetime.utcnow().isoformat()))
            session["user_id"]=cur.lastrowid; session["username"]=username
        flash("Account created. You are signed in.")
    except sqlite3.IntegrityError:
        flash("That username or email is already registered.")
    return redirect("/")

@app.post("/login")
def login():
    email=request.form.get("email","").strip().lower()
    with db() as c: user=c.execute("SELECT * FROM users WHERE email=?", (email,)).fetchone()
    if not user or not check_password_hash(user["password_hash"],request.form.get("password","")):
        flash("Invalid email or password."); return redirect("/")
    session.clear(); session["user_id"]=user["id"]; session["username"]=user["username"]
    return redirect("/")

@app.get("/logout")
def logout():
    session.clear(); return redirect("/")

@app.post("/upload")
@login_required
def upload():
    f=request.files.get("file")
    if not f or not f.filename:
        flash("Choose a file first."); return redirect("/")
    filename=secure_filename(f.filename)
    ext=filename.rsplit(".",1)[-1].lower() if "." in filename else ""
    if ext not in ALLOWED:
        flash("Only PDF, DOCX and TXT files are supported."); return redirect("/")
    raw=f.read(MAX_BYTES+1)
    if len(raw)>MAX_BYTES:
        flash("File exceeds the 16 MB limit."); return redirect("/")
    digest=hashlib.sha256(raw).hexdigest()
    with db() as c:
        duplicate=c.execute("SELECT id FROM documents WHERE user_id=? AND file_hash=?", (session["user_id"],digest)).fetchone()
    if duplicate:
        flash("This exact file has already been uploaded."); return redirect("/")
    stored=f"{uuid.uuid4().hex}.{ext}"
    path=os.path.join(UPLOAD_DIR,stored)
    with open(path,"wb") as out: out.write(raw)
    try:
        text=extract_text(path,ext)
        if not text.strip():
            raise ValueError("No selectable text was found in this file.")
        category,confidence,keywords=classify(text)
        sentences=re.split(r"(?<=[.!?])\s+",re.sub(r"\s+"," ",text).strip())
        summary=" ".join(sentences[:3])[:700]
        with db() as c:
            c.execute("""INSERT INTO documents(user_id,filename,stored_filename,file_type,file_size,file_hash,extracted_text,category,confidence,summary,keywords,created_at)
            VALUES(?,?,?,?,?,?,?,?,?,?,?,?)""",(session["user_id"],filename,stored,ext,len(raw),digest,text[:200000],category,confidence,summary,keywords,datetime.utcnow().isoformat()))
        flash(f"Uploaded and classified as {category} ({confidence*100:.1f}% model score).")
    except Exception as e:
        try: os.remove(path)
        except OSError: pass
        flash("Could not process file: "+str(e)[:180])
    return redirect("/")

@app.get("/api/health")
def health():
    return jsonify(status="ok", app="DCAS", classifier="TF-IDF + MultinomialNB demo baseline", categories=CATEGORIES)

@app.get("/api/analytics")
@login_required
def analytics():
    with db() as c:
        rows=c.execute("SELECT category,COUNT(*) count FROM documents WHERE user_id=? GROUP BY category ORDER BY count DESC",(session["user_id"],)).fetchall()
    return jsonify({r["category"]:r["count"] for r in rows})

@app.errorhandler(413)
def too_large(_):
    flash("File exceeds the 16 MB limit."); return redirect("/")

if __name__ == "__main__":
    app.run(host="0.0.0.0",port=int(os.environ.get("PORT",5000)))


def create_app():
    return app
