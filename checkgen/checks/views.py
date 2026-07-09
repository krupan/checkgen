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


def number_to_words(num):
    """Simple helper to convert integer amounts to English words."""
    ones = ["", "One", "Two", "Three", "Four", "Five", "Six", "Seven", "Eight", "Nine", "Ten",
            "Eleven", "Twelve", "Thirteen", "Fourteen", "Fifteen", "Sixteen", "Seventeen", "Eighteen", "Nineteen"]
    tens = ["", "", "Twenty", "Thirty", "Forty", "Fifty", "Sixty", "Seventy", "Eighty", "Ninety"]

    def words_below_1000(n):
        if n == 0: return ""
        elif n < 20: return ones[n]
        elif n < 100: return tens[n // 10] + (" " + ones[n % 10] if n % 10 != 0 else "")
        else: return ones[n // 100] + " Hundred" + (" " + words_below_1000(n % 100) if n % 100 != 0 else "")

    if num == 0: return "Zero"

    result = ""
    if num >= 1000000:
        result += words_below_1000(num // 1000000) + " Million "
        num %= 1000000
    if num >= 1000:
        result += words_below_1000(num // 1000) + " Thousand "
        num %= 1000
    result += words_below_1000(num)
    return result.strip()

def generate_check(request):
    if request.method == 'POST':
        form = CheckForm(request.POST)
        if form.is_valid():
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

            # Format the date to MM/DD/YYYY
            formatted_date = data['check_date'].strftime("%m/%d/%Y")

            p.setFont("Helvetica", 10)
            p.drawString(6.0 * inch, height - 0.8 * inch, f"Date:  {formatted_date}")
            p.line(6.35 * inch, height - 0.82 * inch, 8.0 * inch, height - 0.82 * inch)

            # Pay To The Order Of Line
            p.drawString(0.5 * inch, height - 1.3 * inch, f"Pay to the Order of:  {data['payee_name']}")
            p.line(1.7 * inch, height - 1.32 * inch, 6.8 * inch, height - 1.32 * inch)

            # Amount Box and Value
            p.drawString(7.0 * inch, height - 1.3 * inch, "$")
            p.rect(7.15 * inch, height - 1.4 * inch, 1.0 * inch, 0.3 * inch)
            p.drawString(7.25 * inch, height - 1.3 * inch, f"{data['payment_amount']:.2f}")

            # Calculate Text Amount
            amount_dollars = int(data['payment_amount'])
            amount_cents = int(round((data['payment_amount'] - amount_dollars) * 100))
            spelled_out_amount = f"{number_to_words(amount_dollars)} and {amount_cents:02d}/100"

            # Amount Spelled Out Line
            p.setFont("Helvetica-Bold", 10)
            p.drawString(0.5 * inch, height - 1.7 * inch, "PAY")
            p.setFont("Helvetica", 10)
            p.drawString(0.9 * inch, height - 1.7 * inch, spelled_out_amount)
            p.line(0.85 * inch, height - 1.72 * inch, 7.3 * inch, height - 1.72 * inch)
            p.drawString(7.4 * inch, height - 1.7 * inch, "Dollars")

            # Payee Address Block
            p.setFont("Helvetica", 10)
            p.drawString(0.5 * inch, height - 2.0 * inch, data['payee_name'])
            y_offset = height - 2.15 * inch
            for field in ['payee_address_1', 'payee_address_2', 'payee_city_state_zip']:
                if data[field]:
                    p.drawString(0.5 * inch, y_offset, data[field])
                    y_offset -= 0.15 * inch

            # --- Bottom Section: Memo, Signature, and MICR ---
            # This provides roughly 3/8" of clear space between these baselines and the MICR characters
            p.setFont("Helvetica", 10)
            p.drawString(0.5 * inch, check_bottom + 1.0 * inch, "Memo: ___________________")
            p.drawString(5.0 * inch, check_bottom + 1.0 * inch, "Sign: ___________________")

            # MICR Line (Strictly at 5/8" from bottom of check)
            micr_string = f"C{data['check_number']}C  A{data['routing_number']}A  {data['account_number']}C"
            p.setFont("MICR", 14)
            p.drawString(1.0 * inch, check_bottom + 0.625 * inch, micr_string)

            p.showPage()
            p.save()
            return response
    else:
        form = CheckForm()

    return render(request, 'checks/index.html', {'form': form})
