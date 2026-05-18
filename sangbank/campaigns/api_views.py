"""
BloodConnect — Campaigns API Views
REST endpoints for Campaigns, TimeSlots, and Registrations.
"""
from rest_framework import viewsets, filters
from rest_framework.decorators import action
from rest_framework.response import Response
from django_filters.rest_framework import DjangoFilterBackend
from django.db.models import Count
from datetime import date

from .models import Campaign, TimeSlot, Registration
from .serializers import (
    CampaignListSerializer, CampaignDetailSerializer,
    TimeSlotSerializer, RegistrationSerializer,
)


class CampaignViewSet(viewsets.ReadOnlyModelViewSet):
    """
    API endpoint for blood donation campaigns.

    list:   GET /api/campaigns/
    detail: GET /api/campaigns/{id}/

    Filters: city, is_active, hospital__id
    Search:  name, city, hospital__name
    Order:   date, created_at, city
    """
    queryset = Campaign.objects.select_related('hospital').prefetch_related('slots').order_by('date')
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['city', 'is_active', 'hospital__id']
    search_fields = ['name', 'city', 'hospital__name', 'description']
    ordering_fields = ['date', 'created_at', 'city', 'name']

    def get_serializer_class(self):
        if self.action == 'retrieve':
            return CampaignDetailSerializer
        return CampaignListSerializer

    @action(detail=False, methods=['get'], url_path='upcoming')
    def upcoming(self, request):
        """GET /api/campaigns/upcoming/ — active campaigns from today onwards."""
        qs = self.get_queryset().filter(is_active=True, date__gte=date.today()).order_by('date')
        serializer = CampaignListSerializer(qs, many=True)
        return Response({'count': qs.count(), 'results': serializer.data})

    @action(detail=False, methods=['get'], url_path='by-city')
    def by_city(self, request):
        """GET /api/campaigns/by-city/ — campaign count per city."""
        stats = (
            Campaign.objects.filter(is_active=True, date__gte=date.today())
            .values('city')
            .annotate(count=Count('id'))
            .order_by('-count')
        )
        return Response(list(stats))

    @action(detail=True, methods=['get'], url_path='slots')
    def slots(self, request, pk=None):
        """GET /api/campaigns/{id}/slots/ — all time slots for this campaign."""
        campaign = self.get_object()
        slots = campaign.slots.all()
        serializer = TimeSlotSerializer(slots, many=True)
        return Response({'count': slots.count(), 'results': serializer.data})

    @action(detail=True, methods=['get'], url_path='registrations')
    def registrations(self, request, pk=None):
        """GET /api/campaigns/{id}/registrations/ — all registrations for this campaign."""
        campaign = self.get_object()
        regs = Registration.objects.filter(
            slot__campaign=campaign
        ).exclude(status='cancelled').select_related('donor__user', 'slot')
        serializer = RegistrationSerializer(regs, many=True)
        return Response({'count': regs.count(), 'results': serializer.data})


class TimeSlotViewSet(viewsets.ReadOnlyModelViewSet):
    """
    API endpoint for campaign time slots.

    list:   GET /api/time-slots/
    detail: GET /api/time-slots/{id}/

    Filters: campaign__id, campaign__city
    Order:   start_time, capacity
    """
    queryset = TimeSlot.objects.select_related('campaign__hospital').order_by('campaign__date', 'start_time')
    filter_backends = [DjangoFilterBackend, filters.OrderingFilter]
    filterset_fields = ['campaign__id', 'campaign__city']
    ordering_fields = ['start_time', 'capacity']
    serializer_class = TimeSlotSerializer

    @action(detail=False, methods=['get'], url_path='available')
    def available(self, request):
        """GET /api/time-slots/available/ — slots that still have open spots."""
        available_slots = [s for s in self.get_queryset() if not s.is_full]
        serializer = TimeSlotSerializer(available_slots, many=True)
        return Response({'count': len(available_slots), 'results': serializer.data})


class RegistrationViewSet(viewsets.ReadOnlyModelViewSet):
    """
    API endpoint for campaign registrations.

    list:   GET /api/registrations/
    detail: GET /api/registrations/{id}/

    Filters: status, donor__blood_group, slot__campaign__city
    Search:  donor__user__username, slot__campaign__name
    Order:   registered_at, status
    """
    queryset = Registration.objects.select_related(
        'donor__user', 'slot__campaign__hospital'
    ).order_by('-registered_at')
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['status', 'donor__blood_group', 'slot__campaign__city']
    search_fields = ['donor__user__username', 'slot__campaign__name']
    ordering_fields = ['registered_at', 'status']
    serializer_class = RegistrationSerializer

    @action(detail=False, methods=['get'], url_path='statistics')
    def statistics(self, request):
        """GET /api/registrations/statistics/ — registration statistics."""
        total = Registration.objects.count()
        confirmed = Registration.objects.filter(status='confirmed').count()
        pending = Registration.objects.filter(status='pending').count()
        cancelled = Registration.objects.filter(status='cancelled').count()
        attended = Registration.objects.filter(attended=True).count()
        return Response({
            'total_registrations': total,
            'confirmed': confirmed,
            'pending': pending,
            'cancelled': cancelled,
            'attended': attended,
        })
