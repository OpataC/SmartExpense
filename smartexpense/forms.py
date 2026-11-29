from django import forms
from .models import Expense


class ExpenseForm(forms.ModelForm):
    class Meta:
        model = Expense
        fields = ['title', 'amount', 'currency', 'mpesa_type', 'category', 'date', 'notes']
        labels = {
            'mpesa_type': 'M-Pesa Payment Type',
        }
        widgets = {
            'title': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'e.g., Grocery shopping at Naivas, Uber ride, Wi-Fi bill'
            }),
            'amount': forms.NumberInput(attrs={
                'class': 'form-control',
                'step': '0.01',
                'placeholder': '0.00'
            }),
            'currency': forms.Select(attrs={'class': 'form-select'}),
            'mpesa_type': forms.Select(attrs={'class': 'form-select'}),
            'category': forms.Select(attrs={'class': 'form-select'}),
            'date': forms.DateInput(attrs={
                'class': 'form-control',
                'type': 'date'
            }),
            'notes': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 3,
                'placeholder': 'Optional: Add M-Pesa transaction code, receipt number, or extra context...'
            }),
        }
        help_texts = {
            'mpesa_type': 'Automatically calculates official Safaricom M-Pesa transaction fees for KES payments.',
            'notes': 'Optional — record M-Pesa reference code, vendor details, or why this expense occurred.'
        }
