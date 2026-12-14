import pytest

import django
import os
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'eventbook.settings')
django.setup()

from django.contrib.auth.models import User as AuthUser
from users.models import User
from events.models import Event
from bookings.models import Booking


@pytest.fixture
def client():
    """Django test client fixture."""
    from django.test import Client
    return Client()


@pytest.fixture
def auth_user():
    user, created = AuthUser.objects.get_or_create(username='testuser', defaults={'email': 'test@example.com'})
    if created:
        user.set_password('testpass123')
        user.save()
    return user


@pytest.fixture
def domain_user(auth_user):
    user, created = User.objects.get_or_create(django_user=auth_user, defaults={'name': 'Test User'})
    return user


@pytest.fixture
def event():
    from datetime import timedelta
    event = Event.objects.create(
        name='Тестовое мероприятие',
        slug='test-mероприятие',
        date=django.utils.timezone.now() + timedelta(days=7),
        venue='Тестовый зал',
        seats=100,
        price=500.00,
    )
    return event