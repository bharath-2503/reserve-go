from django.db import models
from django.conf import settings
from django.core.validators import MinValueValidator


class Service(models.Model):
    name = models.CharField(max_length=100)
    kind = models.CharField(
        max_length=10,
        choices=[
            ("barber", "Barber Shop"),
            ("hotel", "Hotel"),
            ("hall", "Function Hall"),
        ],
    )
    area = models.CharField(max_length=120)
    description = models.TextField()
    image = models.CharField(
        max_length=500, help_text="Use an HTTPS image URL or /images/room.jpg"
    )
    price = models.PositiveIntegerField(
        validators=[MinValueValidator(1)], help_text="INR per appointment, night or day"
    )
    capacity = models.PositiveIntegerField(default=1, validators=[MinValueValidator(1)])
    active = models.BooleanField(default=True)

    def __str__(self):
        return self.name


class Booking(models.Model):
    service = models.ForeignKey(Service, on_delete=models.PROTECT)
    customer = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT)
    start = models.DateTimeField()
    end = models.DateTimeField()
    guests = models.PositiveIntegerField()
    total = models.PositiveBigIntegerField()
    status = models.CharField(
        max_length=12,
        choices=[(s, s.title()) for s in ("pending", "confirmed", "cancelled")],
        default="pending",
    )
    created = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"B{self.pk} · {self.service}"

    class Meta:
        ordering = ["-created"]
        indexes = [models.Index(fields=["service", "start", "end"])]
