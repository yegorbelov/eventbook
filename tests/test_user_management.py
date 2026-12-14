import pytest
from django.contrib.auth.models import User as AuthUser
from django.utils import timezone
from datetime import timedelta
from users.models import User
from bookings.models import Booking
from events.models import Event


@pytest.mark.django_db
class TestUserManagement:
    def test_auth_user_creation(self, auth_user):
        """Проверка создания auth User."""
        assert auth_user.username == 'testuser'
        assert auth_user.email == 'test@example.com'

    def test_domain_user_creation(self, domain_user):
        """Проверка создания domain User."""
        assert domain_user.name == 'Test User'
        assert domain_user.django_user is not None

    def test_event_creation(self):
        """Проверка создания Event."""
        event = Event.objects.create(
            name='Тест', slug='test', date=timezone.now() + timedelta(days=1),
            venue='Зал', seats=50, price=300.00,
        )
        assert event.name == 'Тест'
        assert event.seats == 50

    def test_booking_creation(self):
        """Проверка создания бронирования."""
        event = Event.objects.create(
            name='Мероприятие', slug='test3', date=timezone.now() + timedelta(days=1),
            venue='Зал', seats=50, price=300.00,
        )
        auth_user = AuthUser.objects.get_or_create(username='test4', defaults={'email': 't4@e'})[0]
        domain_user, _ = User.objects.get_or_create(django_user=auth_user, defaults={'name': 'User'})
        booking = Booking.objects.create(event=event, user=domain_user, tickets_count=2, status=Booking.Status.ACTIVE)
        assert booking.event == event
        assert booking.user == domain_user
        assert not booking.is_cancelled

    def test_booking_cancel(self):
        """Проверка отмены бронирования."""
        event = Event.objects.create(
            name='Мероприятие', slug='test5', date=timezone.now() + timedelta(days=1),
            venue='Зал', seats=50, price=300.00,
        )
        auth_user = AuthUser.objects.get_or_create(username='test6', defaults={'email': 't6@e'})[0]
        domain_user, _ = User.objects.get_or_create(django_user=auth_user, defaults={'name': 'User'})
        booking = Booking.objects.create(event=event, user=domain_user, tickets_count=2, status=Booking.Status.ACTIVE)
        booking.cancel()
        assert booking.is_cancelled
        assert booking.status == Booking.Status.CANCELLED

    def test_booked_seats_only_active(self):
        """booked_seats считает только активные бронирования."""
        event = Event.objects.create(
            name='Мероприятие', slug='test7', date=timezone.now() + timedelta(days=1),
            venue='Зал', seats=100, price=300.00,
        )
        auth_user = AuthUser.objects.get_or_create(username='test8', defaults={'email': 't8@e'})[0]
        domain_user, _ = User.objects.get_or_create(django_user=auth_user, defaults={'name': 'User'})
        # Активное бронирование
        b1 = Booking.objects.create(event=event, user=domain_user, tickets_count=10, status=Booking.Status.ACTIVE)
        # Отменённое бронирование
        b2 = Booking.objects.create(event=event, user=domain_user, tickets_count=5, status=Booking.Status.CANCELLED)
        # Завершённое бронирование
        b3 = Booking.objects.create(event=event, user=domain_user, tickets_count=3, status=Booking.Status.COMPLETED)
        booked = event.booked_seats()
        assert booked == 10  # Только активное