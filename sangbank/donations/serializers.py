"""
BloodConnect — Donations Serializers
Converts UrgentRequest, Donation, and RequestResponse to/from JSON.
"""
from rest_framework import serializers
from .models import UrgentRequest, Donation, RequestResponse


class UrgentRequestListSerializer(serializers.ModelSerializer):
    hospital_name = serializers.CharField(source='hospital.name', read_only=True)
    hospital_city = serializers.CharField(source='hospital.city', read_only=True)
    fulfillment_percentage = serializers.IntegerField(read_only=True)
    hours_remaining = serializers.IntegerField(read_only=True)
    urgency_label = serializers.CharField(read_only=True)
    responses_count = serializers.SerializerMethodField()

    class Meta:
        model = UrgentRequest
        fields = [
            'id', 'hospital_name', 'hospital_city', 'blood_group',
            'urgency', 'urgency_label', 'quantity_needed', 'quantity_fulfilled',
            'fulfillment_percentage', 'status', 'deadline', 'hours_remaining',
            'responses_count', 'created_at',
        ]

    def get_responses_count(self, obj):
        return obj.responses.count()


class UrgentRequestDetailSerializer(serializers.ModelSerializer):
    from accounts.serializers import HospitalListSerializer
    hospital = HospitalListSerializer(read_only=True)
    fulfillment_percentage = serializers.IntegerField(read_only=True)
    hours_remaining = serializers.IntegerField(read_only=True)
    urgency_label = serializers.CharField(read_only=True)
    is_critical = serializers.BooleanField(read_only=True)
    responses_count = serializers.SerializerMethodField()

    class Meta:
        model = UrgentRequest
        fields = [
            'id', 'hospital', 'blood_group', 'urgency', 'urgency_label',
            'is_critical', 'quantity_needed', 'quantity_fulfilled',
            'fulfillment_percentage', 'description', 'status',
            'deadline', 'hours_remaining', 'responses_count', 'created_at',
        ]

    def get_responses_count(self, obj):
        return obj.responses.count()


class DonationSerializer(serializers.ModelSerializer):
    donor_name = serializers.SerializerMethodField()
    donor_blood_group = serializers.CharField(source='donor.blood_group', read_only=True)
    hospital_name = serializers.CharField(source='hospital.name', read_only=True)
    hospital_city = serializers.CharField(source='hospital.city', read_only=True)

    class Meta:
        model = Donation
        fields = [
            'id', 'donor_name', 'donor_blood_group', 'hospital_name',
            'hospital_city', 'donation_date', 'is_verified', 'notes',
            'created_at',
        ]

    def get_donor_name(self, obj):
        return obj.donor.user.get_full_name() or obj.donor.user.username


class RequestResponseSerializer(serializers.ModelSerializer):
    donor_name = serializers.SerializerMethodField()
    donor_blood_group = serializers.CharField(source='donor.blood_group', read_only=True)
    donor_city = serializers.CharField(source='donor.city', read_only=True)
    request_blood_group = serializers.CharField(source='urgent_request.blood_group', read_only=True)
    hospital_name = serializers.CharField(source='urgent_request.hospital.name', read_only=True)

    class Meta:
        model = RequestResponse
        fields = [
            'id', 'donor_name', 'donor_blood_group', 'donor_city',
            'hospital_name', 'request_blood_group', 'status',
            'notes', 'responded_at',
        ]

    def get_donor_name(self, obj):
        return obj.donor.user.get_full_name() or obj.donor.user.username
