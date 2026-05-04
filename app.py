from flask import Flask, render_template
from flask_login import LoginManager

from config import Config
from models import db, Admin
from routes import auth_bp, opportunity_bp

# ── App factory ───────────────────────────────────────────────────────────────
app = Flask(
    __name__,
    template_folder='templates',       # HTML templates
    static_folder='static',            # CSS, JS, images
    static_url_path='/static',         # serve static files at /static path
)
app.config.from_object(Config)

# ── Database ──────────────────────────────────────────────────────────────────
db.init_app(app)

# ── Flask-Login ───────────────────────────────────────────────────────────────
login_manager = LoginManager(app)
login_manager.login_view = None   # we handle auth via JSON API, not redirects


@login_manager.user_loader
def load_user(user_id):
    return Admin.query.get(int(user_id))


@login_manager.unauthorized_handler
def unauthorized():
    return {'error': 'Authentication required'}, 401


# ── Blueprints ────────────────────────────────────────────────────────────────
app.register_blueprint(auth_bp)
app.register_blueprint(opportunity_bp)


# ── Main route ────────────────────────────────────────────────────────────────
@app.route('/')
def index():
    return render_template('index.html')


# ── Create tables on first run ────────────────────────────────────────────────
with app.app_context():
    db.create_all()

# ── Run ───────────────────────────────────────────────────────────────────────
if __name__ == '__main__':
    app.run(debug=True)
