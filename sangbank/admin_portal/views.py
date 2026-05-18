"""
BloodConnect -- Admin Portal Views
Dashboard with statistics, hospital validation, CSV exports for donors/requests/campaigns.
"""
import csv
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib import messages
from django.http import HttpResponse
from django.db.models import Count, Q
from datetime import date

from accounts.models import Donor, Hospital, BLOOD_GROUP_CHOICES
from donations.models import UrgentRequest, Donation, RequestResponse
from campaigns.models import Campaign, Registration


def is_admin(user):
    return user.is_superuser or user.is_staff


@login_required
@user_passes_test(is_admin)
def admin_dashboard(request):
    """Main admin dashboard with all system statistics."""
    total_donors = Donor.objects.count()
    active_donors = Donor.objects.filter(availability='available').count()
    total_hospitals = Hospital.objects.count()
    validated_hospitals = Hospital.objects.filter(is_validated=True).count()
    pending_hospitals = Hospital.objects.filter(is_validated=False).count()

    total_donations = Donation.objects.count()
    verified_donations = Donation.objects.filter(is_verified=True).count()

    total_requests = UrgentRequest.objects.count()
    open_requests = UrgentRequest.objects.filter(status='open').count()
    fulfilled_requests = UrgentRequest.objects.filter(status='fulfilled').count()

    total_campaigns = Campaign.objects.count()
    active_campaigns = Campaign.objects.filter(is_active=True, date__gte=date.today()).count()

    total_responses = RequestResponse.objects.count()

    requests_by_group = (
        UrgentRequest.objects.filter(status='open')
        .values('blood_group')
        .annotate(count=Count('id'))
        .order_by('-count')
    )

    donors_by_group = (
        Donor.objects.values('blood_group')
        .annotate(count=Count('id'))
        .order_by('blood_group')
    )

    pending_hospital_list = Hospital.objects.filter(is_validated=False).select_related('user')
    recent_donations = Donation.objects.select_related('donor__user', 'hospital').order_by('-created_at')[:10]
    recent_requests = UrgentRequest.objects.select_related('hospital').order_by('-created_at')[:10]

    return render(request, 'admin_portal/dashboard.html', {
        'total_donors': total_donors,
        'active_donors': active_donors,
        'total_hospitals': total_hospitals,
        'validated_hospitals': validated_hospitals,
        'pending_hospitals': pending_hospitals,
        'total_donations': total_donations,
        'verified_donations': verified_donations,
        'total_requests': total_requests,
        'open_requests': open_requests,
        'fulfilled_requests': fulfilled_requests,
        'total_campaigns': total_campaigns,
        'active_campaigns': active_campaigns,
        'total_responses': total_responses,
        'requests_by_group': requests_by_group,
        'donors_by_group': donors_by_group,
        'pending_hospital_list': pending_hospital_list,
        'recent_donations': recent_donations,
        'recent_requests': recent_requests,
    })


@login_required
@user_passes_test(is_admin)
def validate_hospital(request, hospital_id):
    """Admin validates a hospital account."""
    hospital = get_object_or_404(Hospital, pk=hospital_id)

    if request.method == 'POST':
        action = request.POST.get('action')
        if action == 'validate':
            hospital.is_validated = True
            hospital.save()
            messages.success(request, f"L'hopital {hospital.name} a ete valide avec succes.")
        elif action == 'reject':
            hospital_name = hospital.name
            hospital.user.delete()
            messages.info(request, f"L'hopital {hospital_name} a ete rejete et supprime.")

    return redirect('admin_dashboard')


# -----------------------------------------------
#  CSV EXPORTS
# -----------------------------------------------

@login_required
@user_passes_test(is_admin)
def export_donors_csv(request):
    """Export all donors as CSV."""
    response = HttpResponse(content_type='text/csv; charset=utf-8')
    response['Content-Disposition'] = f'attachment; filename="bloodconnect_donors_{date.today()}.csv"'
    response.write('\ufeff')

    writer = csv.writer(response, delimiter=';')
    writer.writerow([
        'ID', 'Nom', 'Prenom', 'Email', "Nom d'utilisateur",
        'Groupe Sanguin', 'Sexe', 'Date de Naissance', 'Age',
        'Ville', 'Telephone', 'Disponibilite', 'Total Dons',
        'Dernier Don', 'Eligible', 'Badge', 'Date Inscription'
    ])

    for donor in Donor.objects.select_related('user').order_by('user__last_name'):
        writer.writerow([
            donor.id,
            donor.user.last_name,
            donor.user.first_name,
            donor.user.email,
            donor.user.username,
            donor.blood_group,
            donor.get_sex_display(),
            donor.date_of_birth,
            donor.age,
            donor.city,
            donor.phone,
            donor.availability_display,
            donor.total_donations,
            donor.last_donation_date or 'Jamais',
            'Oui' if donor.is_eligible else 'Non',
            donor.badge_tier,
            donor.created_at.strftime('%Y-%m-%d %H:%M'),
        ])

    return response


@login_required
@user_passes_test(is_admin)
def export_requests_csv(request):
    """Export all urgent requests as CSV."""
    response = HttpResponse(content_type='text/csv; charset=utf-8')
    response['Content-Disposition'] = f'attachment; filename="bloodconnect_requests_{date.today()}.csv"'
    response.write('\ufeff')

    writer = csv.writer(response, delimiter=';')
    writer.writerow([
        'ID', 'Hopital', 'Ville', 'Groupe Sanguin', 'Urgence',
        'Quantite Requise', 'Quantite Satisfaite', '% Remplissage',
        'Statut', 'Date Limite', 'Nb Reponses', 'Date Creation'
    ])

    for req in UrgentRequest.objects.select_related('hospital').order_by('-created_at'):
        writer.writerow([
            req.id,
            req.hospital.name,
            req.hospital.city,
            req.blood_group,
            req.urgency_label,
            req.quantity_needed,
            req.quantity_fulfilled,
            f"{req.fulfillment_percentage}%",
            req.get_status_display(),
            req.deadline.strftime('%Y-%m-%d %H:%M'),
            req.responses.count(),
            req.created_at.strftime('%Y-%m-%d %H:%M'),
        ])

    return response


@login_required
@user_passes_test(is_admin)
def export_campaign_participants_csv(request):
    """Export all campaign registrations as CSV."""
    response = HttpResponse(content_type='text/csv; charset=utf-8')
    response['Content-Disposition'] = f'attachment; filename="bloodconnect_campaign_participants_{date.today()}.csv"'
    response.write('\ufeff')

    writer = csv.writer(response, delimiter=';')
    writer.writerow([
        'Campagne', 'Hopital', 'Date', 'Creneau', 'Donneur',
        'Groupe Sanguin', 'Ville', 'Telephone', 'Statut Inscription',
        'Present', 'Date Inscription'
    ])

    regs = Registration.objects.select_related(
        'donor__user', 'slot__campaign__hospital'
    ).order_by('slot__campaign__date', 'slot__start_time')

    for reg in regs:
        writer.writerow([
            reg.slot.campaign.name,
            reg.slot.campaign.hospital.name,
            reg.slot.campaign.date,
            f"{reg.slot.start_time}-{reg.slot.end_time}",
            reg.donor.user.get_full_name() or reg.donor.user.username,
            reg.donor.blood_group,
            reg.donor.city,
            reg.donor.phone,
            reg.status_label,
            'Oui' if reg.attended else ('Non' if reg.attended is False else '-'),
            reg.registered_at.strftime('%Y-%m-%d %H:%M'),
        ])

    return response


# -----------------------------------------------
#  LISTINGS
# -----------------------------------------------

@login_required
@user_passes_test(is_admin)
def admin_donors_list(request):
    """Admin view of all donors with search and filter."""
    query = request.GET.get('q', '')
    blood_filter = request.GET.get('blood_group', '')
    availability_filter = request.GET.get('availability', '')

    donors = Donor.objects.select_related('user').order_by('-created_at')

    if query:
        donors = donors.filter(
            Q(user__username__icontains=query) |
            Q(user__first_name__icontains=query) |
            Q(user__last_name__icontains=query) |
            Q(city__icontains=query)
        )
    if blood_filter:
        donors = donors.filter(blood_group=blood_filter)
    if availability_filter:
        donors = donors.filter(availability=availability_filter)

    return render(request, 'admin_portal/donors_list.html', {
        'donors': donors,
        'query': query,
        'blood_filter': blood_filter,
        'availability_filter': availability_filter,
        'blood_groups': BLOOD_GROUP_CHOICES,
    })


@login_required
@user_passes_test(is_admin)
def admin_hospitals_list(request):
    """Admin view of all hospitals."""
    hospitals = Hospital.objects.select_related('user').order_by('-created_at')
    return render(request, 'admin_portal/hospitals_list.html', {
        'hospitals': hospitals,
    })
