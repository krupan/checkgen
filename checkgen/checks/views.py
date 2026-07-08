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

            # Draw a box for the check (8.5 x 3.5 inches at the top of the page)
            check_bottom = height - 3.5 * inch
            p.rect(0, check_bottom, 8.5 * inch, 3.5 * inch)

            # --- Text elements on the check ---
            data = form.cleaned_data
            p.setFont("Helvetica", 10)

            # Top Left: Maker's Name and Address
            p.drawString(0.5 * inch, height - 0.5 * inch, data['my_name'])
            if data['my_address']:
                p.drawString(0.5 * inch, height - 0.65 * inch, data['my_address'])

            # Top Right: Check Number
            p.setFont("Helvetica-Bold", 12)
            p.drawString(7.0 * inch, height - 0.5 * inch, data['check_number'])

            # Date Line (Blank for user to fill)
            p.setFont("Helvetica", 10)
            p.drawString(6.0 * inch, height - 0.8 * inch, "Date: ___________________")

            # Payee Line
            p.drawString(0.5 * inch, height - 1.3 * inch, f"Pay to the Order of:  {data['payee_name']}")
            p.line(1.7 * inch, height - 1.32 * inch, 6.8 * inch, height - 1.32 * inch)
            
            # Amount Box
            p.drawString(7.0 * inch, height - 1.3 * inch, "$ _________")
            p.rect(7.1 * inch, height - 1.4 * inch, 1.0 * inch, 0.3 * inch)

            # Amount spelled out line
            p.line(0.5 * inch, height - 1.7 * inch, 7.5 * inch, height - 1.7 * inch)
            p.drawString(7.6 * inch, height - 1.7 * inch, "Dollars")

            # Bank Info (usually top middle or below payee)
            p.setFont("Helvetica", 9)
            p.drawString(0.5 * inch, height - 2.0 * inch, data['bank_name'])
            if data['bank_address']:
                p.drawString(0.5 * inch, height - 2.15 * inch, data['bank_address'])

            # Memo and Signature lines
            p.setFont("Helvetica", 10)
            p.drawString(0.5 * inch, height - 2.7 * inch, "Memo: ___________________")
            p.drawString(5.0 * inch, height - 2.7 * inch, "Sign: ___________________")

            # --- MICR Line at the bottom of the check ---
            # Standard MICR layout: Transit/Routing, On-Us/Account, Check Number
            # Note: In most MICR fonts, 'A' or 'T' maps to the Transit symbol (⑆) 
            # and 'C' or 'U' maps to the On-Us symbol (⑈). 
            # Adjust the letters A and C if MicrEncoding-ZEDJ uses different mapping.
            micr_string = f"A{data['routing_number']}A  {data['account_number']}C  {data['check_number']}"
            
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

