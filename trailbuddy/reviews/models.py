from django.conf import settings
from django.core.validators import MinValueValidator, MaxValueValidator, MinLengthValidator
from django.db import models
from django.urls import reverse

from trailbuddy.common.models import TimeStampedModel


class Review(TimeStampedModel):
    trail = models.ForeignKey(
        to='trails.Trail',
        on_delete=models.CASCADE,
        related_name='reviews',
    )

    author = models.ForeignKey(
        to=settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='reviews',
    )

    rating = models.PositiveSmallIntegerField(
        validators=[
            MinValueValidator(1),
            MaxValueValidator(5),
        ],
    )

    title = models.CharField(
        max_length=80,
        validators=[
            MinLengthValidator(3),
        ],
    )

    content = models.TextField(
        max_length=1000,
        validators=[
            MinLengthValidator(10),
        ],
    )

    class Meta:
        ordering = ('-created_at', )
        constraints = [
            models.UniqueConstraint(
                fields=('trail', 'author'),
                name='one_review_per_trail_per_user',
            ),
        ]
        permissions = [
            ('moderate_review', 'Can edit and delete reviews of other users'),
        ]

    def __str__(self):
        return f'{self.author} - {self.trail.name} ({self.rating}/5)'

    def get_absolute_url(self):
        return reverse('trail-details', kwargs={'pk': self.trail_id})

    def is_owner(self, user) -> bool:
        return user.is_authenticated and self.author_id == user.pk

    def can_be_managed_by(self, user) -> bool:
        return self.is_owner(user) or user.has_perm('reviews.moderate_review')
