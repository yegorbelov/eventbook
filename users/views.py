from django.contrib.auth.views import LoginView, LogoutView
from django.shortcuts import redirect, render
from django.urls import reverse_lazy
from django.views import View
from django.views.generic import TemplateView

from users.forms import UserRegistrationForm


class UserLoginView(LoginView):
    template_name = "users/login.html"


class UserLogoutView(LogoutView):
    next_page = "homepage:index"


class UserRegisterView(View):
    """Регистрация нового пользователя с отдельной страницей успешной регистрации."""

    def get(self, request):
        if request.user.is_authenticated:
            return redirect("homepage:index")
        form = UserRegistrationForm()
        return render(request, "users/register.html", {"form": form})

    def post(self, request):
        form = UserRegistrationForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect("users:register_done")
        return render(request, "users/register.html", {"form": form})


class RegisterDoneView(TemplateView):
    """Страница успешной регистрации."""

    template_name = "users/register_done.html"
