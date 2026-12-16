import os

from app import create_app
from config import Config

app = create_app(Config)

if __name__ == "__main__":
    app.run(host="127.0.0.1", debug=os.environ.get("FIXTRACK_DEBUG") == "1")
