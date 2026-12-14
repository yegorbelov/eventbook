from django.contrib.auth.models import User as AuthUser
from django.db import models


class User(models.Model):
    name = models.CharField(
        max_length=200,
        verbose_name="Имя пользователя",
    )
    django_user = models.OneToOneField(
        AuthUser,
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        verbose_name="Пользователь Django",
    )

    def __str__(self) -> str:
        return f"[{self.pk}] {self.name}"

    class Meta:
        ordering = ["name", "pk"]
        verbose_name = "Пользователь"
        verbose_name_plural = "Пользователи"
