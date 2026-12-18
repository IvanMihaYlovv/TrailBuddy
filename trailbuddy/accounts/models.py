from datetime import date

from django.contrib.auth import models as auth_models
from django.core.validators import MinLengthValidator
from django.db import models

from trailbuddy.accounts.choices import ExperienceLevelChoices
from trailbuddy.accounts.managers import AppUserManager
from trailbuddy.common.validators import FileSizeValidator, OnlyLettersValidator


class AppUser(auth_models.AbstractUser):
    email = models.EmailField(
        unique=True,
        error_messages={
            'unique': 'A user with this email already exists.',
        },
    )

    objects = AppUserManager()

    REQUIRED_FIELDS = ['email']

    class Meta:
        ordering = ('username', )

    def __str__(self):
        return self.username

    @property
    def is_moderator(self) -> bool:
        return self.groups.filter(name='Moderators').exists() or self.is_superuser


class Profile(models.Model):
    user = models.OneToOneField(
        to=AppUser,
        on_delete=models.CASCADE,
        primary_key=True,
        related_name='profile',
    )

    first_name = models.CharField(
        max_length=30,
        blank=True,
        validators=[
            MinLengthValidator(2),
            OnlyLettersValidator(),
        ],
    )

    last_name = models.CharField(
        max_length=30,
        blank=True,
        validators=[
            MinLengthValidator(2),
            OnlyLettersValidator(),
        ],
    )

    bio = models.TextField(
        max_length=500,
        blank=True,
    )

    city = models.CharField(
        max_length=50,
        blank=True,
    )

    date_of_birth = models.DateField(
        null=True,
        blank=True,
    )

    experience_level = models.CharField(
        max_length=20,
        choices=ExperienceLevelChoices.choices,
        default=ExperienceLevelChoices.BEGINNER,
    )

    profile_picture = models.ImageField(
        upload_to='profile_pictures/',
        null=True,
        blank=True,
        validators=[
            FileSizeValidator(5),
        ],
    )

    favourite_trails = models.ManyToManyField(
        to='trails.Trail',
        related_name='favourited_by',
        blank=True,
    )

    last_activity = models.DateTimeField(
        null=True,
        blank=True,
    )

    def __str__(self):
        return f'Profile of {self.user.username}'

    def get_full_name(self) -> str:
        if self.first_name and self.last_name:
            return f'{self.first_name} {self.last_name}'

        return self.first_name or self.last_name or self.user.username

    @property
    def age(self):
        if not self.date_of_birth:
            return None

        today = date.today()
        years = today.year - self.date_of_birth.year

        if (today.month, today.day) < (self.date_of_birth.month, self.date_of_birth.day):
            years -= 1

        return years
