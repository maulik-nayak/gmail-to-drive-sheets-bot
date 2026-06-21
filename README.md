# Gmail Attachment Automation Pipeline

An automated Python tool designed to streamline document workflows. The script monitors a specific Gmail label for incoming emails, downloads their PDF attachments, automatically uploads them to structured directory folders in Google Drive (organized by Year/Month), and appends message metadata alongside a secure file link into a Google Sheet.

A Windows .bat script is included to completely automate environment creation, dependency installation, and execution with a single click.

---

## Features

- Scans Gmail using specific user-defined custom labels.
- Automatically generates hierarchical folders in Google Drive (Main Folder/Sub-Folder/Year/Month) if they do not already exist.
- Populates Google Sheets with custom calculated serial row IDs, sender names, subject lines, dates, and direct links to the uploaded files.
- Skips processing files that have already been uploaded to prevent redundancy.
- Generates an automation.log file tracking workflow updates, warnings, and system errors.

---

## Prerequisites

Before setting up the repository, you need to configure access within the Google Cloud Console:

1. Go to the Google Cloud Console (https://console.cloud.google.com/).
2. Create a new project and enable the following APIs: Gmail API, Google Drive API, and Google Sheets API.
3. Configure your OAuth Consent Screen as an External/Internal app and add your own email as a test user.
4. Navigate to Credentials -> Create Credentials -> OAuth client ID and select Desktop Application.
5. Download the JSON credentials file, rename it exactly to credentials.json, and place it in the project root directory.

---

## Installation & Configuration

### 1. File Variables Setup
Open gmailreader.py in your preferred text editor/IDE and replace the configuration placeholders to match your environment:

* Line 96: Change 'Sheet1!A:G' if your spreadsheet tab has a different name.
* Line 120: Paste your specific Google Sheet ID into spreadsheet_id = 'YOUR SPREADSHEET ID' (found inside your spreadsheet's browser URL bar).
* Line 125: Change 'label:YOUR_CUSTOM_LABEL' to the target Gmail label you want to scrape (e.g., 'label:invoices' or 'label:indent').
* Lines 136 & 137: Change "Main Folder Name" and "Child Folder Name" to your target Google Drive folder titles.
  Example: If customized to "Gmail Reader" and "Downloads", the bot auto-provisions: Gmail Reader/Downloads/2026/06/...
* Line 115: Customize naming_formula to alter the custom code prefix appended to column B (Defaults to "Malum - 001" style format strings).

### 2. Launching the App

#### On Windows (Automated):
Simply double-click Main_File.bat. The script will automatically check for Python, set up an isolated local Virtual Environment (venv/), install requirements, and execute gmailreader.py seamlessly.

#### Manual Execution (Cross-Platform):
If you are working on Linux/macOS, run these commands sequentially in your terminal:

    python -m venv venv
    source venv/bin/activate
    pip install -r requirements.txt
    python gmailreader.py

*(Note for Windows users running manually: use "venv\Scripts\activate" to activate).*

---

## Authentication Flow

On your first initial execution, a browser window will automatically launch asking you to sign into your Google account. 
- Authorize the requested permissions scopes.
- Once authenticated, a local token.json file is securely saved to your root folder. Future script executions will run headlessly without prompting you to log in again.

---

## Contributing & Support

If you found this tool helpful, please consider leaving a star on the repository! 

Feel free to open an Issue or submit a Pull Request if you have optimization feedback or feature suggestions.

Maintainer: [maulik-nayak](https://github.com/maulik-nayak)