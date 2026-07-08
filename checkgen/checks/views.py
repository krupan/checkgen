# checks/views.py
import os

from django.conf import settings
from django.http import HttpResponse
from django.shortcuts import render
from reportlab.lib.pagesizes import letter
from reportlab.lib.units import inch
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas

from .forms import CheckForm


def generate_check(request):
    if request.method == 'POST':
        form = CheckForm(request.POST)
        if form.is_valid():
            # Create the HttpResponse object with the appropriate PDF headers.
            response = HttpResponse(content_type='application/pdf')
            response['Content-Disposition'] = 'inline; filename="check.pdf"'

            # Register the MICR font
            # Make sure MicrEncoding-ZEDJ.ttf is in your project root!
            font_path = os.path.join(settings.BASE_DIR, 'MicrEncoding-ZEDJ.ttf')
            pdfmetrics.registerFont(TTFont('MICR', font_path))

            # Create the PDF object, using the response object as its "file."
            p = canvas.Canvas(response, pagesize=letter)
            width, height = letter
            center_x = width / 2.0

            # Draw the boundary box for the check (8.5 x 3.5 inches)
            check_bottom = height - 3.5 * inch
            p.rect(0, check_bottom, 8.5 * inch, 3.5 * inch)

            # --- Text elements on the check ---
            data = form.cleaned_data

            # --- Top Section: Maker, Bank, and Check Number ---
            
            # Top Left: Maker's Name and Address
            p.setFont("Helvetica-Bold", 10)
            p.drawString(0.5 * inch, height - 0.5 * inch, data['my_name'])
            p.setFont("Helvetica", 9)
            y_offset = height - 0.65 * inch
            for field in ['my_address_1', 'my_address_2', 'my_city_state_zip']:
                if data[field]:
                    p.drawString(0.5 * inch, y_offset, data[field])
                    y_offset -= 0.15 * inch

            # Top Center: Bank Name and Address
            p.setFont("Helvetica-Bold", 10)
            p.drawCentredString(center_x, height - 0.5 * inch, data['bank_name'])
            p.setFont("Helvetica", 9)
            y_offset = height - 0.65 * inch
            for field in ['bank_address_1', 'bank_address_2', 'bank_city_state_zip']:
                if data[field]:
                    p.drawCentredString(center_x, y_offset, data[field])
                    y_offset -= 0.15 * inch

            # Top Right: Check Number
            p.setFont("Helvetica-Bold", 12)
            p.drawString(7.0 * inch, height - 0.5 * inch, data['check_number'])

            # --- Middle Section: Payee, Amounts, and Date ---
            
            # Date Line
            p.setFont("Helvetica", 10)
            p.drawString(6.0 * inch, height - 0.8 * inch, "Date: ___________________")

            # Pay To The Order Of Line
            p.drawString(0.5 * inch, height - 1.3 * inch, f"Pay to the Order of:  {data['payee_name']}")
            p.line(1.7 * inch, height - 1.32 * inch, 6.8 * inch, height - 1.32 * inch)
            
            # Amount Box
            p.drawString(7.0 * inch, height - 1.3 * inch, "$ _________")
            p.rect(7.1 * inch, height - 1.4 * inch, 1.0 * inch, 0.3 * inch)

            # Amount Spelled Out Line with "PAY"
            p.setFont("Helvetica-Bold", 10)
            p.drawString(0.5 * inch, height - 1.7 * inch, "PAY")
            p.line(0.85 * inch, height - 1.7 * inch, 7.3 * inch, height - 1.7 * inch)
            p.setFont("Helvetica", 10)
            p.drawString(7.4 * inch, height - 1.7 * inch, "Dollars")

            # Payee Address Block (where bank used to be)
            p.setFont("Helvetica", 10)
            p.drawString(0.5 * inch, height - 2.0 * inch, data['payee_name'])
            y_offset = height - 2.15 * inch
            for field in ['payee_address_1', 'payee_address_2', 'payee_city_state_zip']:
                if data[field]:
                    p.drawString(0.5 * inch, y_offset, data[field])
                    y_offset -= 0.15 * inch

            # --- Bottom Section: Memo, Signature, and MICR ---
            
            # Memo and Signature lines
            p.setFont("Helvetica", 10)
            p.drawString(0.5 * inch, height - 2.7 * inch, "Memo: ___________________")
            p.drawString(5.0 * inch, height - 2.7 * inch, "Sign: ___________________")

            # MICR Line
            # Using standard MICR mappings for this font: T = Transit (⑆), U = On-Us (⑈)
            micr_string = f"T{data['routing_number']}T  {data['account_number']}U  {data['check_number']}"
            
            p.setFont("MICR", 14)
            # MICR line must be placed exactly at the bottom. Industry standard is 5/8" from bottom.
            p.drawString(1.0 * inch, check_bottom + 0.625 * inch, micr_string)

            # Close the PDF object cleanly, and we're done.
            p.showPage()
            p.save()
            return response
    else:
        form = CheckForm()

    return render(request, 'checks/index.html', {'form': form})

