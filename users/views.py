from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.contrib.auth.views import LoginView, LogoutView
from django.shortcuts import redirect, render
from django.urls import reverse_lazy
from django.views import View
from django.views.generic import DetailView, TemplateView, UpdateView

from bookings.models import Booking
from users.forms import UserRegistrationForm
from users.models import User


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


class UserProfileView(LoginRequiredMixin, DetailView):
    """Просмотр профиля пользователя и его бронирований."""

    model = User
    template_name = "users/profile.html"
    context_object_name = "profile_user"

    def get_object(self, queryset=None):
        return User.objects.get(django_user=self.request.user)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["user_bookings"] = Booking.objects.filter(user=self.object).select_related("event")
        return context


class UserProfileUpdateView(LoginRequiredMixin, UserPassesTestMixin, UpdateView):
    """Редактирование профиля — только владельцем."""

    model = User
    fields = ["name"]
    template_name = "users/profile_update.html"
    context_object_name = "profile_user"

    def get_object(self, queryset=None):
        return User.objects.get(django_user=self.request.user)

    def test_func(self):
        return self.get_object().django_user_id == self.request.user.pk

    def get_success_url(self):
        return reverse_lazy("users:profile")
