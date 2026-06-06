from django import forms
from django.forms import inlineformset_factory
from .models import RFQ, RFQItem

class RFQForm(forms.ModelForm):
    class Meta:
        model = RFQ
        fields = ['title', 'category', 'deadline', 'notes', 'invited_vendors']
        widgets = {
            'deadline': forms.DateTimeInput(attrs={'type': 'datetime-local', 'class': 'form-control'}),
            'notes': forms.Textarea(attrs={'rows': 3, 'class': 'form-control', 'placeholder': 'Internal notes or instructions...'}),
            'invited_vendors': forms.CheckboxSelectMultiple(attrs={'class': 'list-unstyled d-flex flex-wrap gap-3'}),
        }

RFQItemFormSet = inlineformset_factory(
    RFQ, RFQItem,
    fields=['item_name', 'specification', 'quantity', 'unit', 'notes'],
    extra=2,
    can_delete=True,
    widgets={
        'item_name': forms.TextInput(attrs={'placeholder': 'Item name/model...', 'class': 'form-control'}),
        'specification': forms.TextInput(attrs={'placeholder': 'Technical specifications...', 'class': 'form-control'}),
        'quantity': forms.NumberInput(attrs={'placeholder': 'Qty', 'class': 'form-control'}),
        'unit': forms.TextInput(attrs={'placeholder': 'e.g. Nos, Kg, Set', 'class': 'form-control'}),
        'notes': forms.TextInput(attrs={'placeholder': 'Delivery notes...', 'class': 'form-control'}),
    }
)
