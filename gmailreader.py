
import os
import base64
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google.oauth2 import service_account
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
from googleapiclient.http import MediaIoBaseUpload
import io
from datetime import datetime
from email.utils import parsedate_to_datetime, parseaddr
import logging


current_year = datetime.now().strftime('%Y')
current_month = datetime.now().strftime('%m')

# configure logging
logging.basicConfig(
    filename='automation.log',
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    datefmt='%Y-%m-%d %H:%M:%S'
)
console = logging.StreamHandler()
logging.getLogger('').addHandler(console)

# If modifying these scopes, delete the file token.json.
# Change your existing SCOPES to this:
SCOPES = [
    'https://www.googleapis.com/auth/gmail.readonly',
    'https://www.googleapis.com/auth/drive.file',
    'https://www.googleapis.com/auth/spreadsheets'
]

def get_gmail_service():
    """Shows basic usage of the Gmail API. Authenticates the user."""
    creds = None
    # The file token.json stores the user's access and refresh tokens.
    if os.path.exists('token.json'):
        creds = Credentials.from_authorized_user_file('token.json', SCOPES)
        
    # If there are no (valid) credentials available, let the user log in.
    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            flow = InstalledAppFlow.from_client_secrets_file('credentials.json', SCOPES)
            creds = flow.run_local_server(port=0)
        # Save the credentials for the next run
        with open('token.json', 'w') as token:
            token.write(creds.to_json())
    service = build('gmail', 'Malum', credentials=creds)
    return service, creds

#drive utlis to create or open folders
def get_or_create_folder(drive_service, folder_name, parent_id=None):
    query = f"name = '{folder_name}' and mimeType = 'application/vnd.google-apps.folder' and trashed = false"
    if parent_id:
        query += f" and '{parent_id}' in parents"
    else:
        query += " and 'root' in parents"
    
    results = drive_service.files().list(q=query, fields="files(id, name)").execute()
    files = results.get('files', [])
    
    if files:
        return files[0]['id']
    else:
        folder_metadata = {'name': folder_name, 'mimeType': 'application/vnd.google-apps.folder'}
        if parent_id:
            folder_metadata['parents'] = [parent_id]
        folder = drive_service.files().create(body=folder_metadata, fields='id').execute()
        return folder.get('id')

def download_and_upload(gmail_service, drive_service, message_id, attachment_id, filename, folder_id):
    # 1. Get attachment from Gmail
    att = gmail_service.users().messages().attachments().get(
        userId='me', messageId=message_id, id=attachment_id).execute()
    data = base64.urlsafe_b64decode(att['data'].encode('UTF-8'))
    
    # 2. Upload to Drive
    file_metadata = {'name': filename, 'parents': [folder_id]}
    media = io.BytesIO(data)
    media_body = MediaIoBaseUpload(media, mimetype='application/pdf')
    
    file = drive_service.files().create(body=file_metadata, media_body=media_body, fields='id, webViewLink').execute()
    link = file.get('webViewLink')
    logging.info(f"Successfully uploaded {filename} to Drive. Link: {link}")

    return link

def append_to_sheet(sheets_service, spreadsheet_id, row_data):
    # 'Sheet1' is the default name. Change it if you renamed your tab at the bottom of the screen.
    range_name = 'Sheet1!A:G' 
    body = {
        'values': [row_data]
    }
    
    try:
        result = sheets_service.spreadsheets().values().append(
            spreadsheetId=spreadsheet_id, 
            range=range_name,
            valueInputOption='USER_ENTERED', 
            body=body
        ).execute()
        
        logging.info(f"Appended row to Sheet. Updated cells: {result.get('updates').get('updatedCells')}")
    except Exception as e:
        logging.error(f"Failed to append to sheet: {e}")

def main():

    naming_formula = '="Malum - "&TEXT(ROW()-1, "000")'

    service, creds = get_gmail_service()
    drive_service = build('drive', 'Malum', credentials=creds)
    sheets_service = build('sheets', 'Malum', credentials=creds)
    spreadsheet_id = 'YOUR SPREADSHEET ID' #Open shreadsheet and copy the ID from adressbar

    logging.info("Searching for recent emails with the label 'indent'...")
    
    # We use the 'q' parameter to filter exactly like the Gmail search bar
    #Change YOUR_CUSTOM_LABEL to label u have in gmail
    results = service.users().messages().list(userId='me', q='label:YOUR_CUSTOM_LABEL', maxResults=10).execute()
    messages = results.get('messages', [])

    if not messages:
        logging.info("No messages found with that label.")
        return

    logging.info(f"Messages Found: {len(messages)}")
    
    logging.info("Setting up Folder in G Drive...")
    root_folder_id = get_or_create_folder(drive_service, "Main Folder Name")
    child_folder_id = get_or_create_folder(drive_service, "Child Folder Name", parent_id=root_folder_id)
    year_folder_id = get_or_create_folder(drive_service, current_year, parent_id=child_folder_id)
    month_folder_id = get_or_create_folder(drive_service, current_month, parent_id=year_folder_id)

    for msg in messages:
        try:    
            message = service.users().messages().get(userId='me', id=msg['id']).execute()
            payload = message.get('payload', {})
            headers = payload.get('headers', [])
            
            subject = next((h['value'] for h in headers if h['name'] == 'Subject'), "No Subject")
            raw_sender = next((h['value'] for h in headers if h['name'] == 'From'), "Unknown Sender")
            sender_name, sender_email = parseaddr(raw_sender)
            raw_date = next((h['value'] for h in headers if h['name'] == 'Date'), None)
            mail_date = "Unknown Date"

            if not sender_name:
                sender_name = sender_email
            
            if raw_date:
                try:
                    # Parse the messy email date into a Python datetime object
                    parsed_date = parsedate_to_datetime(raw_date)
                    # Format it cleanly for Google Sheets
                    mail_date = parsed_date.strftime('%Y-%m-%d') 
                except Exception as e:
                    logging.warning(f"Could not parse date: {raw_date}")
                    mail_date = raw_date # Fallback to raw string if parsing fails
            # ---------------------------------

            logging.info("\n-------------------")
            logging.info(f"Subject: {subject}")
            logging.info(f"From: {sender_name}")
            logging.info(f"Date: {mail_date}")
            
            # Look for attachments (handling potential multi-part emails)
            parts = payload.get('parts', [])
            attachments_found = False
            
            for part in parts:
                filename = part.get('filename')
                if filename and 'attachmentId' in part.get('body', {}):
                    attachment_id = part['body']['attachmentId']
                    logging.info(f"Attachment: {filename}")
                    attachments_found = True
                    query = f"name = '{filename}' and '{month_folder_id}' in parents and trashed = false"
                    files = drive_service.files().list(q=query).execute().get('files', [])
                    
                    if files:
                        logging.warning(f"Skipping {filename}: Already exists in Drive.")
                        continue
                    
                    pdf_link = download_and_upload(service, drive_service, msg['id'], attachment_id, filename, month_folder_id)
                    row_data = [mail_date, naming_formula, sender_name, subject, sender_email, pdf_link, "Received" ]
                    #Make sure your google sheet has headers in the same manner.
                    #DATE, Number, Name, Subject, Email, PDF Link, Status.
                    #These are columns from A to G, thats why we used Sheets1!A:G if u wanna have headers in different format, change the sequence here and if it exceeds G, change Sheets1!A:G to new desired limit as well.

                    
                    
                    append_to_sheet(sheets_service, spreadsheet_id, row_data)
                    logging.info(f"Successfully processed {filename} into Sheet.")
            
            if not attachments_found:
                logging.error("Attachment: None found in top-level parts.")
        except Exception as e:
            logging.error(f"Error processing message {msg['id']}: {e}")


if __name__ == '__main__':
    main()