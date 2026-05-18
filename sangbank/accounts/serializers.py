"""
BloodConnect — Accounts Serializers
Converts Donor and Hospital model instances to/from JSON for the REST API.
"""
from rest_framework import serializers
from django.contrib.auth.models import User
from .models import Donor, Hospital


class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ['id', 'username', 'first_name', 'last_name', 'email']


class DonorListSerializer(serializers.ModelSerializer):
    """Lightweight serializer for list views."""
    full_name = serializers.SerializerMethodField()
    is_eligible = serializers.BooleanField(read_only=True)
    availability_display = serializers.CharField(read_only=True)
    badge_tier = serializers.CharField(read_only=True)

    class Meta:
        model = Donor
        fields = [
            'id', 'full_name', 'blood_group', 'sex', 'city', 'phone',
            'availability', 'availability_display', 'total_donations',
            'is_eligible', 'badge_tier', 'created_at',
        ]

    def get_full_name(self, obj):
        return obj.user.get_full_name() or obj.user.username


class DonorDetailSerializer(serializers.ModelSerializer):
    """Full serializer for detail views."""
    user = UserSerializer(read_only=True)
    is_eligible = serializers.BooleanField(read_only=True)
    days_until_eligible = serializers.IntegerField(read_only=True)
    next_eligible_date = serializers.DateField(read_only=True)
    age = serializers.IntegerField(read_only=True)
    badge_tier = serializers.CharField(read_only=True)
    availability_display = serializers.CharField(read_only=True)

    class Meta:
        model = Donor
        fields = [
            'id', 'user', 'blood_group', 'sex', 'date_of_birth', 'age',
            'city', 'phone', 'availability', 'availability_display',
            'last_donation_date', 'total_donations', 'is_eligible',
            'days_until_eligible', 'next_eligible_date', 'badge_tier',
            'created_at',
        ]


class HospitalListSerializer(serializers.ModelSerializer):
    class Meta:
        model = Hospital
        fields = [
            'id', 'name', 'city', 'phone', 'is_validated',
            'stock_status', 'stock_display', 'created_at',
        ]

    stock_display = serializers.CharField(read_only=True)


class HospitalDetailSerializer(serializers.ModelSerializer):
    user = UserSerializer(read_only=True)
    stock_display = serializers.CharField(read_only=True)
    active_requests_count = serializers.SerializerMethodField()

    class Meta:
        model = Hospital
        fields = [
            'id', 'user', 'name', 'address', 'city', 'phone',
            'approval_number', 'is_validated', 'stock_status', 'stock_display',
            'active_requests_count', 'created_at',
        ]

    def get_active_requests_count(self, obj):
        return obj.urgent_requests.filter(status='open').count()
