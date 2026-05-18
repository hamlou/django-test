"""
BloodConnect -- Campaign Views
"""
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from datetime import date

from .models import Campaign, TimeSlot, Registration
from .forms import CampaignForm, TimeSlotForm
from accounts.models import Donor, Hospital
from notifications.utils import notify_registration_status


def campaign_list(request):
    """Public list of upcoming campaigns."""
    campaigns = Campaign.objects.filter(
        is_active=True, date__gte=date.today()
    ).select_related('hospital').order_by('date')

    return render(request, 'campaigns/campaign_list.html', {
        'campaigns': campaigns,
    })


def campaign_detail(request, campaign_id):
    """Detail page for a campaign with time slots."""
    campaign = get_object_or_404(Campaign, pk=campaign_id)
    slots = campaign.slots.all().order_by('start_time')

    # Check if donor is registered
    donor_registrations = {}
    if request.user.is_authenticated and hasattr(request.user, 'donor'):
        donor = request.user.donor
        for slot in slots:
            reg = Registration.objects.filter(
                donor=donor, slot=slot
            ).exclude(status='cancelled').first()
            if reg:
                donor_registrations[slot.id] = reg

    return render(request, 'campaigns/campaign_detail.html', {
        'campaign': campaign,
        'slots': slots,
        'donor_registrations': donor_registrations,
    })


@login_required
def register_for_slot(request, slot_id):
    """Donor registers for a campaign time slot."""
    try:
        donor = request.user.donor
    except Donor.DoesNotExist:
        messages.error(request, "Seuls les donneurs peuvent s'inscrire.")
        return redirect('campaign_list')

    slot = get_object_or_404(TimeSlot, pk=slot_id)

    # Check slot availability
    if slot.is_full:
        messages.warning(request, "Ce creneau est complet.")
        return redirect('campaign_detail', campaign_id=slot.campaign.id)

    # Check duplicate
    if Registration.objects.filter(donor=donor, slot=slot).exclude(status='cancelled').exists():
        messages.info(request, "Vous etes deja inscrit a ce creneau.")
        return redirect('campaign_detail', campaign_id=slot.campaign.id)

    # Check if already registered for another slot in same campaign
    other_reg = Registration.objects.filter(
        donor=donor, slot__campaign=slot.campaign
    ).exclude(status='cancelled').first()
    if other_reg:
        messages.info(request, "Vous etes deja inscrit a un autre creneau de cette campagne.")
        return redirect('campaign_detail', campaign_id=slot.campaign.id)

    # Check if donor has already donated this month
    from donations.models import has_donated_this_month
    has_donated, existing_donation = has_donated_this_month(donor, check_date=slot.campaign.date)
    if has_donated:
        messages.warning(
            request,
            f"Vous avez deja fait un don ce mois-ci le {existing_donation.donation_date.strftime('%d/%m/%Y')} "
            f"a {existing_donation.hospital.name}. Un donneur ne peut donner qu'une fois par mois."
        )
        return redirect('campaign_detail', campaign_id=slot.campaign.id)

    if request.method == 'POST':
        Registration.objects.create(donor=donor, slot=slot, status='pending')
        messages.success(request, f"Inscription enregistree (en attente de confirmation).")
        return redirect('campaign_detail', campaign_id=slot.campaign.id)

    return render(request, 'campaigns/confirm_registration.html', {
        'slot': slot,
        'campaign': slot.campaign,
    })


@login_required
def cancel_registration(request, registration_id):
    """Donor cancels a campaign registration."""
    try:
        donor = request.user.donor
    except Donor.DoesNotExist:
        return redirect('landing')

    reg = get_object_or_404(Registration, pk=registration_id, donor=donor)

    if request.method == 'POST':
        reg.status = 'cancelled'
        reg.save(update_fields=['status'])
        messages.success(request, "Inscription annulee.")

    return redirect('campaign_detail', campaign_id=reg.slot.campaign.id)


@login_required
def create_campaign(request):
    """Hospital creates a new donation campaign."""
    try:
        hospital = request.user.hospital
    except Hospital.DoesNotExist:
        messages.error(request, "Acces reserve aux hopitaux.")
        return redirect('landing')

    if not hospital.is_validated:
        messages.warning(request, "Votre compte doit etre valide pour creer des campagnes.")
        return redirect('hospital_dashboard')

    form = CampaignForm(request.POST or None)
    slot_form = TimeSlotForm()

    if request.method == 'POST' and form.is_valid():
        campaign = form.save(commit=False)
        campaign.hospital = hospital
        campaign.save()

        # Process time slots from dynamic form
        slot_count = int(request.POST.get('slot_count', 0))
        for i in range(slot_count):
            start = request.POST.get(f'slot_start_{i}')
            end = request.POST.get(f'slot_end_{i}')
            cap = request.POST.get(f'slot_capacity_{i}')
            if start and end and cap:
                TimeSlot.objects.create(
                    campaign=campaign,
                    start_time=start,
                    end_time=end,
                    capacity=int(cap),
                )

        messages.success(request, f"Campagne {campaign.name} creee avec succes.")
        return redirect('hospital_dashboard')

    return render(request, 'campaigns/create_campaign.html', {
        'form': form,
        'slot_form': slot_form,
    })


@login_required
def manage_campaign(request, campaign_id):
    """Hospital manages a campaign: view registrations, confirm/cancel, mark attendance."""
    try:
        hospital = request.user.hospital
    except Hospital.DoesNotExist:
        return redirect('landing')

    campaign = get_object_or_404(Campaign, pk=campaign_id, hospital=hospital)
    slots = campaign.slots.all().prefetch_related('registrations__donor__user').order_by('start_time')

    if request.method == 'POST':
        reg_id = request.POST.get('registration_id')
        action = request.POST.get('action')
        reg = get_object_or_404(Registration, pk=reg_id, slot__campaign=campaign)

        if action == 'confirm':
            reg.status = 'confirmed'
            reg.save(update_fields=['status'])
            notify_registration_status(reg, 'confirmed')
            messages.success(request, f"{reg.donor.user.get_full_name()} inscription confirmee.")
        elif action == 'cancel':
            reg.status = 'cancelled'
            reg.save(update_fields=['status'])
            notify_registration_status(reg, 'cancelled')
            messages.info(request, f"{reg.donor.user.get_full_name()} inscription annulee.")
        elif action == 'attended':
            reg.attended = True
            reg.save(update_fields=['attended'])
            messages.success(request, f"{reg.donor.user.get_full_name()} marque comme present.")
        elif action == 'absent':
            reg.attended = False
            reg.save(update_fields=['attended'])

    return render(request, 'campaigns/manage_campaign.html', {
        'campaign': campaign,
        'slots': slots,
    })
