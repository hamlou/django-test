"""
BloodConnect — Campaigns Serializers
Converts Campaign, TimeSlot, and Registration to/from JSON.
"""
from rest_framework import serializers
from .models import Campaign, TimeSlot, Registration


class TimeSlotSerializer(serializers.ModelSerializer):
    available_spots = serializers.IntegerField(read_only=True)
    is_full = serializers.BooleanField(read_only=True)
    registrations_count = serializers.SerializerMethodField()

    class Meta:
        model = TimeSlot
        fields = [
            'id', 'start_time', 'end_time', 'capacity',
            'available_spots', 'is_full', 'registrations_count',
        ]

    def get_registrations_count(self, obj):
        return obj.registrations.exclude(status='cancelled').count()


class CampaignListSerializer(serializers.ModelSerializer):
    hospital_name = serializers.CharField(source='hospital.name', read_only=True)
    hospital_city = serializers.CharField(source='hospital.city', read_only=True)
    slots_count = serializers.SerializerMethodField()
    total_capacity = serializers.SerializerMethodField()

    class Meta:
        model = Campaign
        fields = [
            'id', 'name', 'hospital_name', 'hospital_city',
            'date', 'location', 'city', 'target_blood_groups',
            'is_active', 'slots_count', 'total_capacity', 'created_at',
        ]

    def get_slots_count(self, obj):
        return obj.slots.count()

    def get_total_capacity(self, obj):
        return sum(s.capacity for s in obj.slots.all())


class CampaignDetailSerializer(serializers.ModelSerializer):
    from accounts.serializers import HospitalListSerializer
    hospital = HospitalListSerializer(read_only=True)
    slots = TimeSlotSerializer(many=True, read_only=True)
    total_registrations = serializers.SerializerMethodField()
    total_capacity = serializers.SerializerMethodField()

    class Meta:
        model = Campaign
        fields = [
            'id', 'hospital', 'name', 'description', 'date',
            'location', 'city', 'target_blood_groups', 'is_active',
            'slots', 'total_registrations', 'total_capacity', 'created_at',
        ]

    def get_total_registrations(self, obj):
        return Registration.objects.filter(
            slot__campaign=obj
        ).exclude(status='cancelled').count()

    def get_total_capacity(self, obj):
        return sum(s.capacity for s in obj.slots.all())


class RegistrationSerializer(serializers.ModelSerializer):
    donor_name = serializers.SerializerMethodField()
    donor_blood_group = serializers.CharField(source='donor.blood_group', read_only=True)
    campaign_name = serializers.CharField(source='slot.campaign.name', read_only=True)
    hospital_name = serializers.CharField(source='slot.campaign.hospital.name', read_only=True)
    slot_time = serializers.SerializerMethodField()
    status_label = serializers.CharField(read_only=True)

    class Meta:
        model = Registration
        fields = [
            'id', 'donor_name', 'donor_blood_group', 'campaign_name',
            'hospital_name', 'slot_time', 'status', 'status_label',
            'attended', 'registered_at',
        ]

    def get_donor_name(self, obj):
        return obj.donor.user.get_full_name() or obj.donor.user.username

    def get_slot_time(self, obj):
        return f"{obj.slot.start_time.strftime('%H:%M')} - {obj.slot.end_time.strftime('%H:%M')}"
