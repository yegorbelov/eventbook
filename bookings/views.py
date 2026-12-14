from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin
from django.db.models import Count, F, Q, Sum
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse_lazy
from django.views.decorators.http import require_POST
from django.views.generic import CreateView, DetailView, ListView, UpdateView

from bookings.forms import BookingFilterForm, BookingForm
from bookings.mixins import DataMixin
from bookings.models import Booking
from events.models import Event
from users.models import User

PAGE_SIZE = 5

SORT_FIELDS = {
    "date": "event__date",
    "event": "event__name",
    "user": "user__name",
    "tickets": "tickets_count",
}
DEFAULT_SORT = "date"


class BookingListView(DataMixin, ListView):
    """Список активных бронирований с фильтрацией, сортировкой и пагинацией."""

    model = Booking
    template_name = "bookings/booking_list.html"
    context_object_name = "bookings"
    title = "Бронирования"
    paginate_by = PAGE_SIZE

    def get_queryset(self):
        form = BookingFilterForm(self.request.GET)
        form.is_valid()
        data = form.cleaned_data

        queryset = Booking.objects.active().filter(
            user__django_user=self.request.user
        )

        if data.get("q"):
            queryset = queryset.filter(
                Q(event__name__icontains=data["q"])
                | Q(user__name__icontains=data["q"])
            )
        if data.get("date"):
            queryset = queryset.for_date(data["date"])
        if data.get("event"):
            queryset = queryset.filter(event=data["event"])
        if data.get("user"):
            queryset = queryset.filter(user=data["user"])

        sort = data.get("sort") or DEFAULT_SORT
        sort_field = SORT_FIELDS[sort]
        queryset = (
            queryset.annotate(
                event_name=F("event__name"),
                event_date=F("event__date"),
                user_name=F("user__name"),
            )
            .values(
                "id",
                "event_name",
                "event_date",
                "user_name",
                "tickets_count",
                "status",
            )
            .order_by(sort_field, "id")
        )
        return queryset

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["filter_form"] = BookingFilterForm(self.request.GET)
        return context


class BookingDetailView(DataMixin, DetailView):
    """Страница детальной информации об отдельном бронировании (только владелец)."""

    model = Booking
    template_name = "bookings/booking_detail.html"
    context_object_name = "booking"
    title = "Детали бронирования"

    def get_queryset(self):
        return Booking.objects.select_related("event", "user").filter(
            user__django_user=self.request.user
        )


class BookingCreateView(LoginRequiredMixin, DataMixin, CreateView):
    """Создание бронирования. Владелец назначается с сервера из request.user."""

    model = Booking
    form_class = BookingForm
    template_name = "bookings/booking_form.html"
    def get_initial(self):
        initial = super().get_initial()
        event_id = self.request.GET.get("event", "")
        if event_id.isdigit():
            initial["event"] = int(event_id)
        return initial

    def form_valid(self, form):
        try:
            domain_user = User.objects.get(django_user=self.request.user)
        except User.DoesNotExist:
            messages.error(
                self.request,
                "Профиль пользователя не найден. Обратитесь к администратору.",
            )
            return self.form_invalid(form)
        form.instance.user = domain_user
        response = super().form_valid(form)
        messages.success(
            self.request, f"Бронирование №{self.object.pk} создано."
        )
        return response

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["submit_label"] = "Создать"
        return context

    def get_success_url(self):
        return reverse_lazy("bookings:detail", kwargs={"pk": self.object.pk})


class BookingUpdateView(LoginRequiredMixin, DataMixin, UpdateView):
    """Редактирование только активных бронирований."""

    model = Booking
    form_class = BookingForm
    template_name = "bookings/booking_form.html"
    title = "Редактирование бронирования"
    context_object_name = "booking"

    def get_queryset(self):
        return Booking.objects.filter(
            status=Booking.Status.ACTIVE,
            user__django_user=self.request.user,
        )

    def form_valid(self, form):
        response = super().form_valid(form)
        messages.success(self.request, "Изменения сохранены.")
        return response

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["submit_label"] = "Сохранить"
        return context

    def get_success_url(self):
        return reverse_lazy("bookings:detail", kwargs={"pk": self.object.pk})


@require_POST
def booking_cancel(request, booking_id):
    booking = get_object_or_404(
        Booking,
        pk=booking_id,
        user__django_user=request.user,
    )

    if booking.status == Booking.Status.ACTIVE:
        booking.cancel()
        messages.success(request, f"Бронирование №{booking.pk} отменено.")
    else:
        messages.error(request, "Это бронирование уже нельзя отменить.")
    return redirect("bookings:detail", booking_id=booking_id)


def statistics(request):
    statistics_data = (
        Event.objects.annotate(
            event_name=F("name"),
            bookings_count=Count(
                "bookings",
                filter=Q(bookings__status=Booking.Status.ACTIVE),
            ),
        )
        .values("event_name", "bookings_count")
        .order_by("-bookings_count", "event_name")
    )

    totals = Booking.objects.aggregate(
        bookings=Count("id", filter=Q(status=Booking.Status.ACTIVE)),
        cancelled=Count("id", filter=Q(status=Booking.Status.CANCELLED)),
        completed=Count("id", filter=Q(status=Booking.Status.COMPLETED)),
        tickets=Sum(
            "tickets_count",
            filter=Q(status=Booking.Status.ACTIVE),
        ),
    )

    return render(
        request,
        "bookings/statistics.html",
        {"statistics": statistics_data, "totals": totals},
    )
