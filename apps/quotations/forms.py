from django import forms
from django.forms import inlineformset_factory
from .models import Quotation, QuotationItem

class QuotationForm(forms.ModelForm):
    class Meta:
        model = Quotation
        fields = ['delivery_date', 'delivery_terms', 'validity_days', 'notes']
        widgets = {
            'delivery_date': forms.DateInput(attrs={'type': 'date', 'class': 'form-control'}),
            'delivery_terms': forms.Textarea(attrs={'rows': 2, 'class': 'form-control', 'placeholder': 'Payment terms, transportation terms...'}),
            'validity_days': forms.NumberInput(attrs={'class': 'form-control', 'min': 1}),
            'notes': forms.Textarea(attrs={'rows': 2, 'class': 'form-control', 'placeholder': 'Any other notes for the buyer...'}),
        }

QuotationItemFormSet = inlineformset_factory(
    Quotation, QuotationItem,
    fields=['rfq_item', 'unit_price', 'quantity', 'gst_percentage'],
    extra=0,
    can_delete=False,
    widgets={
        'rfq_item': forms.HiddenInput(),
        'unit_price': forms.NumberInput(attrs={'class': 'form-control price-input', 'min': '0.01', 'step': '0.01'}),
        'quantity': forms.NumberInput(attrs={'class': 'form-control qty-input', 'readonly': True}),
        'gst_percentage': forms.NumberInput(attrs={'class': 'form-control gst-input', 'min': '0', 'max': '100'}),
    }
)
