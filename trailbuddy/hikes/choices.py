from django.db import models


class HikeStatusChoices(models.TextChoices):
    PLANNED = 'planned', 'Planned'
    CANCELLED = 'cancelled', 'Cancelled'
    FINISHED = 'finished', 'Finished'
