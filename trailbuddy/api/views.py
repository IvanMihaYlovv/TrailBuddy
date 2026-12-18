from django.contrib.auth import authenticate
from django.shortcuts import get_object_or_404
from django.utils import timezone
from django.views.generic import TemplateView
from rest_framework import generics, status
from rest_framework.authtoken.models import Token
from rest_framework.permissions import AllowAny, IsAuthenticated, IsAuthenticatedOrReadOnly
from rest_framework.response import Response
from rest_framework.views import APIView

from trailbuddy.api.exceptions import HikeMembershipConflict
from trailbuddy.api.permissions import IsOwnerOrModeratorOrReadOnly
from trailbuddy.api.serializers import TrailSerializer, TrailDetailsSerializer, HikeSerializer, RegionSerializer
from trailbuddy.hikes.models import Hike
from trailbuddy.hikes.tasks import notify_organizer_about_new_participant
from trailbuddy.trails.models import Trail, Region


class TrailListCreateApiView(generics.ListCreateAPIView):
    serializer_class = TrailSerializer
    permission_classes = [IsAuthenticatedOrReadOnly]

    def get_queryset(self):
        queryset = Trail.objects.select_related('region', 'owner').prefetch_related('tags')

        difficulty = self.request.query_params.get('difficulty')
        region = self.request.query_params.get('region')

        if difficulty:
            queryset = queryset.filter(difficulty=difficulty)

        if region:
            queryset = queryset.filter(region__slug=region)

        return queryset

    def perform_create(self, serializer):
        serializer.save(owner=self.request.user)


class TrailDetailsApiView(generics.RetrieveUpdateDestroyAPIView):
    queryset = Trail.objects.select_related('region', 'owner').prefetch_related('tags', 'reviews__author')
    serializer_class = TrailDetailsSerializer
    permission_classes = [IsAuthenticatedOrReadOnly, IsOwnerOrModeratorOrReadOnly]


class RegionListApiView(generics.ListAPIView):
    queryset = Region.objects.all()
    serializer_class = RegionSerializer


class UpcomingHikesApiView(generics.ListAPIView):
    serializer_class = HikeSerializer
    permission_classes = [AllowAny]

    def get_queryset(self):
        return Hike.objects.filter(
            status='planned',
            start_datetime__gte=timezone.now(),
        ).select_related('trail', 'organizer').prefetch_related('participants').order_by('start_datetime')


class HikeMembershipApiView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request, pk):
        hike = get_object_or_404(Hike, pk=pk)

        if not hike.can_join(request.user):
            raise HikeMembershipConflict('You cannot join this hike.')

        hike.participants.add(request.user)
        notify_organizer_about_new_participant.delay(hike.pk, request.user.username)

        serializer = HikeSerializer(hike)
        return Response(serializer.data, status=status.HTTP_200_OK)

    def delete(self, request, pk):
        hike = get_object_or_404(Hike, pk=pk)

        if not hike.is_participant(request.user):
            raise HikeMembershipConflict('You are not a participant in this hike.')

        hike.participants.remove(request.user)
        return Response(status=status.HTTP_204_NO_CONTENT)


class ApiLoginView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        username = request.data.get('username')
        password = request.data.get('password')

        user = authenticate(request, username=username, password=password)

        if user is None:
            return Response({'error': 'Invalid credentials'}, status=status.HTTP_401_UNAUTHORIZED)

        token, created = Token.objects.get_or_create(user=user)
        return Response({'token': token.key})


class ApiDocsView(TemplateView):
    template_name = 'api/api-docs.html'
