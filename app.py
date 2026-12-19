from flask import Flask, redirect
from controllers.club_event_controller import aya_bp

app = Flask(__name__)
app.secret_key = "csai203_secret_key"

app.register_blueprint(aya_bp)

@app.route('/')
def home():
    return redirect('/clubs/create')

if __name__ == '__main__':
    app.run(host="0.0.0.0", port=5000, debug=True)
