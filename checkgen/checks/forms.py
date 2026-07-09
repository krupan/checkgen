# checks/forms.py
from django import forms


class CheckForm(forms.Form):
    # Your Info
    my_name = forms.CharField(label="Your Name", max_length=100)
    my_address_1 = forms.CharField(label="Your Address Line 1", max_length=100, required=False)
    my_address_2 = forms.CharField(label="Your Address Line 2", max_length=100, required=False)
    my_city_state_zip = forms.CharField(label="Your City, State, Zip", max_length=100, required=False)

    # Payee Info
    payee_name = forms.CharField(label="Payee Name", max_length=100)
    payee_address_1 = forms.CharField(label="Payee Address Line 1", max_length=100, required=False)
    payee_address_2 = forms.CharField(label="Payee Address Line 2", max_length=100, required=False)
    payee_city_state_zip = forms.CharField(label="Payee City, State, Zip", max_length=100, required=False)

    # Bank Info
    bank_name = forms.CharField(label="Bank Name", max_length=100)
    bank_address_1 = forms.CharField(label="Bank Address Line 1", max_length=100, required=False)
    bank_address_2 = forms.CharField(label="Bank Address Line 2", max_length=100, required=False)
    bank_city_state_zip = forms.CharField(label="Bank City, State, Zip", max_length=100, required=False)

    # Check Details
    check_date = forms.DateField(label="Date", widget=forms.DateInput(attrs={'type': 'date'}))
    payment_amount = forms.DecimalField(label="Payment Amount", max_digits=10, decimal_places=2)
    routing_number = forms.CharField(label="Routing Number", max_length=9)
    account_number = forms.CharField(label="Account Number", max_length=20)
    check_number = forms.CharField(label="Check Number", max_length=10)
