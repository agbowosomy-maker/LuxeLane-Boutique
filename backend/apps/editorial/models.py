from django.conf import settings
from django.db import models
from django.utils.text import slugify


class EditorialCategory(models.Model):

    name = models.CharField(max_length=100, unique=True)
    slug = models.SlugField(max_length=120, unique=True)
    description = models.TextField(blank=True)
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ["name"]
        verbose_name_plural = "Editorial categories"

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name)

        super().save(*args, **kwargs)

    def __str__(self):
        return self.name


class EditorialPost(models.Model):

    class Status(models.TextChoices):
        DRAFT = "DRAFT", "Draft"
        PUBLISHED = "PUBLISHED", "Published"
        ARCHIVED = "ARCHIVED", "Archived"

    category = models.ForeignKey(
        EditorialCategory,
        on_delete=models.PROTECT,
        related_name="posts",
    )

    author = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name="editorial_posts",
    )

    title = models.CharField(max_length=200)
    slug = models.SlugField(max_length=220, unique=True)
    excerpt = models.CharField(max_length=300)
    content = models.TextField()

    cover_image = models.ImageField(
        upload_to="editorial/covers/",
        blank=True,
        null=True,
    )

    read_time_minutes = models.PositiveIntegerField(default=3)

    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.DRAFT,
    )

    is_featured = models.BooleanField(default=False)

    published_at = models.DateTimeField(
        null=True,
        blank=True,
    )

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-published_at", "-created_at"]
        indexes = [
            models.Index(fields=["status", "published_at"]),
            models.Index(fields=["category", "status"]),
        ]

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.title)

        super().save(*args, **kwargs)

    def __str__(self):
        return self.title


class FrequentlyAskedQuestion(models.Model):

    class Group(models.TextChoices):
        SHOPPING = "SHOPPING", "Shopping"
        ORDERS = "ORDERS", "Orders"
        DELIVERY = "DELIVERY", "Delivery"
        RETURNS = "RETURNS", "Returns"
        BEAUTY = "BEAUTY", "Beauty"
        ACCOUNT = "ACCOUNT", "Account"

    question = models.CharField(max_length=250)
    answer = models.TextField()

    group = models.CharField(
        max_length=20,
        choices=Group.choices,
        default=Group.SHOPPING,
    )

    display_order = models.PositiveIntegerField(default=0)
    is_active = models.BooleanField(default=True)

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["group", "display_order"]

    def __str__(self):
        return self.question