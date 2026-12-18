# Smart City Intelligent Traffic System - application entry point

import sys
import os
from pathlib import Path

# Move the working directory to the script folder so relative paths resolve
os.chdir(Path(__file__).parent)

from PyQt6.QtWidgets import QApplication
from PyQt6.QtGui import QFont, QIcon

from utils.database import Database
from login_window import LoginWindow
from main_window import MainWindow

APP_NAME = "Smart City ITS"
ICON_PATH = Path(__file__).parent / "assets" / "icon.png"


def main():
    app = QApplication(sys.argv)
    app.setApplicationName(APP_NAME)
    app.setFont(QFont("Segoe UI", 10))

    # Global window icon, shared by every top-level window
    if ICON_PATH.exists():
        app.setWindowIcon(QIcon(str(ICON_PATH)))

    db = Database()
    db.init()

    main_win = None

    def on_login(username: str):
        nonlocal main_win
        login_win.hide()
        main_win = MainWindow(db, username)
        main_win.logout_signal.connect(on_logout)
        main_win.show()

    def on_logout():
        if main_win:
            main_win.hide()
        login_win.login_user.clear()
        login_win.login_pass.clear()
        login_win.show()

    login_win = LoginWindow(db)
    login_win.login_accepted.connect(on_login)
    login_win.show()

    sys.exit(app.exec())


if __name__ == "__main__":
    main()
