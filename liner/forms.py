from django import forms
from django.contrib.auth.models import User
from django.contrib.auth.forms import UserCreationForm
from .models import CourtDocument

class DocumentUploadForm(forms.ModelForm):
    class Meta:
        model = CourtDocument
        fields = ['original_file']

class EmailRegistrationForm(UserCreationForm):
    email = forms.EmailField(required=True)

    class Meta:
        model = User
        fields = ("email",)

    def save(self, commit=True):
        user = super().save(commit=False)
        user.username = self.cleaned_data["email"] # Sets username as email
        user.email = self.cleaned_data["email"]
        if commit:
            user.save()
        return user