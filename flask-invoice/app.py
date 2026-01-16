import json
import os
from datetime import datetime
from flask import Flask, render_template, request, send_from_directory, redirect, url_for
from fpdf import FPDF

app = Flask(__name__)

INVOICES_FILE = 'invoices.json'
PDF_DIR = 'invoices'
LOGO_PATH = 'static/logo.png'  # Placeholder logo path

# Ensure the PDF directory exists
os.makedirs(PDF_DIR, exist_ok=True)
os.makedirs('static', exist_ok=True)
# Create a dummy logo file if it doesn't exist
# if not os.path.exists(LOGO_PATH):
#     with open(LOGO_PATH, 'w') as f:
#         f.write("DUMMY_LOGO")


def load_invoices():
    """Loads invoices from the JSON file."""
    if not os.path.exists(INVOICES_FILE):
        return []
    with open(INVOICES_FILE, 'r') as f:
        try:
            return json.load(f)
        except json.JSONDecodeError:
            return []

def save_invoices(invoices):
    """Saves invoices to the JSON file."""
    with open(INVOICES_FILE, 'w') as f:
        json.dump(invoices, f, indent=4)

def get_next_invoice_number():
    """Gets the next invoice number."""
    invoices = load_invoices()
    if not invoices:
        return 1
    return max(invoice['invoice_no'] for invoice in invoices) + 1

class PDF(FPDF):
    def header(self):
        # Colors: Navy Blue #2c3e50 (44, 62, 80)
        self.set_fill_color(44, 62, 80)
        self.rect(0, 0, 210, 40, 'F')
        
        # Logo
        if os.path.exists(LOGO_PATH):
            self.image(LOGO_PATH, 10, 5, 30)
            
        # Company Name / Invoice Title
        self.set_font('Helvetica', 'B', 24)
        self.set_text_color(255, 255, 255)
        self.cell(80)
        self.cell(30, 25, 'INVOICE', 0, 0, 'C')
        self.ln(45)

    def footer(self):
        self.set_y(-30)
        self.set_font('Helvetica', 'I', 10)
        self.set_text_color(128, 128, 128)
        self.cell(0, 10, 'Thank you for your business!', 0, 1, 'C')
        self.set_font('Helvetica', '', 8)
        self.cell(0, 10, f'Page {self.page_no()}', 0, 0, 'C')

def generate_pdf(invoice):
    """Generates a PDF for the given invoice."""
    pdf = PDF()
    pdf.set_auto_page_break(auto=True, margin=35)
    pdf.add_page()
    
    # Invoice Information Section
    pdf.set_font('Helvetica', '', 12)
    pdf.set_text_color(0, 0, 0)
    
    # Right-aligned Invoice details
    pdf.set_xy(110, 50)
    pdf.set_font('Helvetica', 'B', 12)
    pdf.cell(40, 8, "Invoice #:", 0, 0, 'R')
    pdf.set_font('Helvetica', '', 12)
    pdf.cell(50, 8, str(invoice['invoice_no']), 0, 1, 'R')
    
    pdf.set_xy(110, 58)
    pdf.set_font('Helvetica', 'B', 12)
    pdf.cell(40, 8, "Date:", 0, 0, 'R')
    pdf.set_font('Helvetica', '', 12)
    pdf.cell(50, 8, invoice['date'], 0, 1, 'R')

    # Bill To Section
    pdf.set_xy(10, 50)
    pdf.set_font('Helvetica', 'B', 14)
    pdf.set_text_color(44, 62, 80)
    pdf.cell(0, 10, "Bill To:", 0, 1)
    
    pdf.set_font('Helvetica', '', 12)
    pdf.set_text_color(0, 0, 0)
    pdf.cell(0, 6, invoice['client_name'], 0, 1)
    pdf.cell(0, 6, invoice['client_email'], 0, 1)
    pdf.multi_cell(0, 6, invoice['client_address'])
    
    pdf.ln(20)

    # Table Header
    pdf.set_fill_color(240, 240, 240)
    pdf.set_text_color(44, 62, 80)
    pdf.set_font('Helvetica', 'B', 12)
    
    pdf.cell(100, 10, 'Description', 0, 0, 'L', True)
    pdf.cell(30, 10, 'Quantity', 0, 0, 'C', True)
    pdf.cell(30, 10, 'Rate', 0, 0, 'R', True)
    pdf.cell(30, 10, 'Amount', 0, 1, 'R', True)

    # Table Content
    pdf.set_fill_color(255, 255, 255)
    pdf.set_text_color(0, 0, 0)
    pdf.set_font('Helvetica', '', 12)
    
    subtotal = 0
    for item in invoice['items']:
        amount = item['quantity'] * item['rate']
        subtotal += amount
        
        pdf.cell(100, 10, item['description'], 'B', 0, 'L')
        pdf.cell(30, 10, str(item['quantity']), 'B', 0, 'C')
        pdf.cell(30, 10, f"${item['rate']:.2f}", 'B', 0, 'R')
        pdf.cell(30, 10, f"${amount:.2f}", 'B', 1, 'R')

    # Totals Section
    pdf.ln(10)
    tax = subtotal * 0.1  # 10% tax
    total = subtotal + tax
    
    # Helper to print total rows
    def print_total_row(label, value, is_bold=False):
        pdf.set_font('Helvetica', 'B' if is_bold else '', 12)
        pdf.cell(130)
        pdf.cell(30, 10, label, 0, 0, 'R')
        pdf.cell(30, 10, f"${value:.2f}", 0, 1, 'R')

    print_total_row('Subtotal', subtotal)
    print_total_row('Tax (10%)', tax)
    
    # Grand Total
    pdf.set_fill_color(44, 62, 80)
    pdf.set_text_color(255, 255, 255)
    pdf.set_font('Helvetica', 'B', 14)
    pdf.cell(130)
    pdf.cell(30, 12, 'Total', 1, 0, 'R', True)
    pdf.cell(30, 12, f"${total:.2f}", 1, 1, 'R', True)

    pdf_file_path = os.path.join(PDF_DIR, f"invoice_{invoice['invoice_no']}.pdf")
    pdf.output(pdf_file_path)
    return pdf_file_path

@app.route('/')
def index():
    """Displays the list of invoices."""
    invoices = load_invoices()
    return render_template('index.html', invoices=sorted(invoices, key=lambda x: x['invoice_no'], reverse=True))

@app.route('/create', methods=['GET', 'POST'])
def create_invoice():
    """Handles invoice creation."""
    if request.method == 'POST':
        invoices = load_invoices()
        new_invoice = {
            'invoice_no': get_next_invoice_number(),
            'client_name': request.form['client_name'],
            'client_email': request.form['client_email'],
            'client_address': request.form['client_address'],
            'date': datetime.now().strftime('%Y-%m-%d'),
            'items': json.loads(request.form['items'])
        }
        invoices.append(new_invoice)
        save_invoices(invoices)
        generate_pdf(new_invoice)
        return redirect(url_for('index'))
    return render_template('create.html')

@app.route('/download/<int:invoice_no>')
def download_invoice(invoice_no):
    """Serves a PDF for download."""
    pdf_file = f"invoice_{invoice_no}.pdf"
    return send_from_directory(PDF_DIR, pdf_file, as_attachment=True)

if __name__ == '__main__':
    app.run(debug=True)
