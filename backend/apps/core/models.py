from django.db import models


class TransactionalEmail(models.Model):
    class Status(models.TextChoices):
        PENDING = "PENDING", "Pending"
        SENT = "SENT", "Sent"
        FAILED = "FAILED", "Failed"

    recipient = models.EmailField()
    
    subject = models.CharField(max_length=255)
    
    template_name = models.CharField(max_length=150)
    
    context = models.JSONField(default=dict, blank=True)
    
    idempotency_key = models.CharField(
        max_length=255,
        unique=True,
    )
    
    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.PENDING,
    )
    
    attempts = models.PositiveIntegerField(default=0)
    
    last_error = models.TextField(blank=True)
    
    sent_at = models.DateTimeField(
        null=True,
        blank=True,
    )
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]
        indexes = [
            models.Index(fields=["status", "attempts"]),
        ]

    def __str__(self):
        return f"{self.recipient} - {self.subject} ({self.status})"