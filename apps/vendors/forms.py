from django import forms
from .models import Vendor

class VendorForm(forms.ModelForm):
    class Meta:
        model = Vendor
        fields = [
            'company_name', 'category', 'gst_number', 'pan_number',
            'contact_person', 'email', 'phone', 'designation',
            'address', 'city', 'state', 'pincode',
            'bank_name', 'account_number', 'ifsc_code', 'status', 'notes'
        ]
        widgets = {
            'address': forms.Textarea(attrs={'rows': 3, 'placeholder': 'Full office address...'}),
            'notes': forms.Textarea(attrs={'rows': 2, 'placeholder': 'Internal notes or tags...'}),
        }
