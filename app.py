import os
from datetime import datetime
from pathlib import Path

from flask import (
    Flask,
    abort,
    flash,
    redirect,
    render_template,
    send_file,
    url_for,
)
from flask_login import (
    LoginManager,
    current_user,
    login_required,
    login_user,
    logout_user,
)
from flask_wtf.csrf import CSRFProtect
from werkzeug.security import check_password_hash, generate_password_hash

from analysis.pipeline import run_pipeline
from config import Config
from forms import LoginForm, RegisterForm
from models import db, User


PROJECT_ROOT = Path(__file__).resolve().parent

app = Flask(__name__, instance_relative_config=True)
app.config.from_object(Config)
app.config["MAX_CONTENT_LENGTH"] = 10 * 1024 * 1024

db.init_app(app)
CSRFProtect(app)
login_manager = LoginManager(app)
login_manager.login_view = "login"
login_manager.login_message = "Please sign in to access protected research pages."


@login_manager.user_loader
def load_user(user_id):
    return db.session.get(User, int(user_id))


def load_results():
    results_file = PROJECT_ROOT / "outputs" / "tables" / "analysis_results.json"
    if not results_file.exists():
        return None
    import json

    try:
        return json.loads(results_file.read_text(encoding="utf-8"))
    except (json.JSONDecodeError, OSError):
        return None


@app.route("/")
def home():
    return render_template("index.html")


@app.route("/register", methods=["GET", "POST"])
def register():
    form = RegisterForm()
    if form.validate_on_submit():
        email = form.email.data.strip().lower()
        if User.query.filter_by(email=email).first():
            flash("An account with that email already exists.", "error")
            return redirect(url_for("register"))
        user = User(
            email=email,
            password_hash=generate_password_hash(form.password.data),
            created_at=datetime.utcnow(),
        )
        db.session.add(user)
        db.session.commit()
        flash("Account created successfully. Sign in to continue.", "success")
        return redirect(url_for("login"))
    return render_template("register.html", form=form)


@app.route("/login", methods=["GET", "POST"])
def login():
    form = LoginForm()
    if form.validate_on_submit():
        email = form.email.data.strip().lower()
        user = User.query.filter_by(email=email).first()
        if user and check_password_hash(user.password_hash, form.password.data):
            login_user(user)
            flash("Signed in successfully.", "success")
            return redirect(url_for("dashboard"))
        flash("Invalid email or password.", "error")
    return render_template("login.html", form=form)


@app.route("/logout", methods=["POST"])
@login_required
def logout():
    logout_user()
    return redirect(url_for("logout_confirmation"))


@app.route("/logout-confirmation")
def logout_confirmation():
    return render_template("logout.html")


@app.route("/dashboard")
@login_required
def dashboard():
    results = load_results()
    return render_template("dashboard.html", results=results)


@app.route("/dashboard/run", methods=["POST"])
@login_required
def run_analysis():
    try:
        run_pipeline(PROJECT_ROOT)
        flash("Analysis regenerated successfully.", "success")
    except (FileNotFoundError, ValueError, OSError) as exc:
        flash(str(exc), "error")
    return redirect(url_for("dashboard"))


@app.route("/analysis")
@login_required
def analysis():
    results = load_results()
    cleaned_preview = None
    cleaned_path = PROJECT_ROOT / "data" / "processed" / "secom_filtered_cleaned.csv"
    if cleaned_path.exists():
        import pandas as pd

        cleaned_preview = pd.read_csv(cleaned_path).head(20).to_dict(orient="records")
    return render_template(
        "analysis.html",
        results=results,
        cleaned_preview=cleaned_preview,
    )


@app.route("/methodology")
@login_required
def methodology():
    return render_template("methodology.html")


@app.route("/outputs/static/<path:filename>")
@login_required
def static_output(filename):
    path = PROJECT_ROOT / "outputs" / "static" / filename
    if not path.exists():
        abort(404)
    return send_file(path)


@app.route("/outputs/animations/<path:filename>")
@login_required
def animation_output(filename):
    path = PROJECT_ROOT / "outputs" / "animations" / filename
    if not path.exists():
        abort(404)
    return send_file(path)


@app.route("/outputs/tables/<path:filename>")
@login_required
def table_output(filename):
    path = PROJECT_ROOT / "outputs" / "tables" / filename
    if not path.exists():
        abort(404)
    return send_file(path, as_attachment=True)


@app.errorhandler(404)
def page_not_found(error):
    return render_template("404.html"), 404


@app.errorhandler(403)
def forbidden(error):
    return render_template("404.html", message="The requested action is forbidden."), 403


with app.app_context():
    db.create_all()


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=True)
