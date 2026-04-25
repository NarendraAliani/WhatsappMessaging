"""System tray app orchestration for WhatsappMessaging."""

from __future__ import annotations

from PyQt5.QtCore import QObject
from PyQt5.QtGui import QIcon
from PyQt5.QtWidgets import (
    QAction,
    QApplication,
    QMenu,
    QMessageBox,
    QStyle,
    QSystemTrayIcon,
)

from automation.whatsapp_bot import WhatsAppBot
from ui.bulk_dialog import BulkDialog
from ui.send_dialog import SendDialog
from utils.logger import setup_logger


class TrayApplication(QObject):
    """Tray-only controller handling user actions and notifications."""

    def __init__(self, app: QApplication):
        super().__init__()
        self.app = app
        self.logger = setup_logger()
        self.bot = WhatsAppBot(self.logger)

        self.tray_icon = QSystemTrayIcon(self._resolve_icon(), self.app)
        self.tray_icon.setToolTip("WhatsappMessaging")

        self.menu = QMenu()
        self.action_send = QAction("Send Message", self.menu)
        self.action_bulk = QAction("Bulk Send", self.menu)
        self.action_exit = QAction("Exit", self.menu)

        self.menu.addAction(self.action_send)
        self.menu.addAction(self.action_bulk)
        self.menu.addSeparator()
        self.menu.addAction(self.action_exit)

        self.tray_icon.setContextMenu(self.menu)

        self.action_send.triggered.connect(self.on_send_message)
        self.action_bulk.triggered.connect(self.on_bulk_send)
        self.action_exit.triggered.connect(self.on_exit)

    @staticmethod
    def _resolve_icon() -> QIcon:
        icon = QIcon.fromTheme("mail-send")
        if icon.isNull():
            icon = QApplication.style().standardIcon(QStyle.SP_MessageBoxInformation)
        return icon

    def start(self) -> None:
        self.tray_icon.show()
        self.notify("WhatsappMessaging", "Application is running in system tray.")

    def notify(self, title: str, message: str, error: bool = False) -> None:
        level_icon = QSystemTrayIcon.Critical if error else QSystemTrayIcon.Information
        self.tray_icon.showMessage(title, message, level_icon, 5000)

    def on_send_message(self) -> None:
        dialog = SendDialog()
        if dialog.exec_() != dialog.Accepted or not dialog.result_data:
            return

        data = dialog.result_data
        self.logger.info("Single send requested for %s", data.phone)
        result = self.bot.send_message(
            data.phone,
            data.message,
            delay_seconds=data.delay_seconds,
        )

        if result.success:
            self.notify("Message Sent", f"Message sent to {result.phone}")
        else:
            self.notify("Send Failed", result.message, error=True)

    def on_bulk_send(self) -> None:
        dialog = BulkDialog()
        if dialog.exec_() != dialog.Accepted or not dialog.result_data:
            return

        data = dialog.result_data
        success = 0
        failed = 0
        skipped = 0

        for row in data.rows:
            rendered_message = dialog.render_message(row, data.template).strip()
            if not rendered_message:
                skipped += 1
                self.logger.warning("Skipping row for %s due to empty message", row.phone)
                continue

            result = self.bot.send_message(
                row.phone,
                rendered_message,
                delay_seconds=data.delay_seconds,
            )
            if result.success:
                success += 1
            else:
                failed += 1

        summary = (
            f"Bulk send complete. Success: {success}, Failed: {failed}, Skipped: {skipped}."
        )
        if failed:
            self.notify("Bulk Send Completed with Errors", summary, error=True)
        else:
            self.notify("Bulk Send Completed", summary)

        QMessageBox.information(None, "Bulk Send Summary", summary)

    def on_exit(self) -> None:
        self.logger.info("Exit requested")
        self.bot.shutdown()
        self.tray_icon.hide()
        self.app.quit()
