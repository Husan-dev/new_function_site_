from django import forms
from django.contrib.auth.models import User
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm, PasswordChangeForm
from .models import UserProfile


class RegisterForm(UserCreationForm):
    first_name = forms.CharField(max_length=50)
    last_name  = forms.CharField(max_length=50)
    email      = forms.EmailField()

    class Meta:
        model  = User
        fields = ['username', 'first_name', 'last_name', 'email', 'password1', 'password2']

    def clean_email(self):
        email = self.cleaned_data.get('email')
        if User.objects.filter(email=email).exists():
            raise forms.ValidationError("Bu email bazada borrr")
        return email


class LoginForm(AuthenticationForm):
    pass


class ChangePasswordForm(PasswordChangeForm):
    pass


class ProfileForm(forms.ModelForm):
    first_name = forms.CharField(max_length=50, required=False)
    last_name  = forms.CharField(max_length=50, required=False)
    email      = forms.EmailField(required=False)

    class Meta:
        model   = UserProfile
        fields  = ['bio', 'image', 'phone', 'birth_date']
        widgets = {'birth_date': forms.DateInput(attrs={'type': 'date'})}


class ResetEmailForm(forms.Form):
    email = forms.EmailField(label="Email")

    def clean_email(self):
        email = self.cleaned_data.get('email')
        if not User.objects.filter(email=email).exists():
            raise forms.ValidationError("Bu email bilan royxatdan otmagansiz")
        return email


class ResetCodeForm(forms.Form):
    code = forms.CharField(max_length=6, min_length=6, label="Tasdiqlash kodi")


class SetNewPasswordForm(forms.Form):
    password1 = forms.CharField(widget=forms.PasswordInput, min_length=8, label="Yangi parol")
    password2 = forms.CharField(widget=forms.PasswordInput, label="Parolni tasdiqlang")

    def clean(self):
        password = self.cleaned_data.get('password1')
        password2 = self.cleaned_data.get('password2')
        if password and password2 and password != password2:
            raise forms.ValidationError("Parol togri kelmadii")
        return self.cleaned_data
