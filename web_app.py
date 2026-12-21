from dotenv import load_dotenv
from flask import Flask

load_dotenv()

from src.web import mmr_web

app = Flask(__name__)
app.register_blueprint(mmr_web)


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=8080, debug=False)
