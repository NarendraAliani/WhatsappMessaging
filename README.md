# WhatsappMessaging

A production-ready **PyQt5 system tray desktop app** for sending WhatsApp messages through **official WhatsApp Web browser automation** (Selenium + ChromeDriver).

## Features

- System tray app with no mandatory main window.
- Send a single message from a popup form.
- Bulk send messages from CSV (`Name, Phone, Message`).
- Message preview confirmation before any send.
- Configurable delay between messages (5–10 seconds).
- Tray notifications for success/failure.
- Persistent WhatsApp Web session via Chrome user profile (avoids login each run).
- Logging to `logs/app.log`.
- Template support for bulk messaging using `{name}` placeholders.

## Project Structure

```text
WhatsappMessaging/
├── main.py
├── tray_app.py
├── ui/
│   ├── send_dialog.py
│   └── bulk_dialog.py
├── automation/
│   └── whatsapp_bot.py
├── data/
│   └── sample_contacts.csv
├── utils/
│   ├── config.py
│   └── logger.py
├── requirements.txt
└── README.md
```

## Setup

1. **Install Python 3.10+** (recommended 3.11).
2. Create and activate a virtual environment:

   ```bash
   python -m venv .venv
   source .venv/bin/activate  # Linux/macOS
   # .venv\\Scripts\\activate   # Windows PowerShell
   ```

3. Install dependencies:

   ```bash
   pip install -r requirements.txt
   ```

4. Ensure **Google Chrome** is installed.

## Run

```bash
python main.py
```

The app starts in the system tray with menu options:

- **Send Message**
- **Bulk Send**
- **Exit**

## Usage

### 1) Send single message

1. Click tray icon → `Send Message`.
2. Fill **phone number**, **delay**, and **message**.
3. Confirm in preview dialog.
4. WhatsApp Web opens and sends message.

### 2) Bulk send from CSV

1. Click tray icon → `Bulk Send`.
2. Choose CSV file with headers: `Name,Phone,Message`.
3. Optionally add a template, e.g. `Hello {name}, welcome!`.
4. Confirm preview.
5. App sends each row message with configured delay.

### Template behavior

- If a row has `Message`, it is used.
- If `Message` is empty, app uses dialog-level template.
- `{name}` is replaced dynamically (fallback: `there`).

## WhatsApp Login Session

- The first send opens WhatsApp Web and may require QR login.
- The Chrome user data is stored at `data/chrome_profile/`.
- Future sends reuse the same session when possible.

## Safety, Rate Limiting, and Compliance

- Uses only browser automation against **WhatsApp Web** (no unofficial API).
- Enforces delay limits (5–10 seconds).
- Bulk cap defaults to 200 rows to discourage spamming.
- You are responsible for complying with WhatsApp terms and local laws.

## Logging

- Application logs are stored in:

  ```text
  logs/app.log
  ```

Use logs for troubleshooting invalid numbers, login timeout, and send failures.

## Troubleshooting

- **System tray missing**: run in a desktop environment that supports tray icons.
- **QR/login timeout**: keep browser open, scan QR code, retry.
- **ChromeDriver issues**: verify Chrome installation/version and internet access for first-time driver download.
- **Invalid phone number**: use international format like `+15551234567`.

## Development Notes

- Keep automation changes isolated inside `automation/whatsapp_bot.py`.
- UI updates should remain in `ui/` modules.
- Centralize constants in `utils/config.py`.

