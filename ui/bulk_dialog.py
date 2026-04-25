"""Dialog for CSV-driven bulk WhatsApp messaging."""

from __future__ import annotations

import csv
from dataclasses import dataclass
from pathlib import Path
from typing import List

from PyQt5.QtWidgets import (
    QDialog,
    QFileDialog,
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

from utils.config import DEFAULT_DELAY_SECONDS, MAX_BULK_MESSAGES, MAX_DELAY_SECONDS, MIN_DELAY_SECONDS


@dataclass
class BulkRow:
    name: str
    phone: str
    message: str


@dataclass
class BulkDialogResult:
    csv_path: str
    rows: List[BulkRow]
    delay_seconds: int
    template: str


class BulkDialog(QDialog):
    """CSV selector with preview and optional template support."""

    REQUIRED_COLUMNS = {"Name", "Phone", "Message"}

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Bulk Send WhatsApp Messages")
        self.resize(640, 460)

        self.path_input = QLineEdit(self)
        self.path_input.setReadOnly(True)

        self.browse_button = QPushButton("Browse")

        self.delay_spin = QSpinBox(self)
        self.delay_spin.setRange(MIN_DELAY_SECONDS, MAX_DELAY_SECONDS)
        self.delay_spin.setValue(DEFAULT_DELAY_SECONDS)
        self.delay_spin.setSuffix(" sec")

        self.template_input = QTextEdit(self)
        self.template_input.setPlaceholderText(
            "Optional template for empty message cells. Example: Hello {name}, your order is ready."
        )

        self.preview_label = QLabel("No file selected")
        self.preview_label.setWordWrap(True)

        self.confirm_button = QPushButton("Confirm")
        self.cancel_button = QPushButton("Cancel")

        path_layout = QHBoxLayout()
        path_layout.addWidget(self.path_input)
        path_layout.addWidget(self.browse_button)

        form_layout = QFormLayout()
        form_layout.addRow("CSV File", path_layout)
        form_layout.addRow("Delay", self.delay_spin)
        form_layout.addRow("Template", self.template_input)

        action_layout = QHBoxLayout()
        action_layout.addWidget(self.confirm_button)
        action_layout.addWidget(self.cancel_button)

        root = QVBoxLayout(self)
        root.addLayout(form_layout)
        root.addWidget(QLabel("Preview"))
        root.addWidget(self.preview_label)
        root.addLayout(action_layout)

        self.browse_button.clicked.connect(self._on_browse)
        self.confirm_button.clicked.connect(self._on_confirm)
        self.cancel_button.clicked.connect(self.reject)

        self.rows: List[BulkRow] = []
        self.result_data: BulkDialogResult | None = None

    def _on_browse(self) -> None:
        file_path, _ = QFileDialog.getOpenFileName(
            self,
            "Select contacts CSV",
            "",
            "CSV Files (*.csv)",
        )
        if not file_path:
            return

        try:
            rows = self._load_csv(file_path)
        except ValueError as exc:
            QMessageBox.warning(self, "CSV Error", str(exc))
            return

        self.path_input.setText(file_path)
        self.rows = rows

        self.preview_label.setText(
            f"Loaded {len(rows)} rows from {Path(file_path).name}.\n"
            f"First row preview: Name={rows[0].name}, Phone={rows[0].phone}"
            if rows
            else "Loaded file, but no valid rows were found."
        )

    def _load_csv(self, file_path: str) -> List[BulkRow]:
        rows: List[BulkRow] = []
        with open(file_path, mode="r", encoding="utf-8-sig", newline="") as handle:
            reader = csv.DictReader(handle)
            if not reader.fieldnames:
                raise ValueError("CSV has no header.")

            missing = self.REQUIRED_COLUMNS.difference(set(reader.fieldnames))
            if missing:
                raise ValueError(
                    f"Missing required columns: {', '.join(sorted(missing))}."
                )

            for raw_row in reader:
                name = (raw_row.get("Name") or "").strip()
                phone = (raw_row.get("Phone") or "").strip()
                message = (raw_row.get("Message") or "").strip()
                if not phone:
                    continue
                rows.append(BulkRow(name=name, phone=phone, message=message))

        if not rows:
            raise ValueError("No valid rows found in CSV.")

        if len(rows) > MAX_BULK_MESSAGES:
            raise ValueError(
                f"CSV has {len(rows)} rows; limit is {MAX_BULK_MESSAGES} for safety."
            )

        return rows

    def _on_confirm(self) -> None:
        csv_path = self.path_input.text().strip()
        if not csv_path:
            QMessageBox.warning(self, "Validation", "Please select a CSV file.")
            return
        if not self.rows:
            QMessageBox.warning(self, "Validation", "No rows are loaded.")
            return

        template = self.template_input.toPlainText().strip()
        delay = int(self.delay_spin.value())

        preview_lines = [
            f"Rows: {len(self.rows)}",
            f"Delay: {delay} sec",
            "",
            "Sample Preview:",
        ]

        for row in self.rows[:3]:
            rendered = self.render_message(row, template)
            preview_lines.append(f"- {row.phone}: {rendered[:120]}")

        res = QMessageBox.question(
            self,
            "Confirm Bulk Send",
            "\n".join(preview_lines),
            QMessageBox.Yes | QMessageBox.No,
            QMessageBox.No,
        )
        if res != QMessageBox.Yes:
            return

        self.result_data = BulkDialogResult(
            csv_path=csv_path,
            rows=self.rows,
            delay_seconds=delay,
            template=template,
        )
        self.accept()

    @staticmethod
    def render_message(row: BulkRow, template: str) -> str:
        """Resolve per-row message with optional template variables."""
        base = row.message or template
        if not base:
            return ""
        return base.replace("{name}", row.name or "there")
