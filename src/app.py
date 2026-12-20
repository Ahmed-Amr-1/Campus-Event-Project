from team import register_team
import os
from flask import Flask, render_template
from controllers.auth_controller import auth_bp
from controllers.registration_controller import registration_bp
from controllers.event_controller import event_bp
from controllers.club_event_controller import aya_bp


def create_app(config_name=None):
    config_name = config_name or os.getenv("CAMPUS_ENV","development")
    if config_name not in ("development", "testing", "production"):
        raise ValueError("Unknown environment")
    app = Flask(__name__)
    if config_name=="production" and not os.getenv("CAMPUS_SESSION_SECRET","").strip():
        raise ValueError("Set a private session secret")
    testing = config_name == "testing"
    app.config.update(
        TESTING=testing, DEBUG=config_name == "development",
        SECRET_KEY="isolated-tests" if testing else os.environ["CAMPUS_SESSION_SECRET"],
        SESSION_COOKIE_SECURE=config_name == "production",
        DB_NAME="campus_hub_test" if testing else os.getenv("CAMPUS_DB_NAME","campus_hub"))
    for bp in (auth_bp,registration_bp,event_bp,aya_bp):
        app.register_blueprint(bp)

    @app.get("/")
    def home():
        return render_template("home.html")

    register_team(app)
    return app


if __name__ == "__main__":
    create_app(os.getenv("CAMPUS_ENV","development")).run()
