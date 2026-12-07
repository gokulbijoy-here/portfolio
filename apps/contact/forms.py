"""Contact form with validation and honeypot spam protection."""

from django import forms

from .models import ContactMessage


class ContactForm(forms.ModelForm):
    # Honeypot field: must remain blank; bots often autofill it.
    website = forms.CharField(required=False, widget=forms.TextInput(attrs={"tabindex": "-1", "autocomplete": "off"}))

    class Meta:
        model = ContactMessage
        fields = ["name", "email", "subject", "message"]

    def clean_website(self):
        value = self.cleaned_data.get("website", "").strip()
        if value:
            raise forms.ValidationError("Spam submission detected.")
        return value

    def clean_name(self):
        name = self.cleaned_data.get("name", "").strip()
        if len(name) < 2:
            raise forms.ValidationError("Please enter your name (at least 2 characters).")
        return name

    def clean_subject(self):
        subject = self.cleaned_data.get("subject", "").strip()
        if len(subject) < 3:
            raise forms.ValidationError("Please enter a subject (at least 3 characters).")
        return subject

    def clean_message(self):
        message = self.cleaned_data.get("message", "").strip()
        if len(message) < 10:
            raise forms.ValidationError("Please enter a message (at least 10 characters).")
        return message
