import pytest
from django.contrib.auth.models import User as AuthUser
from django.urls import reverse
from django.utils import timezone
from datetime import timedelta
from users.models import User
from bookings.models import Booking
from events.models import Event


@pytest.mark.django_db
class TestViews:
    def test_bookings_list_anonymous(self, client, event, domain_user):
        """Список бронирований доступен анонимным пользователям."""
        response = client.get('/bookings/')
        assert response.status_code == 200

    def test_bookings_list_authenticated(self, client, domain_user, event, auth_user):
        """Список бронирований для авторизованного пользователя."""
        client.force_login(auth_user)
        response = client.get('/bookings/')
        assert response.status_code == 200

    def test_booking_detail_self(self, client, domain_user, event, auth_user):
        """Детали бронирования доступны владельцу."""
        booking = Booking.objects.create(
            event=event, user=domain_user, tickets_count=2, status=Booking.Status.ACTIVE
        )
        client.force_login(auth_user)
        response = client.get(f'/bookings/{booking.pk}/')
        assert response.status_code == 200

    def test_booking_detail_other_user(self, client, domain_user, event, auth_user):
        """Детали бронирования недоступны другому пользователю."""
        other_user = AuthUser.objects.get_or_create(username='other', defaults={'email': 'other@e'})[0]
        other_domain, _ = User.objects.get_or_create(django_user=other_user, defaults={'name': 'Other'})
        booking = Booking.objects.create(
            event=event, user=other_domain, tickets_count=2, status=Booking.Status.ACTIVE
        )
        client.force_login(auth_user)
        response = client.get(f'/bookings/{booking.pk}/')
        assert response.status_code == 403

    def test_booking_create_auth_required(self, client):
        """Создание бронирования требует авторизации."""
        response = client.post('/bookings/create/', {})
        assert response.status_code == 302  # Перенаправление на login

    def test_booking_create_with_event(self, client, domain_user, event, auth_user):
        """Создание бронирования с предварительным выбором мероприятия."""
        client.force_login(auth_user)
        response = client.get(f'/bookings/create/?event={event.pk}')
        assert response.status_code == 200

    def test_password_change(self, client, auth_user, domain_user):
        """Смена пароля авторизованным пользователем."""
        client.force_login(auth_user)
        response = client.post('/users/password-change/', {
            'password1': 'newpassword123',
            'password2': 'newpassword123',
        })
        assert response.status_code == 302  # Успешное перенаправление

    def test_profile_view_own(self, client, domain_user, auth_user):
        """Просмотр своего профиля."""
        client.force_login(auth_user)
        response = client.get('/users/profile/')
        assert response.status_code == 200

    def test_profile_edit_own(self, client, domain_user, auth_user):
        """Редактирование своего профиля."""
        client.force_login(auth_user)
        response = client.post('/users/profile/edit/', {'name': 'Updated Name'})
        assert response.status_code == 302

    def test_profile_access_denied(self, client, domain_user, auth_user):
        """Доступ к профилю запрещен для чужих пользователей."""
        other_user = AuthUser.objects.get_or_create(username='other2', defaults={'email': 'other2@e'})[0]
        other_domain, _ = User.objects.get_or_create(django_user=other_user, defaults={'name': 'Other'})
        client.force_login(auth_user)
        response = client.get(f'/users/profile/{other_domain.pk}/')
        assert response.status_code == 403