from django import forms
from .models import Contact


class ContactForm(forms.ModelForm):
    class Meta:
        model = Contact
        fields = ('first_name', 'last_name', 'phone_number', 'message')
        widgets = {
            'first_name':forms.TextInput(attrs={'placeholder': 'Ismingiz'}),
            'last_name':forms.TextInput(attrs={'placeholder': 'Familiyangiz'}),
            'phone_number':forms.TextInput(attrs={'placeholder': '+998 90 123 45 67'}),
            'message':forms.Textarea(attrs={'placeholder':'Xabaringiz...', 'rows': 4}),
        }
