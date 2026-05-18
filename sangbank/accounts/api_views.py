"""
BloodConnect — Accounts API Views
REST endpoints for Donors and Hospitals.
"""
from rest_framework import viewsets, filters
from rest_framework.decorators import action
from rest_framework.response import Response
from django_filters.rest_framework import DjangoFilterBackend
from django.db.models import Count

from .models import Donor, Hospital, BLOOD_GROUP_CHOICES, COMPATIBILITY
from .serializers import (
    DonorListSerializer, DonorDetailSerializer,
    HospitalListSerializer, HospitalDetailSerializer,
)


class DonorViewSet(viewsets.ReadOnlyModelViewSet):
    """
    API endpoint for blood donors.

    list:   GET /api/donors/
    detail: GET /api/donors/{id}/

    Filters: blood_group, city, availability, sex
    Search:  username, first_name, last_name, city
    Order:   total_donations, created_at, blood_group
    """
    queryset = Donor.objects.select_related('user').order_by('-created_at')
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['blood_group', 'city', 'availability', 'sex']
    search_fields = ['user__username', 'user__first_name', 'user__last_name', 'city']
    ordering_fields = ['total_donations', 'created_at', 'blood_group', 'city']

    def get_serializer_class(self):
        if self.action == 'retrieve':
            return DonorDetailSerializer
        return DonorListSerializer

    @action(detail=False, methods=['get'], url_path='eligible')
    def eligible(self, request):
        """GET /api/donors/eligible/ — donors who can donate right now."""
        from datetime import date, timedelta
        donors = []
        for donor in self.get_queryset():
            if donor.is_eligible and donor.availability == 'available':
                donors.append(donor)
        serializer = DonorListSerializer(donors, many=True)
        return Response({
            'count': len(donors),
            'results': serializer.data,
        })

    @action(detail=False, methods=['get'], url_path='by-blood-group')
    def by_blood_group(self, request):
        """GET /api/donors/by-blood-group/ — donor count per blood group."""
        stats = (
            Donor.objects.values('blood_group')
            .annotate(count=Count('id'))
            .order_by('blood_group')
        )
        return Response(list(stats))

    @action(detail=False, methods=['get'], url_path='statistics')
    def statistics(self, request):
        """GET /api/donors/statistics/ — overall donor statistics."""
        total = Donor.objects.count()
        available = Donor.objects.filter(availability='available').count()
        by_group = list(
            Donor.objects.values('blood_group')
            .annotate(count=Count('id'))
            .order_by('blood_group')
        )
        return Response({
            'total_donors': total,
            'available_donors': available,
            'unavailable_donors': total - available,
            'by_blood_group': by_group,
        })

    @action(detail=True, methods=['get'], url_path='compatible-requests')
    def compatible_requests(self, request, pk=None):
        """GET /api/donors/{id}/compatible-requests/ — open requests compatible with this donor."""
        from donations.models import UrgentRequest
        from donations.serializers import UrgentRequestListSerializer
        donor = self.get_object()
        compatible_groups = COMPATIBILITY.get(donor.blood_group, [])
        requests = UrgentRequest.objects.filter(
            status='open', blood_group__in=compatible_groups
        ).select_related('hospital')
        serializer = UrgentRequestListSerializer(requests, many=True)
        return Response({'count': requests.count(), 'results': serializer.data})


class HospitalViewSet(viewsets.ReadOnlyModelViewSet):
    """
    API endpoint for hospitals.

    list:   GET /api/hospitals/
    detail: GET /api/hospitals/{id}/

    Filters: city, is_validated, stock_status
    Search:  name, city, approval_number
    Order:   name, city, created_at
    """
    queryset = Hospital.objects.select_related('user').order_by('-created_at')
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['city', 'is_validated', 'stock_status']
    search_fields = ['name', 'city', 'approval_number']
    ordering_fields = ['name', 'city', 'created_at']

    def get_serializer_class(self):
        if self.action == 'retrieve':
            return HospitalDetailSerializer
        return HospitalListSerializer

    @action(detail=False, methods=['get'], url_path='validated')
    def validated(self, request):
        """GET /api/hospitals/validated/ — only validated hospitals."""
        hospitals = self.get_queryset().filter(is_validated=True)
        serializer = HospitalListSerializer(hospitals, many=True)
        return Response({'count': hospitals.count(), 'results': serializer.data})

    @action(detail=False, methods=['get'], url_path='pending-validation')
    def pending_validation(self, request):
        """GET /api/hospitals/pending-validation/ — hospitals awaiting admin approval."""
        hospitals = self.get_queryset().filter(is_validated=False)
        serializer = HospitalListSerializer(hospitals, many=True)
        return Response({'count': hospitals.count(), 'results': serializer.data})

    @action(detail=True, methods=['get'], url_path='urgent-requests')
    def urgent_requests(self, request, pk=None):
        """GET /api/hospitals/{id}/urgent-requests/ — open requests for this hospital."""
        from donations.models import UrgentRequest
        from donations.serializers import UrgentRequestListSerializer
        hospital = self.get_object()
        requests = UrgentRequest.objects.filter(
            hospital=hospital, status='open'
        ).order_by('-created_at')
        serializer = UrgentRequestListSerializer(requests, many=True)
        return Response({'count': requests.count(), 'results': serializer.data})
