
from flask import Flask
from controllers.registration_controller import registration_bp

app = Flask(__name__)

app.secret_key = "change-this-to-a-secure-secret"

app.register_blueprint(registration_bp)

if __name__ == "__main__":
    app.run(debug=True)