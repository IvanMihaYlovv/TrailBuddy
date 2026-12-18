from django.contrib.auth import get_user_model
from rest_framework import serializers

from trailbuddy.hikes.models import Hike
from trailbuddy.reviews.models import Review
from trailbuddy.trails.models import Trail, Region, Tag

UserModel = get_user_model()


class UserShortSerializer(serializers.ModelSerializer):
    class Meta:
        model = UserModel
        fields = ['id', 'username']


class RegionSerializer(serializers.ModelSerializer):
    class Meta:
        model = Region
        fields = ['id', 'name', 'slug']


class ReviewSerializer(serializers.ModelSerializer):
    author = UserShortSerializer(read_only=True)

    class Meta:
        model = Review
        fields = ['id', 'author', 'rating', 'title', 'content', 'created_at']
        read_only_fields = ['created_at']


class TrailSerializer(serializers.ModelSerializer):
    owner = UserShortSerializer(read_only=True)
    region = RegionSerializer(read_only=True)
    region_id = serializers.PrimaryKeyRelatedField(
        queryset=Region.objects.all(),
        source='region',
        write_only=True,
    )
    tags = serializers.SlugRelatedField(
        many=True,
        slug_field='name',
        queryset=Tag.objects.all(),
        required=False,
    )
    average_rating = serializers.SerializerMethodField()
    url = serializers.HyperlinkedIdentityField(view_name='api-trail-details')

    class Meta:
        model = Trail
        fields = [
            'id', 'url', 'name', 'description', 'region', 'region_id', 'owner', 'difficulty',
            'length_km', 'elevation_gain', 'duration_hours', 'start_point', 'tags',
            'average_rating', 'created_at',
        ]
        read_only_fields = ['created_at']

    def get_average_rating(self, obj):
        # the views annotate avg_rating, so we do not make one more query per trail
        value = getattr(obj, 'avg_rating', None)
        return round(value, 1) if value is not None else None

    def validate(self, attrs):
        length_km = attrs.get('length_km', getattr(self.instance, 'length_km', None))
        duration_hours = attrs.get('duration_hours', getattr(self.instance, 'duration_hours', None))

        if length_km and duration_hours and length_km / duration_hours > 10:
            raise serializers.ValidationError('The duration looks too short for this length.')

        return attrs


class TrailDetailsSerializer(TrailSerializer):
    reviews = ReviewSerializer(many=True, read_only=True)

    class Meta(TrailSerializer.Meta):
        fields = TrailSerializer.Meta.fields + ['reviews']


class HikeSerializer(serializers.ModelSerializer):
    organizer = UserShortSerializer(read_only=True)
    participants = UserShortSerializer(many=True, read_only=True)
    trail_name = serializers.CharField(source='trail.name', read_only=True)
    spots_left = serializers.IntegerField(read_only=True)
    details_url = serializers.SerializerMethodField()

    class Meta:
        model = Hike
        fields = [
            'id', 'title', 'trail', 'trail_name', 'organizer', 'participants', 'start_datetime',
            'meeting_point', 'max_participants', 'spots_left', 'status', 'details_url',
        ]
        read_only_fields = ['status']

    def get_details_url(self, obj):
        return obj.get_absolute_url()
