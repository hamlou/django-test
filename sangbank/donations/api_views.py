"""
BloodConnect — Donations API Views
REST endpoints for UrgentRequests, Donations, and RequestResponses.
"""
from rest_framework import viewsets, filters
from rest_framework.decorators import action
from rest_framework.response import Response
from django_filters.rest_framework import DjangoFilterBackend
from django.db.models import Count, Q
from django.utils import timezone

from .models import UrgentRequest, Donation, RequestResponse
from .serializers import (
    UrgentRequestListSerializer, UrgentRequestDetailSerializer,
    DonationSerializer, RequestResponseSerializer,
)


class UrgentRequestViewSet(viewsets.ReadOnlyModelViewSet):
    """
    API endpoint for urgent blood requests.

    list:   GET /api/urgent-requests/
    detail: GET /api/urgent-requests/{id}/

    Filters: blood_group, status, urgency, hospital__city
    Search:  hospital__name, blood_group, description
    Order:   deadline, created_at, urgency
    """
    queryset = UrgentRequest.objects.select_related('hospital').order_by('-created_at')
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['blood_group', 'status', 'urgency', 'hospital__city']
    search_fields = ['hospital__name', 'blood_group', 'description']
    ordering_fields = ['deadline', 'created_at', 'urgency', 'quantity_needed']

    def get_serializer_class(self):
        if self.action == 'retrieve':
            return UrgentRequestDetailSerializer
        return UrgentRequestListSerializer

    @action(detail=False, methods=['get'], url_path='open')
    def open_requests(self, request):
        """GET /api/urgent-requests/open/ — all currently open requests."""
        qs = self.get_queryset().filter(status='open').order_by('deadline')
        serializer = UrgentRequestListSerializer(qs, many=True)
        return Response({'count': qs.count(), 'results': serializer.data})

    @action(detail=False, methods=['get'], url_path='critical')
    def critical(self, request):
        """GET /api/urgent-requests/critical/ — critical urgency requests."""
        qs = self.get_queryset().filter(status='open', urgency='critical').order_by('deadline')
        serializer = UrgentRequestListSerializer(qs, many=True)
        return Response({'count': qs.count(), 'results': serializer.data})

    @action(detail=False, methods=['get'], url_path='by-blood-group')
    def by_blood_group(self, request):
        """GET /api/urgent-requests/by-blood-group/ — open request count per blood group."""
        stats = (
            UrgentRequest.objects.filter(status='open')
            .values('blood_group')
            .annotate(count=Count('id'))
            .order_by('-count')
        )
        return Response(list(stats))

    @action(detail=False, methods=['get'], url_path='statistics')
    def statistics(self, request):
        """GET /api/urgent-requests/statistics/ — overall request statistics."""
        total = UrgentRequest.objects.count()
        open_count = UrgentRequest.objects.filter(status='open').count()
        fulfilled = UrgentRequest.objects.filter(status='fulfilled').count()
        critical = UrgentRequest.objects.filter(status='open', urgency='critical').count()
        by_group = list(
            UrgentRequest.objects.filter(status='open')
            .values('blood_group')
            .annotate(count=Count('id'))
            .order_by('-count')
        )
        return Response({
            'total_requests': total,
            'open_requests': open_count,
            'fulfilled_requests': fulfilled,
            'critical_requests': critical,
            'by_blood_group': by_group,
        })

    @action(detail=True, methods=['get'], url_path='responses')
    def responses(self, request, pk=None):
        """GET /api/urgent-requests/{id}/responses/ — all donor responses for this request."""
        urgent_request = self.get_object()
        responses = RequestResponse.objects.filter(
            urgent_request=urgent_request
        ).select_related('donor__user')
        serializer = RequestResponseSerializer(responses, many=True)
        return Response({'count': responses.count(), 'results': serializer.data})


class DonationViewSet(viewsets.ReadOnlyModelViewSet):
    """
    API endpoint for completed donations.

    list:   GET /api/donations/
    detail: GET /api/donations/{id}/

    Filters: is_verified, hospital__city, donor__blood_group
    Search:  donor__user__username, hospital__name
    Order:   donation_date, created_at
    """
    queryset = Donation.objects.select_related(
        'donor__user', 'hospital'
    ).order_by('-donation_date')
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['is_verified', 'hospital__city', 'donor__blood_group']
    search_fields = ['donor__user__username', 'donor__user__last_name', 'hospital__name']
    ordering_fields = ['donation_date', 'created_at']
    serializer_class = DonationSerializer

    @action(detail=False, methods=['get'], url_path='statistics')
    def statistics(self, request):
        """GET /api/donations/statistics/ — donation statistics."""
        total = Donation.objects.count()
        verified = Donation.objects.filter(is_verified=True).count()
        by_group = list(
            Donation.objects.values('donor__blood_group')
            .annotate(count=Count('id'))
            .order_by('-count')
        )
        return Response({
            'total_donations': total,
            'verified_donations': verified,
            'pending_verification': total - verified,
            'by_blood_group': by_group,
        })

    @action(detail=False, methods=['get'], url_path='recent')
    def recent(self, request):
        """GET /api/donations/recent/ — last 20 donations."""
        qs = self.get_queryset()[:20]
        serializer = DonationSerializer(qs, many=True)
        return Response({'count': len(serializer.data), 'results': serializer.data})


class RequestResponseViewSet(viewsets.ReadOnlyModelViewSet):
    """
    API endpoint for donor responses to urgent requests.

    list:   GET /api/request-responses/
    detail: GET /api/request-responses/{id}/

    Filters: status, donor__blood_group
    Search:  donor__user__username, urgent_request__hospital__name
    Order:   responded_at, status
    """
    queryset = RequestResponse.objects.select_related(
        'donor__user', 'urgent_request__hospital'
    ).order_by('-responded_at')
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['status', 'donor__blood_group']
    search_fields = ['donor__user__username', 'urgent_request__hospital__name']
    ordering_fields = ['responded_at', 'status']
    serializer_class = RequestResponseSerializer

    @action(detail=False, methods=['get'], url_path='confirmed')
    def confirmed(self, request):
        """GET /api/request-responses/confirmed/ — confirmed responses only."""
        qs = self.get_queryset().filter(status='confirmed')
        serializer = RequestResponseSerializer(qs, many=True)
        return Response({'count': qs.count(), 'results': serializer.data})
