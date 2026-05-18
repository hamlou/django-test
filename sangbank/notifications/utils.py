"""
BloodConnect -- Notification Utilities
Helper functions that create Notification objects for specific blood-bank events.
"""
from datetime import date, timedelta
from django.urls import reverse

from .models import Notification
from accounts.models import Donor, COMPATIBILITY


def notify_compatible_request(urgent_request):
    """
    When a new urgent request is created, notify all eligible + available
    donors whose blood group is compatible.
    """
    from donations.models import UrgentRequest
    compatible_donor_groups = []
    for donor_bg, recipients in COMPATIBILITY.items():
        if urgent_request.blood_group in recipients:
            compatible_donor_groups.append(donor_bg)

    donors = Donor.objects.filter(
        blood_group__in=compatible_donor_groups,
        availability='available',
    ).select_related('user')

    urgency_label = urgent_request.urgency_label
    for donor in donors:
        if not donor.is_eligible:
            continue
        Notification.objects.create(
            user=donor.user,
            type='urgent',
            title=f'Urgence {urgency_label} : {urgent_request.blood_group} recherche',
            message=(
                f"L'hopital {urgent_request.hospital.name} ({urgent_request.hospital.city}) "
                f"a besoin de {urgent_request.quantity_needed} poches de {urgent_request.blood_group}. "
                f"Votre groupe {donor.blood_group} est compatible !"
            ),
            action_url=reverse('respond_to_request', args=[urgent_request.id]),
        )


def notify_eligibility_soon(donor):
    """
    Notify a donor when they are within 7 days of becoming eligible again.
    """
    if donor.is_eligible:
        return
    days = donor.days_until_eligible
    if 0 < days <= 7:
        existing = Notification.objects.filter(
            user=donor.user, type='eligibility',
        ).order_by('-created_at').first()
        if existing and (date.today() - existing.created_at.date()).days < 7:
            return  # Already notified recently
        Notification.objects.create(
            user=donor.user,
            type='eligibility',
            title='Bientot eligible !',
            message=(
                f"Vous serez de nouveau eligible pour donner votre sang dans {days} jour(s), "
                f"le {donor.next_eligible_date.strftime('%d/%m/%Y')}."
            ),
            action_url=reverse('donor_dashboard'),
        )


def notify_campaign_reminder(campaign):
    """
    Notify donors in the same city that a campaign is approaching (within 3 days).
    """
    from campaigns.models import Campaign
    days_until = (campaign.date - date.today()).days
    if days_until < 0 or days_until > 3:
        return

    donors = Donor.objects.filter(
        city__iexact=campaign.city,
        availability='available',
    ).select_related('user')

    for donor in donors:
        already = Notification.objects.filter(
            user=donor.user, type='campaign',
            action_url=reverse('campaign_detail', args=[campaign.id]),
        ).exists()
        if already:
            continue
        Notification.objects.create(
            user=donor.user,
            type='campaign',
            title=f'Campagne a venir : {campaign.name}',
            message=(
                f"La campagne \"{campaign.name}\" aura lieu le {campaign.date.strftime('%d/%m/%Y')} "
                f"a {campaign.location}, {campaign.city}. Inscrivez-vous !"
            ),
            action_url=reverse('campaign_detail', args=[campaign.id]),
        )


def notify_registration_status(registration, new_status):
    """
    Notify a donor when their campaign registration status changes.
    """
    labels = {'confirmed': 'confirmee', 'cancelled': 'annulee'}
    label = labels.get(new_status, new_status)
    campaign = registration.slot.campaign
    Notification.objects.create(
        user=registration.donor.user,
        type='campaign',
        title=f'Inscription {label}',
        message=(
            f"Votre inscription a la campagne \"{campaign.name}\" a ete {label} "
            f"par {campaign.hospital.name}."
        ),
        action_url=reverse('campaign_detail', args=[campaign.id]),
    )


def create_login_notifications(user):
    """
    Generate contextual notifications after login.
    Called from the login view to create fresh alerts.
    """
    if not hasattr(user, 'donor'):
        return

    donor = user.donor
    # Eligibility reminder
    notify_eligibility_soon(donor)

    # Check for compatible open urgent requests
    from donations.models import UrgentRequest
    compatible_groups = COMPATIBILITY.get(donor.blood_group, [])
    open_count = UrgentRequest.objects.filter(
        status='open',
        blood_group__in=compatible_groups,
    ).count()
    if open_count > 0 and donor.is_eligible and donor.is_active_donor:
        existing = Notification.objects.filter(
            user=user, type='urgent', is_read=False,
        ).count()
        if existing == 0:
            Notification.objects.create(
                user=user,
                type='urgent',
                title=f'{open_count} urgence(s) compatible(s)',
                message=(
                    f"Il y a actuellement {open_count} demande(s) urgente(s) "
                    f"compatibles avec votre groupe {donor.blood_group}."
                ),
                action_url=reverse('donor_dashboard'),
            )
