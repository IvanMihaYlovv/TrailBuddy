from django.conf import settings
from django.core.exceptions import ValidationError
from django.core.validators import MinValueValidator, MaxValueValidator, MinLengthValidator
from django.db import models
from django.urls import reverse
from django.utils import timezone

from trailbuddy.common.models import TimeStampedModel
from trailbuddy.hikes.choices import HikeStatusChoices


class HikeQuerySet(models.QuerySet):
    def upcoming(self):
        return self.filter(
            status=HikeStatusChoices.PLANNED,
            start_datetime__gte=timezone.now(),
        ).order_by('start_datetime')

    def past(self):
        return self.filter(start_datetime__lt=timezone.now())


class Hike(TimeStampedModel):
    title = models.CharField(
        max_length=100,
        validators=[
            MinLengthValidator(5),
        ],
    )

    trail = models.ForeignKey(
        to='trails.Trail',
        on_delete=models.CASCADE,
        related_name='hikes',
    )

    organizer = models.ForeignKey(
        to=settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='organized_hikes',
    )

    participants = models.ManyToManyField(
        to=settings.AUTH_USER_MODEL,
        related_name='joined_hikes',
        blank=True,
    )

    start_datetime = models.DateTimeField()

    meeting_point = models.CharField(
        max_length=150,
    )

    max_participants = models.PositiveSmallIntegerField(
        default=10,
        validators=[
            MinValueValidator(2),
            MaxValueValidator(50),
        ],
    )

    description = models.TextField(
        blank=True,
    )

    status = models.CharField(
        max_length=20,
        choices=HikeStatusChoices.choices,
        default=HikeStatusChoices.PLANNED,
    )

    objects = HikeQuerySet.as_manager()

    class Meta:
        ordering = ('start_datetime', )
        permissions = [
            ('moderate_hike', 'Can edit and cancel hikes of other users'),
        ]

    def __str__(self):
        return self.title

    def clean(self):
        super().clean()

        if self.pk is None and self.start_datetime and self.start_datetime < timezone.now():
            raise ValidationError({
                'start_datetime': 'The hike cannot start in the past.',
            })

    def get_absolute_url(self):
        return reverse('hike-details', kwargs={'pk': self.pk})

    @property
    def spots_left(self) -> int:
        return max(self.max_participants - self.participants.count(), 0)

    @property
    def is_full(self) -> bool:
        return self.spots_left == 0

    @property
    def is_upcoming(self) -> bool:
        return self.status == HikeStatusChoices.PLANNED and self.start_datetime >= timezone.now()

    def is_owner(self, user) -> bool:
        return user.is_authenticated and self.organizer_id == user.pk

    def can_be_managed_by(self, user) -> bool:
        return self.is_owner(user) or user.has_perm('hikes.moderate_hike')

    def is_participant(self, user) -> bool:
        return user.is_authenticated and self.participants.filter(pk=user.pk).exists()

    def can_join(self, user) -> bool:
        return (
            user.is_authenticated
            and self.is_upcoming
            and not self.is_full
            and not self.is_owner(user)
            and not self.is_participant(user)
        )
