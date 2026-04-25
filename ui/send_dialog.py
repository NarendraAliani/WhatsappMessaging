"""Dialog used for sending a single WhatsApp message."""

from __future__ import annotations

from dataclasses import dataclass

from PyQt5.QtWidgets import (
    QDialog,
    QFormLayout,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QMessageBox,
    QPushButton,
    QSpinBox,
    QTextEdit,
    QVBoxLayout,
)

from utils.config import DEFAULT_DELAY_SECONDS, MAX_DELAY_SECONDS, MIN_DELAY_SECONDS


@dataclass
class SendDialogResult:
    phone: str
    message: str
    delay_seconds: int


class SendDialog(QDialog):
    """Single-send form with preview confirmation."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Send WhatsApp Message")
        self.setModal(True)
        self.resize(480, 360)

        self.phone_input = QLineEdit(self)
        self.phone_input.setPlaceholderText("e.g. +15551234567")

        self.delay_spin = QSpinBox(self)
        self.delay_spin.setRange(MIN_DELAY_SECONDS, MAX_DELAY_SECONDS)
        self.delay_spin.setValue(DEFAULT_DELAY_SECONDS)
        self.delay_spin.setSuffix(" sec")

        self.message_input = QTextEdit(self)
        self.message_input.setPlaceholderText("Type message here...")

        form_layout = QFormLayout()
        form_layout.addRow("Phone Number", self.phone_input)
        form_layout.addRow("Delay", self.delay_spin)

        actions_layout = QHBoxLayout()
        self.confirm_button = QPushButton("Confirm")
        self.cancel_button = QPushButton("Cancel")
        actions_layout.addWidget(self.confirm_button)
        actions_layout.addWidget(self.cancel_button)

        root_layout = QVBoxLayout(self)
        root_layout.addLayout(form_layout)
        root_layout.addWidget(QLabel("Message"))
        root_layout.addWidget(self.message_input)
        root_layout.addLayout(actions_layout)

        self.confirm_button.clicked.connect(self._on_confirm)
        self.cancel_button.clicked.connect(self.reject)

        self.result_data: SendDialogResult | None = None

    def _on_confirm(self) -> None:
        phone = self.phone_input.text().strip()
        message = self.message_input.toPlainText().strip()
        delay = int(self.delay_spin.value())

        if not phone:
            QMessageBox.warning(self, "Validation", "Phone number is required.")
            return
        if not message:
            QMessageBox.warning(self, "Validation", "Message cannot be empty.")
            return

        preview = (
            f"Phone: {phone}\n"
            f"Delay: {delay} sec\n\n"
            f"Message Preview:\n{'-' * 40}\n{message}\n{'-' * 40}"
        )
        res = QMessageBox.question(
            self,
            "Confirm Message",
            preview,
            QMessageBox.Yes | QMessageBox.No,
            QMessageBox.No,
        )
        if res != QMessageBox.Yes:
            return

        self.result_data = SendDialogResult(phone=phone, message=message, delay_seconds=delay)
        self.accept()
