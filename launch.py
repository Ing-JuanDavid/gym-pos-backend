
import os
import sys
import threading
import webbrowser
from pathlib import Path

import uvicorn
from app.main import app

BASE_DIR = Path(sys.executable).parent if getattr(
    sys, "frozen", False) else Path(__file__).resolve().parent
os.chdir(BASE_DIR)


def open_browser():
    webbrowser.open("http://localhost:8000")


if __name__ == "__main__":
    threading.Timer(2, open_browser).start()

    uvicorn.run(
        app,
        host="127.0.0.1",
        port=8000
    )
