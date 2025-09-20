
Invoice Generator - Package contents and instructions
---------------------------------------------------

Files included:
- app.py               : Main Python Tkinter application
- invoice_template.jpg : Your uploaded invoice design used as PDF background
- requirements.txt     : Python dependencies
- invoices.db          : (will be created when app runs)
- generated_invoices/  : folder where generated PDFs will be saved (created at runtime)

How to run (Python script):
1. Install Python 3.8+ on Windows.
2. Open a command prompt in this folder.
3. (Optional) create a virtual environment:
   python -m venv venv
   venv\Scripts\activate
4. Install dependencies:
   pip install -r requirements.txt
5. Run the app:
   python app.py

How to build a Windows .exe (single file) using PyInstaller:
1. Install PyInstaller:
   pip install pyinstaller
2. Run PyInstaller with this command (from this folder):
   pyinstaller --noconfirm --onefile --windowed --add-data "invoice_template.jpg;." app.py
   - On some systems, use a colon instead of semicolon for --add-data like:
     --add-data "invoice_template.jpg:."
3. After build completes, find the executable in the dist\ folder (invoice.exe).
4. Copy the invoice.exe and place the invoice_template.jpg in the same folder if needed (or use the single-file option above).

Notes:
- The PDF generation uses your provided image as full-page background and places text at approximate positions.
- You can tweak positions in app.py's generate_pdf function if needed for pixel-perfect alignment.
