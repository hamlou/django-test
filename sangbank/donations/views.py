"""
BloodConnect -- Donation Views
Public-facing views for urgent requests, donation history, compatibility table,
and printable donation certificate.
"""
import csv
from datetime import date
from django.shortcuts import render, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.http import HttpResponse

from .models import UrgentRequest, Donation
from accounts.models import BLOOD_GROUP_CHOICES, COMPATIBILITY, CAN_RECEIVE_FROM, Donor


def urgent_requests_list(request):
    """Public view of all open urgent requests with blood group + city filters."""
    blood_filter = request.GET.get('blood_group', '')
    city_filter = request.GET.get('city', '')
    requests_qs = UrgentRequest.objects.filter(status='open').select_related('hospital')

    if blood_filter:
        requests_qs = requests_qs.filter(blood_group=blood_filter)
    if city_filter:
        requests_qs = requests_qs.filter(hospital__city__iexact=city_filter)

    # Urgency ordering: critical first, then urgent, then normal; then by deadline
    urgency_order = {'critical': 0, 'urgent': 1, 'normal': 2}
    requests_list = sorted(
        requests_qs,
        key=lambda r: (urgency_order.get(r.urgency, 9), r.deadline)
    )

    # Get distinct cities for filter dropdown
    cities = (
        UrgentRequest.objects.filter(status='open')
        .select_related('hospital')
        .values_list('hospital__city', flat=True)
        .distinct()
    )

    return render(request, 'donations/urgent_list.html', {
        'urgent_requests': requests_list,
        'blood_groups': BLOOD_GROUP_CHOICES,
        'selected_group': blood_filter,
        'selected_city': city_filter,
        'cities': sorted(set(cities)),
    })


@login_required
def donation_history(request):
    """View donation history for the logged-in donor."""
    try:
        donor = request.user.donor
        donations = Donation.objects.filter(donor=donor).select_related('hospital').order_by('-donation_date')
    except Exception:
        donations = []
        donor = None

    return render(request, 'donations/history.html', {
        'donations': donations,
        'donor': donor,
    })


def compatibility_table(request):
    """Display the blood group compatibility matrix."""
    groups = [bg[0] for bg in BLOOD_GROUP_CHOICES]
    matrix = []
    for donor_bg in groups:
        row = {
            'blood_group': donor_bg,
            'can_donate_to': COMPATIBILITY.get(donor_bg, []),
            'can_receive_from': CAN_RECEIVE_FROM.get(donor_bg, []),
        }
        matrix.append(row)

    return render(request, 'donations/compatibility.html', {
        'matrix': matrix,
        'groups': groups,
        'compatibility': COMPATIBILITY,
    })


@login_required
def donation_certificate(request, donation_id):
    """Printable donation certificate."""
    try:
        donor = request.user.donor
    except Donor.DoesNotExist:
        from django.shortcuts import redirect
        return redirect('landing')

    donation = get_object_or_404(Donation, pk=donation_id, donor=donor, is_verified=True)

    return render(request, 'donations/certificate.html', {
        'donation': donation,
        'donor': donor,
        'hospital': donation.hospital,
    })
