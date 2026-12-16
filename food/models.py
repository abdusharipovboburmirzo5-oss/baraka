from django.conf import settings
from django.db import models
from django.utils import timezone


class Offer(models.Model):
    """Ortib qolgan ovqat eʼloni."""

    class Category(models.TextChoices):
        BREAD = "bread", "Non va pishiriq"
        MEAL = "meal", "Tayyor ovqat"
        PRODUCE = "produce", "Meva va sabzavot"
        DAIRY = "dairy", "Sut mahsulotlari"
        OTHER = "other", "Boshqa"

    class Status(models.TextChoices):
        AVAILABLE = "available", "Mavjud"
        RESERVED = "reserved", "Band qilingan"
        COLLECTED = "collected", "Olib ketilgan"

    donor = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="offers"
    )
    reserved_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="reservations",
    )
    title = models.CharField(max_length=120)
    description = models.TextField(blank=True)
    category = models.CharField(max_length=20, choices=Category.choices, default=Category.MEAL)
    portions = models.PositiveIntegerField(default=1)
    city = models.CharField(max_length=80)
    address = models.CharField(max_length=200)
    contact = models.CharField(
        max_length=80, blank=True, help_text="Telefon yoki Telegram (faqat band qilgan kishiga koʻrinadi)"
    )
    pickup_from = models.DateTimeField()
    pickup_until = models.DateTimeField()
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.AVAILABLE)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["pickup_until"]

    def __str__(self):
        return f"{self.title} ({self.portions} porsiya)"

    @property
    def is_expired(self):
        return self.status == self.Status.AVAILABLE and self.pickup_until <= timezone.now()
