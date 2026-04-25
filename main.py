"""Entry point for the WhatsappMessaging tray application."""

from __future__ import annotations

import sys

from PyQt5.QtWidgets import QApplication, QMessageBox, QSystemTrayIcon

from tray_app import TrayApplication


def main() -> int:
    app = QApplication(sys.argv)
    app.setQuitOnLastWindowClosed(False)

    if not QSystemTrayIcon.isSystemTrayAvailable():
        QMessageBox.critical(None, "System Tray", "No system tray detected on this environment.")
        return 1

    tray_app = TrayApplication(app)
    tray_app.start()

    return app.exec_()


if __name__ == "__main__":
    raise SystemExit(main())
