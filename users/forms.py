from django import forms
from django.contrib.auth.models import User as AuthUser
from django.core.exceptions import ValidationError

from users.models import User


class UserRegistrationForm(forms.Form):
    """Форма регистрации нового пользователя с собственными методами валидации."""

    username = forms.CharField(
        max_length=150,
        label="Имя пользователя (логин)",
        widget=forms.TextInput(attrs={"class": "form-control"}),
    )
    email = forms.EmailField(
        label="Электронная почта",
        widget=forms.EmailInput(attrs={"class": "form-control"}),
    )
    password1 = forms.CharField(
        label="Пароль",
        widget=forms.PasswordInput(attrs={"class": "form-control"}),
    )
    password2 = forms.CharField(
        label="Подтверждение пароля",
        widget=forms.PasswordInput(attrs={"class": "form-control"}),
    )
    def clean_username(self):
        username = self.cleaned_data["username"]
        if AuthUser.objects.filter(username=username).exists():
            raise ValidationError("Пользователь с таким логином уже существует.")
        return username

    def clean_email(self):
        email = self.cleaned_data["email"]
        if AuthUser.objects.filter(email=email).exists():
            raise ValidationError("Пользователь с такой электронной почтой уже существует.")
        return email

    def clean_password2(self):
        password1 = self.cleaned_data.get("password1")
        password2 = self.cleaned_data.get("password2")
        if password1 and password2 and password1 != password2:
            raise ValidationError("Пароли не совпадают.")
        if password1 and len(password1) < 8:
            raise ValidationError("Пароль должен содержать не менее 8 символов.")
        return password2

    def save(self):
        auth_user = AuthUser.objects.create_user(
            username=self.cleaned_data["username"],
            email=self.cleaned_data["email"],
            password=self.cleaned_data["password1"],
        )
        user = User.objects.create(
            name=self.cleaned_data["name"],
            django_user=auth_user,
        )
        return user
