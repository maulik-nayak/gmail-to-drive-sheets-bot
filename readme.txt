First go to google cloud console and make a project, download credentials and replace it with file "credentials.json"
then open gamilreader.py in VS Code or any code-ediotr and do this.

In gmailreader.py:
    at line 120 > Spreadsheet ID
    at line 125 > Label u have in Gmail
    at line 96 > Sheet name if u have changed it from Sheet1
    at line 136 > Main Folder Name is the name of the folder in Google Drive
    at line 137 > if u want to make a new folder inside main folder, name it here.

        For example:
        Cuurently bot assumes Google Drive has:
        Main Folder Name/Child Folder Name/2026/06 or atleast "Main Folder Name" and it will create rest folders as mentioned.
        If u want it like : "Gmail Reader/Downloaded Files/2026/06", then change "Main Folder Name" to "Gmail Reader" and "Child Folder Name" to "Downloaded Files" and so on.
        you can even add folders or comment out last two if u dont want it sorted by month and year. Just make sure to check parent_id before u make changes to any variables here.

    at line 115 > naming_formula will give Malum-001, Malum-002, Malum-003 in second column of shhet as mentioned in line 190. If you want, u can edit the code.

Pls star me at GitHub.com/maulik-nayak and comment your suggestions there,