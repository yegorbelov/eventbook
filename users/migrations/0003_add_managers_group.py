from django.contrib.auth.models import Group, Permission
from django.contrib.contenttypes.models import ContentType
from django.db import migrations


def create_managers_group(apps, schema_editor):
    """Создаёт группу 'Менеджеры' с набором разрешений."""
    managers_group, _ = Group.objects.get_or_create(name="Менеджеры")

    permissions = [
        ("bookings", "view_booking"),
        ("bookings", "change_booking"),
        ("events", "view_event"),
    ]
    for app_label, codename in permissions:
        content_type = ContentType.objects.db_manager(schema_editor.connection.alias).get(
            app_label=app_label, model=codename.split("_")[-1]
        )
        permission = Permission.objects.db_manager(schema_editor.connection.alias).get(
            content_type=content_type, codename=codename
        )
        managers_group.permissions.add(permission)


def remove_managers_group(apps, schema_editor):
    Group.objects.db_manager(schema_editor.connection.alias).filter(
        name="Менеджеры"
    ).delete()


class Migration(migrations.Migration):

    dependencies = [
        ("users", "0002_user_django_user"),
    ]

    operations = [
        migrations.RunPython(create_managers_group, remove_managers_group),
    ]
