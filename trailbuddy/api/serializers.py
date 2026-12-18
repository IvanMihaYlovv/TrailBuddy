from django.contrib.auth import get_user_model
from rest_framework import serializers

from trailbuddy.hikes.models import Hike
from trailbuddy.reviews.models import Review
from trailbuddy.trails.models import Trail, Region

UserModel = get_user_model()


class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = UserModel
        fields = ['id', 'username']


class RegionSerializer(serializers.ModelSerializer):
    class Meta:
        model = Region
        fields = ['id', 'name', 'slug']


class ReviewSerializer(serializers.ModelSerializer):
    author = UserSerializer(read_only=True)

    class Meta:
        model = Review
        fields = ['id', 'author', 'rating', 'title', 'content', 'created_at']


class TrailSerializer(serializers.ModelSerializer):
    owner = UserSerializer(read_only=True)
    region_name = serializers.CharField(source='region.name', read_only=True)
    average_rating = serializers.ReadOnlyField()

    class Meta:
        model = Trail
        fields = [
            'id', 'name', 'description', 'region', 'region_name', 'owner', 'difficulty',
            'length_km', 'elevation_gain', 'duration_hours', 'start_point', 'tags',
            'average_rating', 'created_at',
        ]

    def validate(self, data):
        length_km = data.get('length_km')
        duration_hours = data.get('duration_hours')

        if length_km and duration_hours and length_km / duration_hours > 10:
            raise serializers.ValidationError('The duration looks too short for this length.')

        return data


class TrailDetailsSerializer(TrailSerializer):
    reviews = ReviewSerializer(many=True, read_only=True)

    class Meta(TrailSerializer.Meta):
        fields = TrailSerializer.Meta.fields + ['reviews']


class HikeSerializer(serializers.ModelSerializer):
    organizer = UserSerializer(read_only=True)
    participants = UserSerializer(many=True, read_only=True)
    trail_name = serializers.CharField(source='trail.name', read_only=True)
    spots_left = serializers.ReadOnlyField()

    class Meta:
        model = Hike
        fields = [
            'id', 'title', 'trail', 'trail_name', 'organizer', 'participants', 'start_datetime',
            'meeting_point', 'max_participants', 'spots_left', 'status',
        ]
