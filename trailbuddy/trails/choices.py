from django.db import models


class DifficultyChoices(models.TextChoices):
    EASY = 'easy', 'Easy'
    MODERATE = 'moderate', 'Moderate'
    HARD = 'hard', 'Hard'
    EXTREME = 'extreme', 'Extreme'


class TrailSortChoices(models.TextChoices):
    NEWEST = '-created_at', 'Newest first'
    OLDEST = 'created_at', 'Oldest first'
    SHORTEST = 'length_km', 'Shortest first'
    LONGEST = '-length_km', 'Longest first'
    BEST_RATED = '-avg_rating', 'Best rated'
    NAME = 'name', 'Name (A-Z)'
