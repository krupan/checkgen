# checks/forms.py
from django import forms


class CheckForm(forms.Form):
    my_name = forms.CharField(label="Your Name", max_length=100)
    my_address = forms.CharField(label="Your Address", max_length=200, required=False)
    
    payee_name = forms.CharField(label="Payee Name", max_length=100)
    payee_address = forms.CharField(label="Payee Address", max_length=200, required=False)
    
    bank_name = forms.CharField(label="Bank Name", max_length=100)
    bank_address = forms.CharField(label="Bank Address", max_length=200, required=False)
    
    routing_number = forms.CharField(label="Routing Number", max_length=9)
    account_number = forms.CharField(label="Account Number", max_length=20)
    check_number = forms.CharField(label="Check Number", max_length=10)
