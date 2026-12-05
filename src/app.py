from flask import Flask, render_template
from controllers.auth_controller import auth_bp
import os

app = Flask(__name__)
app.config["SECRET_KEY"] = os.environ["CAMPUS_SESSION_SECRET"]

app.register_blueprint(auth_bp)

@app.route("/")
def home():
    return render_template("home.html")

if __name__ == "__main__":
    app.run(debug=True)