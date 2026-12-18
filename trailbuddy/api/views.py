from django.contrib.auth import authenticate
from django.db.models import Avg
from django.shortcuts import get_object_or_404
from rest_framework import generics, status
from rest_framework.authtoken.models import Token
from rest_framework.permissions import AllowAny, IsAuthenticated, IsAuthenticatedOrReadOnly
from rest_framework.response import Response
from rest_framework.views import APIView
from django.views.generic import TemplateView

from trailbuddy.api.exceptions import HikeMembershipConflict
from trailbuddy.api.permissions import IsOwnerOrModeratorOrReadOnly
from trailbuddy.api.serializers import TrailSerializer, TrailDetailsSerializer, HikeSerializer, RegionSerializer
from trailbuddy.hikes.models import Hike
from trailbuddy.hikes.services import HikeMembershipService, HikeMembershipError
from trailbuddy.trails.models import Trail, Region


class TrailQuerySetMixin:
    def get_queryset(self):
        return Trail.objects.select_related('region', 'owner').prefetch_related('tags').annotate(
            avg_rating=Avg('reviews__rating'),
        )


class TrailListCreateApiView(TrailQuerySetMixin, generics.ListCreateAPIView):
    serializer_class = TrailSerializer

    def get_queryset(self):
        queryset = super().get_queryset()

        difficulty = self.request.query_params.get('difficulty')
        region = self.request.query_params.get('region')

        if difficulty:
            queryset = queryset.filter(difficulty=difficulty)

        if region:
            queryset = queryset.filter(region__slug=region)

        return queryset

    def perform_create(self, serializer):
        serializer.save(owner=self.request.user)


class TrailDetailsApiView(TrailQuerySetMixin, generics.RetrieveUpdateDestroyAPIView):
    serializer_class = TrailDetailsSerializer
    permission_classes = [IsAuthenticatedOrReadOnly, IsOwnerOrModeratorOrReadOnly]

    def get_queryset(self):
        return super().get_queryset().prefetch_related('reviews__author')


class RegionListApiView(generics.ListAPIView):
    queryset = Region.objects.all()
    serializer_class = RegionSerializer
    pagination_class = None


class UpcomingHikesApiView(generics.ListAPIView):
    serializer_class = HikeSerializer
    permission_classes = [AllowAny]

    def get_queryset(self):
        return Hike.objects.upcoming().select_related('trail', 'organizer').prefetch_related('participants')


class HikeMembershipApiView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request, pk):
        """Join the hike"""
        hike = get_object_or_404(Hike, pk=pk)

        try:
            HikeMembershipService(hike, request.user).join()
        except HikeMembershipError as e:
            raise HikeMembershipConflict(detail=str(e))

        return Response(HikeSerializer(hike).data, status=status.HTTP_200_OK)

    def delete(self, request, pk):
        """Leave the hike"""
        hike = get_object_or_404(Hike, pk=pk)

        try:
            HikeMembershipService(hike, request.user).leave()
        except HikeMembershipError as e:
            raise HikeMembershipConflict(detail=str(e))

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
    """A normal Django page that explains the API and calls it with JavaScript."""
    template_name = 'api/api-docs.html'
