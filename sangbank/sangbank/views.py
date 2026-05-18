from django.shortcuts import render
from accounts.models import Donor, Hospital
from donations.models import UrgentRequest, Donation

def landing(request):
    total_donors = Donor.objects.count()
    total_hospitals = Hospital.objects.filter(is_validated=True).count()
    total_donations = Donation.objects.filter(is_verified=True).count()
    active_requests = UrgentRequest.objects.filter(status='open').count()
    lives_saved = total_donations * 3

    urgent_feed = UrgentRequest.objects.filter(status='open').order_by('-urgency', 'deadline')[:5]

    return render(request, 'landing.html', {
        'total_donors': total_donors,
        'total_hospitals': total_hospitals,
        'total_donations': total_donations,
        'lives_saved': lives_saved,
        'active_requests': active_requests,
        'urgent_feed': urgent_feed
    })
