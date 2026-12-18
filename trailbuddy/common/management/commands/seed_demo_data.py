from datetime import timedelta

from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group
from django.core.management import call_command
from django.core.management.base import BaseCommand
from django.utils import timezone

from trailbuddy.hikes.models import Hike
from trailbuddy.reviews.models import Review
from trailbuddy.trails.models import Trail, Region, Tag

UserModel = get_user_model()

DEMO_PASSWORD = 'TrailBuddy2026!'

TRAILS = [
    ('Musala Peak', 'Rila', 'moderate', 12.5, 950, 5.5, 'Borovets, Yastrebets lift', ['Peak', 'Hut', 'Lake'],
     'The classic route to the highest peak of the Balkans. From the top station of the lift you pass the Musala '
     'lakes and the Everest hut before the final climb.'),
    ('Seven Rila Lakes', 'Rila', 'easy', 8.0, 450, 4.0, 'Rila Lakes hut', ['Lake', 'Family friendly'],
     'A circular route above the seven glacial lakes. Very popular in summer - start early to avoid the crowds.'),
    ('Vihren Peak', 'Pirin', 'hard', 10.0, 1100, 6.5, 'Vihren hut', ['Peak', 'Ridge'],
     'Steep marble slopes lead to the highest peak of Pirin. Amazing views to Kutelo and the Banski Suhodol cirque.'),
    ('Black Peak', 'Vitosha', 'easy', 7.0, 400, 3.0, 'Aleko hut', ['Peak', 'Family friendly', 'Dog friendly'],
     'The easiest way to the top of Vitosha. Great for a half-day hike close to Sofia.'),
    ('Raiskoto Praskalo Waterfall', 'Stara Planina', 'hard', 16.0, 1300, 7.0, 'Kalofer, Panicite', ['Waterfall', 'Hut'],
     'Through the Dzhendema reserve to the highest waterfall on the Balkans and the Rai hut.'),
    ('Trigrad Gorge and Devil\'s Throat', 'Rhodopes', 'easy', 5.0, 200, 2.5, 'Trigrad village', ['Cave', 'Forest'],
     'A short walk through the marble gorge to the famous cave with the underground waterfall.'),
]


class Command(BaseCommand):
    help = 'Creates demo users, trails, hikes and reviews so the site is not empty.'

    def handle(self, *args, **options):
        call_command('create_groups')

        users = {}

        for username, group_name in (('ivan', 'Hikers'), ('maria', 'Hikers'), ('georgi', 'Hikers'),
                                     ('moderator', 'Moderators')):
            user, created = UserModel.objects.get_or_create(
                username=username,
                defaults={'email': f'{username}@trailbuddy.local'},
            )

            if created:
                user.set_password(DEMO_PASSWORD)
                user.save()

            user.groups.add(Group.objects.get(name=group_name))

            if username == 'moderator':
                user.is_staff = True
                user.save()

            users[username] = user

        owners = [users['ivan'], users['maria'], users['georgi']]

        for i, (name, region, difficulty, length, elevation, hours, start, tags, description) in enumerate(TRAILS):
            trail, created = Trail.objects.get_or_create(
                name=name,
                region=Region.objects.get(name=region),
                defaults={
                    'owner': owners[i % len(owners)],
                    'difficulty': difficulty,
                    'length_km': length,
                    'elevation_gain': elevation,
                    'duration_hours': hours,
                    'start_point': start,
                    'description': description,
                },
            )
            trail.tags.set(Tag.objects.filter(name__in=tags))

            reviewer = owners[(i + 1) % len(owners)]
            Review.objects.get_or_create(
                trail=trail,
                author=reviewer,
                defaults={
                    'rating': 5 - i % 3,
                    'title': 'Worth it!',
                    'content': 'Well marked trail, we had a great day. Take enough water with you.',
                },
            )

            if not trail.hikes.exists():
                hike = Hike.objects.create(
                    title=f'Group hike to {name}',
                    trail=trail,
                    organizer=trail.owner,
                    start_datetime=timezone.now() + timedelta(days=3 + i * 2, hours=8),
                    meeting_point=start,
                    max_participants=6 + i,
                    description='Moderate pace, breaks every hour. Bring food and water.',
                )
                hike.participants.add(reviewer)

        self.stdout.write(self.style.SUCCESS(
            f'Demo data is ready. Users: ivan, maria, georgi, moderator - password: {DEMO_PASSWORD}'
        ))
