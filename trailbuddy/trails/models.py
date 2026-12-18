from django.conf import settings
from django.core.validators import MinLengthValidator, MinValueValidator, MaxValueValidator
from django.db import models
from django.db.models import Avg
from django.urls import reverse
from django.utils.text import slugify

from trailbuddy.common.models import TimeStampedModel
from trailbuddy.common.validators import FileSizeValidator
from trailbuddy.trails.choices import DifficultyChoices


class Region(models.Model):
    name = models.CharField(
        max_length=50,
        unique=True,
    )

    slug = models.SlugField(
        max_length=60,
        unique=True,
        blank=True,
    )

    description = models.TextField(
        blank=True,
    )

    class Meta:
        ordering = ('name', )

    def __str__(self):
        return self.name

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name)

        super().save(*args, **kwargs)

    def get_absolute_url(self):
        return reverse('region-details', kwargs={'slug': self.slug})


class Tag(models.Model):
    name = models.CharField(
        max_length=30,
        unique=True,
    )

    class Meta:
        ordering = ('name', )

    def __str__(self):
        return self.name


class Trail(TimeStampedModel):
    name = models.CharField(
        max_length=100,
        validators=[
            MinLengthValidator(3),
        ],
    )

    description = models.TextField(
        validators=[
            MinLengthValidator(20),
        ],
    )

    region = models.ForeignKey(
        to=Region,
        on_delete=models.PROTECT,
        related_name='trails',
    )

    owner = models.ForeignKey(
        to=settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='trails',
    )

    difficulty = models.CharField(
        max_length=20,
        choices=DifficultyChoices.choices,
        default=DifficultyChoices.MODERATE,
    )

    length_km = models.DecimalField(
        max_digits=5,
        decimal_places=1,
        validators=[
            MinValueValidator(0.1),
            MaxValueValidator(500),
        ],
    )

    elevation_gain = models.PositiveIntegerField(
        default=0,
        validators=[
            MaxValueValidator(9000),
        ],
    )

    duration_hours = models.DecimalField(
        max_digits=4,
        decimal_places=1,
        validators=[
            MinValueValidator(0.1),
            MaxValueValidator(72),
        ],
    )

    start_point = models.CharField(
        max_length=100,
    )

    photo = models.ImageField(
        upload_to='trail_photos/',
        null=True,
        blank=True,
        validators=[
            FileSizeValidator(5),
        ],
    )

    tags = models.ManyToManyField(
        to=Tag,
        related_name='trails',
        blank=True,
    )

    class Meta:
        ordering = ('-created_at', )
        constraints = [
            models.UniqueConstraint(
                fields=('name', 'region'),
                name='unique_trail_name_per_region',
            ),
        ]
        permissions = [
            ('moderate_trail', 'Can edit and delete trails of other users'),
        ]

    def __str__(self):
        return f'{self.name} ({self.region})'

    def get_absolute_url(self):
        return reverse('trail-details', kwargs={'pk': self.pk})

    def average_rating(self):
        result = self.reviews.aggregate(avg=Avg('rating'))['avg']
        return round(result, 1) if result else 0

    def is_owner(self, user) -> bool:
        return user.is_authenticated and self.owner_id == user.pk

    def can_be_managed_by(self, user) -> bool:
        return self.is_owner(user) or user.has_perm('trails.moderate_trail')
