from team import register_team
from flask import Flask, render_template
from controllers.auth_controller import auth_bp
from controllers.registration_controller import registration_bp
from controllers.event_controller import event_bp
from controllers.club_event_controller import aya_bp

import os

app = Flask(__name__)
app.config["SECRET_KEY"] = os.environ["CAMPUS_SESSION_SECRET"]

app.register_blueprint(auth_bp)
app.register_blueprint(registration_bp)
app.register_blueprint(event_bp)
app.register_blueprint(aya_bp)

register_team(app)

@app.route("/")
def home():
    return render_template("home.html")

if __name__ == "__main__":
    app.run()
