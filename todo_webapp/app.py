"""
================================================================
 AUFGABEN-MANAGER — Multi-User Web-App (Flask)
================================================================
 Jeder Benutzer registriert sich mit Benutzername + Passwort
 und hat danach seine eigene, private Aufgabenliste.

 Architektur:
   - app.py            -> Flask-App, Routen, API-Endpunkte
   - database.py       -> SQLite-Datenzugriff (reines sqlite3)
   - templates/         -> HTML (Jinja2)
   - static/            -> CSS + JavaScript (Frontend-Logik)
   - app.db (SQLite)    -> wird beim ersten Start automatisch erstellt

 Abhängigkeiten: nur Flask + Werkzeug (beide Standard bei Flask),
 keine zusätzlichen Pakete nötig.

 Start:
   pip install -r requirements.txt
   python app.py
   -> Browser: http://127.0.0.1:5000
================================================================
"""

import functools

from flask import (
    Flask, render_template, request, jsonify,
    redirect, url_for, flash, session, g
)
from werkzeug.security import generate_password_hash, check_password_hash

import database

# ----------------------------------------------------------------
# APP-KONFIGURATION
# ----------------------------------------------------------------
app = Flask(__name__)
app.config["SECRET_KEY"] = "bitte-in-produktion-aendern-zu-einem-zufaelligen-wert"

# Datenbank beim Start initialisieren (Tabellen anlegen, falls nötig)
database.init_db()


# ----------------------------------------------------------------
# HILFSFUNKTIONEN: aktueller Benutzer & Login-Schutz
# ----------------------------------------------------------------
@app.before_request
def load_logged_in_user():
    """Lädt den aktuellen Benutzer (falls eingeloggt) in 'g.user'."""
    user_id = session.get("user_id")
    g.user = database.get_user_by_id(user_id) if user_id else None


def login_required(view):
    """Decorator: leitet nicht-eingeloggte Benutzer zum Login um."""
    @functools.wraps(view)
    def wrapped(*args, **kwargs):
        if g.user is None:
            if request.path.startswith("/api/"):
                return jsonify({"error": "Nicht angemeldet."}), 401
            return redirect(url_for("login"))
        return view(*args, **kwargs)
    return wrapped


# ----------------------------------------------------------------
# AUTH-ROUTEN  (Registrierung / Login / Logout)
# ----------------------------------------------------------------
@app.route("/register", methods=["GET", "POST"])
def register():
    if g.user:
        return redirect(url_for("index"))

    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")
        password2 = request.form.get("password2", "")

        if not username or not password:
            flash("Bitte Benutzername und Passwort angeben.", "error")
        elif len(password) < 4:
            flash("Das Passwort muss mindestens 4 Zeichen lang sein.", "error")
        elif password != password2:
            flash("Die Passwörter stimmen nicht überein.", "error")
        elif database.get_user_by_username(username):
            flash("Dieser Benutzername ist bereits vergeben.", "error")
        else:
            user_id = database.create_user(username, generate_password_hash(password))
            session.clear()
            session["user_id"] = user_id
            return redirect(url_for("index"))

    return render_template("register.html")


@app.route("/login", methods=["GET", "POST"])
def login():
    if g.user:
        return redirect(url_for("index"))

    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")
        user = database.get_user_by_username(username)

        if user and check_password_hash(user["password_hash"], password):
            session.clear()
            session["user_id"] = user["id"]
            return redirect(url_for("index"))

        flash("Benutzername oder Passwort ist falsch.", "error")

    return render_template("login.html")


@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))


# ----------------------------------------------------------------
# HAUPTSEITE  (Kanban-Board)
# ----------------------------------------------------------------
@app.route("/")
@login_required
def index():
    return render_template("index.html", username=g.user["username"])


# ----------------------------------------------------------------
# REST-API für Tasks (pro Benutzer isoliert)
# ----------------------------------------------------------------
@app.route("/api/tasks", methods=["GET"])
@login_required
def api_get_tasks():
    """Gibt alle Tasks des eingeloggten Benutzers zurück."""
    tasks = database.get_tasks(g.user["id"])
    return jsonify(tasks)


@app.route("/api/tasks", methods=["POST"])
@login_required
def api_create_task():
    """Legt eine neue Aufgabe an."""
    data = request.get_json(silent=True) or {}
    title = (data.get("title") or "").strip()

    if not title:
        return jsonify({"error": "Titel darf nicht leer sein."}), 400

    task = database.create_task(g.user["id"], title)
    return jsonify(task), 201


@app.route("/api/tasks/<int:task_id>", methods=["PATCH"])
@login_required
def api_update_task(task_id: int):
    """Aktualisiert Status und/oder Titel einer Aufgabe."""
    if not database.task_belongs_to_user(task_id, g.user["id"]):
        return jsonify({"error": "Aufgabe nicht gefunden."}), 404

    data = request.get_json(silent=True) or {}

    status = data.get("status")
    if status is not None and status not in ("open", "in_progress", "done"):
        return jsonify({"error": "Ungültiger Status."}), 400

    title = data.get("title")
    if title is not None:
        title = title.strip()
        if not title:
            title = None  # leere Titel ignorieren

    task = database.update_task(task_id, status=status, title=title)
    return jsonify(task)


@app.route("/api/tasks/<int:task_id>", methods=["DELETE"])
@login_required
def api_delete_task(task_id: int):
    """Löscht eine Aufgabe des eingeloggten Benutzers."""
    if not database.task_belongs_to_user(task_id, g.user["id"]):
        return jsonify({"error": "Aufgabe nicht gefunden."}), 404

    database.delete_task(task_id)
    return jsonify({"success": True})


# ----------------------------------------------------------------
# START
# ----------------------------------------------------------------
if __name__ == "__main__":
    app.run(debug=True)
