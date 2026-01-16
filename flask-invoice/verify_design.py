from app import generate_pdf
import os

dummy_invoice = {
    'invoice_no': 999,
    'date': '2023-10-27',
    'client_name': 'Acme Corp',
    'client_email': 'contact@acmecorp.com',
    'client_address': '123 Business Rd, Tech City, TC 90210',
    'items': [
        {'description': 'Web Development Services', 'quantity': 40, 'rate': 150.0},
        {'description': 'Hosting Setup', 'quantity': 1, 'rate': 500.0},
        {'description': 'Domain Registration', 'quantity': 2, 'rate': 25.0}
    ]
}

try:
    print("Generating sample invoice...")
    path = generate_pdf(dummy_invoice)
    print(f"Success! Sample invoice generated at: {path}")
    print("Please open this file to verify the design.")
except Exception as e:
    print(f"Error generating PDF: {e}")
