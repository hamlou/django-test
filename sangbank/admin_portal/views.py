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


@login_required
@user_passes_test(is_admin)
def export_pdf_report(request):
    """Export a PDF report with recent donations and validated hospitals."""
    from django.utils import timezone

    recent_donations = Donation.objects.select_related(
        'donor__user', 'hospital'
    ).order_by('-donation_date')[:50]

    validated_hospitals = Hospital.objects.filter(
        is_validated=True
    ).order_by('city', 'name')

    today = date.today()

    # Build HTML for the PDF
    html = f"""<!DOCTYPE html>
<html lang="fr">
<head>
<meta charset="UTF-8">
<title>Rapport BloodConnect — {today}</title>
<style>
  * {{ margin: 0; padding: 0; box-sizing: border-box; }}
  body {{ font-family: Arial, sans-serif; font-size: 12px; color: #1a0a0a; background: white; padding: 30px; }}
  .header {{ text-align: center; border-bottom: 3px solid #C0152A; padding-bottom: 16px; margin-bottom: 24px; }}
  .header h1 {{ font-size: 24px; color: #C0152A; margin-bottom: 4px; }}
  .header p {{ color: #666; font-size: 11px; }}
  .stats-row {{ display: flex; gap: 16px; margin-bottom: 24px; }}
  .stat-box {{ flex: 1; border: 1px solid #ddd; border-radius: 6px; padding: 12px; text-align: center; }}
  .stat-box .val {{ font-size: 28px; font-weight: bold; color: #C0152A; }}
  .stat-box .lbl {{ font-size: 10px; color: #666; text-transform: uppercase; margin-top: 4px; }}
  h2 {{ font-size: 15px; color: #C0152A; border-left: 4px solid #C0152A; padding-left: 10px; margin-bottom: 12px; margin-top: 24px; }}
  table {{ width: 100%; border-collapse: collapse; margin-bottom: 8px; }}
  th {{ background: #C0152A; color: white; padding: 8px 10px; text-align: left; font-size: 11px; }}
  td {{ padding: 7px 10px; border-bottom: 1px solid #eee; font-size: 11px; }}
  tr:nth-child(even) td {{ background: #fdf5f5; }}
  .badge {{ display: inline-block; padding: 2px 8px; border-radius: 10px; font-size: 10px; font-weight: bold; }}
  .badge-verified {{ background: #d4edda; color: #155724; }}
  .badge-pending {{ background: #fff3cd; color: #856404; }}
  .badge-validated {{ background: #d4edda; color: #155724; }}
  .footer {{ margin-top: 32px; border-top: 1px solid #ddd; padding-top: 12px; text-align: center; color: #999; font-size: 10px; }}
</style>
</head>
<body>
<div class="header">
  <h1>BloodConnect — Rapport Administrateur</h1>
  <p>Généré le {today.strftime('%d %B %Y')} &nbsp;|&nbsp; Plateforme de don de sang — Tunisie</p>
</div>

<div class="stats-row">
  <div class="stat-box">
    <div class="val">{Donor.objects.count()}</div>
    <div class="lbl">Donneurs inscrits</div>
  </div>
  <div class="stat-box">
    <div class="val">{Donation.objects.count()}</div>
    <div class="lbl">Dons enregistrés</div>
  </div>
  <div class="stat-box">
    <div class="val">{Hospital.objects.filter(is_validated=True).count()}</div>
    <div class="lbl">Hôpitaux validés</div>
  </div>
  <div class="stat-box">
    <div class="val">{UrgentRequest.objects.filter(status='open').count()}</div>
    <div class="lbl">Urgences actives</div>
  </div>
</div>

<h2>Derniers dons enregistrés</h2>
<table>
  <thead>
    <tr>
      <th>#</th>
      <th>Donneur</th>
      <th>Groupe</th>
      <th>Hôpital</th>
      <th>Ville</th>
      <th>Date du don</th>
      <th>Statut</th>
    </tr>
  </thead>
  <tbody>"""

    for i, don in enumerate(recent_donations, 1):
        status_badge = (
            '<span class="badge badge-verified">Vérifié</span>'
            if don.is_verified else
            '<span class="badge badge-pending">En attente</span>'
        )
        html += f"""
    <tr>
      <td>{i}</td>
      <td>{don.donor.user.get_full_name() or don.donor.user.username}</td>
      <td><strong>{don.donor.blood_group}</strong></td>
      <td>{don.hospital.name}</td>
      <td>{don.hospital.city}</td>
      <td>{don.donation_date.strftime('%d/%m/%Y')}</td>
      <td>{status_badge}</td>
    </tr>"""

    if not recent_donations:
        html += '<tr><td colspan="7" style="text-align:center; color:#999;">Aucun don enregistré.</td></tr>'

    html += f"""
  </tbody>
</table>

<h2>Hôpitaux validés ({validated_hospitals.count()})</h2>
<table>
  <thead>
    <tr>
      <th>#</th>
      <th>Nom de l'hôpital</th>
      <th>Ville</th>
      <th>Téléphone</th>
      <th>N° Agrément</th>
      <th>Statut</th>
    </tr>
  </thead>
  <tbody>"""

    for i, h in enumerate(validated_hospitals, 1):
        html += f"""
    <tr>
      <td>{i}</td>
      <td><strong>{h.name}</strong></td>
      <td>{h.city}</td>
      <td>{h.phone}</td>
      <td>{h.approval_number}</td>
      <td><span class="badge badge-validated">Validé</span></td>
    </tr>"""

    if not validated_hospitals:
        html += '<tr><td colspan="6" style="text-align:center; color:#999;">Aucun hôpital validé.</td></tr>'

    html += f"""
  </tbody>
</table>

<div class="footer">
  BloodConnect — Rapport généré automatiquement le {today.strftime('%d/%m/%Y')} &nbsp;|&nbsp; Confidentiel
</div>
</body>
</html>"""

    response = HttpResponse(html, content_type='text/html; charset=utf-8')
    response['Content-Disposition'] = f'inline; filename="rapport_bloodconnect_{today}.html"'
    return response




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
