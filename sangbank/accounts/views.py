"""
BloodConnect -- Account Views
Handles authentication, registration, dashboards, profile, and donor matching.
"""
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib.auth import login, logout, authenticate
from django.contrib import messages
from django.db.models import Q, Case, When, Value, IntegerField
from datetime import date

from .models import Donor, Hospital, COMPATIBILITY, BLOOD_GROUP_CHOICES
from .forms import (
    LoginForm, DonorRegistrationForm, HospitalRegistrationForm, DonorProfileForm
)
from donations.models import UrgentRequest, Donation, RequestResponse
from donations.matching import get_matched_donors
from campaigns.models import Campaign, TimeSlot, Registration
from notifications.utils import create_login_notifications, notify_compatible_request


# -----------------------------------------------
#  AUTHENTICATION
# -----------------------------------------------

def login_view(request):
    """Handle user login with role-based redirect."""
    if request.user.is_authenticated:
        return _redirect_by_role(request.user)

    form = LoginForm(request, data=request.POST or None)
    if request.method == 'POST' and form.is_valid():
        user = form.get_user()
        login(request, user)
        messages.success(request, f'Bienvenue, {user.get_full_name() or user.username} !')
        # Generate contextual notifications at login
        create_login_notifications(user)
        return _redirect_by_role(user)

    return render(request, 'accounts/login.html', {'form': form})


def register_donor(request):
    """Register a new blood donor."""
    if request.user.is_authenticated:
        return _redirect_by_role(request.user)

    form = DonorRegistrationForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        donor = form.save()
        login(request, donor.user)
        messages.success(request, 'Votre compte donneur a ete cree avec succes ! Bienvenue sur BloodConnect.')
        return redirect('donor_dashboard')

    return render(request, 'accounts/register_donor.html', {'form': form})


def register_hospital(request):
    """Register a new hospital (requires admin validation)."""
    if request.user.is_authenticated:
        return _redirect_by_role(request.user)

    form = HospitalRegistrationForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        hospital = form.save()
        login(request, hospital.user)
        messages.info(
            request,
            'Votre compte hopital a ete cree. Il doit etre valide par un administrateur.'
        )
        return redirect('hospital_dashboard')

    return render(request, 'accounts/register_hospital.html', {'form': form})


def logout_view(request):
    """Logout and redirect to landing page."""
    if request.method == 'POST':
        logout(request)
        messages.success(request, 'Vous avez ete deconnecte avec succes.')
    return redirect('landing')


# -----------------------------------------------
#  DONOR VIEWS
# -----------------------------------------------

@login_required
def donor_dashboard(request):
    """Main donor dashboard with eligibility, compatible requests, history, and campaigns."""
    try:
        donor = request.user.donor
    except Donor.DoesNotExist:
        messages.error(request, "Acces reserve aux donneurs.")
        return redirect('landing')

    # City filter for urgent requests
    city_filter = request.GET.get('city', '')

    # Compatible urgent requests using COMPATIBILITY matrix
    compatible_groups = COMPATIBILITY.get(donor.blood_group, [])
    urgent_qs = UrgentRequest.objects.filter(
        status='open',
        blood_group__in=compatible_groups
    ).select_related('hospital')

    if city_filter:
        urgent_qs = urgent_qs.filter(hospital__city__iexact=city_filter)

    # Sort: same city first, then by urgency level, then deadline
    urgency_order = {'critical': 0, 'urgent': 1, 'normal': 2}
    urgent_requests = sorted(
        urgent_qs,
        key=lambda r: (
            0 if r.hospital.city.lower() == donor.city.lower() else 1,
            urgency_order.get(r.urgency, 9),
            r.deadline,
        )
    )

    # Already responded requests
    responses = RequestResponse.objects.filter(donor=donor)
    responded_status = {r.urgent_request_id: r.status for r in responses}
    responded_ids = list(responded_status.keys())

    upcoming_campaigns = Campaign.objects.filter(
        is_active=True,
        date__gte=date.today()
    ).select_related('hospital').order_by('date')[:5]

    donation_history = Donation.objects.filter(
        donor=donor
    ).select_related('hospital').order_by('-donation_date')[:10]

    # My campaign registrations
    my_registrations = Registration.objects.filter(
        donor=donor
    ).exclude(status='cancelled').select_related('slot__campaign__hospital')

    # Distinct cities for filter dropdown
    cities = list(
        UrgentRequest.objects.filter(status='open')
        .select_related('hospital')
        .values_list('hospital__city', flat=True)
        .distinct()
    )

    return render(request, 'accounts/donor_dashboard.html', {
        'donor': donor,
        'urgent_requests': urgent_requests,
        'responded_ids': responded_ids,
        'responded_status': responded_status,
        'upcoming_campaigns': upcoming_campaigns,
        'donation_history': donation_history,
        'my_registrations': my_registrations,
        'cities': sorted(set(cities)),
        'selected_city': city_filter,
        'hospitals': Hospital.objects.all().order_by('city', 'name'),
    })


@login_required
def donor_profile(request):
    """Donor profile edit page."""
    try:
        donor = request.user.donor
    except Donor.DoesNotExist:
        return redirect('landing')

    form = DonorProfileForm(
        request.POST or None,
        instance=donor,
        user=request.user
    )
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, 'Profil mis a jour avec succes.')
        return redirect('donor_dashboard')

    return render(request, 'accounts/donor_profile.html', {'form': form, 'donor': donor})


@login_required
def hospitals_map(request):
    """Show map of nearby hospitals for donors."""
    try:
        donor = request.user.donor
    except Donor.DoesNotExist:
        messages.error(request, "Acces reserve aux donneurs.")
        return redirect('landing')
    
    # Get all hospitals
    hospitals = Hospital.objects.all().order_by('city', 'name')
    
    # Get unique cities
    cities = Hospital.objects.values_list('city', flat=True).distinct().order_by('city')
    
    return render(request, 'accounts/hospitals_map.html', {
        'donor': donor,
        'hospitals': hospitals,
        'cities': cities,
    })


@login_required
def toggle_availability(request):
    """Quick toggle donor availability status."""
    try:
        donor = request.user.donor
    except Donor.DoesNotExist:
        messages.error(request, "Acces reserve aux donneurs.")
        return redirect('landing')
    
    if request.method == 'POST':
        new_status = request.POST.get('status')
        if new_status in ['available', 'unavailable', 'traveling']:
            donor.availability = new_status
            donor.save(update_fields=['availability'])
            
            status_labels = {
                'available': 'Disponible',
                'unavailable': 'Temporairement indisponible',
                'traveling': 'En deplacement / Occupe'
            }
            messages.success(request, f'Votre statut a ete change a: {status_labels[new_status]}')
        else:
            messages.error(request, 'Statut invalide.')
    
    return redirect('donor_dashboard')


@login_required
def respond_to_request(request, request_id):
    """Donor responds to an urgent blood request."""
    try:
        donor = request.user.donor
    except Donor.DoesNotExist:
        messages.error(request, "Acces reserve aux donneurs.")
        return redirect('landing')

    urgent_req = get_object_or_404(UrgentRequest, pk=request_id, status='open')

    # Check eligibility
    if not donor.is_eligible:
        messages.warning(request, f"Vous n'etes pas encore eligible. Prochain don possible le {donor.next_eligible_date}.")
        return redirect('donor_dashboard')

    # Check availability
    if not donor.is_active_donor:
        messages.warning(request, "Votre statut est actuellement indisponible. Modifiez votre disponibilite dans votre profil.")
        return redirect('donor_dashboard')

    # Check compatibility
    compatible = COMPATIBILITY.get(donor.blood_group, [])
    if urgent_req.blood_group not in compatible:
        messages.error(request, "Votre groupe sanguin n'est pas compatible avec cette demande.")
        return redirect('donor_dashboard')

    # Check if already responded
    if RequestResponse.objects.filter(donor=donor, urgent_request=urgent_req).exists():
        messages.info(request, "Vous avez deja repondu a cette demande.")
        return redirect('donor_dashboard')

    # Check if donor has already donated this month
    from donations.models import has_donated_this_month
    has_donated, existing_donation = has_donated_this_month(donor)
    if has_donated:
        messages.warning(
            request, 
            f"Vous avez deja fait un don ce mois-ci le {existing_donation.donation_date.strftime('%d/%m/%Y')} "
            f"a {existing_donation.hospital.name}. Un donneur ne peut donner qu'une fois par mois."
        )
        return redirect('donor_dashboard')

    if request.method == 'POST':
        notes = request.POST.get('notes', '')
        RequestResponse.objects.create(
            donor=donor,
            urgent_request=urgent_req,
            notes=notes,
            status='pending'
        )
        messages.success(request, f"Votre reponse a la demande de {urgent_req.hospital.name} a ete enregistree. Merci !")
        return redirect('donor_dashboard')

    return render(request, 'accounts/respond_request.html', {
        'urgent_request': urgent_req,
        'donor': donor,
    })


# -----------------------------------------------
#  HOSPITAL VIEWS
# -----------------------------------------------

@login_required
def hospital_dashboard(request):
    """Main hospital dashboard with requests, campaigns, responses, and stock status."""
    try:
        hospital = request.user.hospital
    except Hospital.DoesNotExist:
        messages.error(request, "Acces reserve aux hopitaux.")
        return redirect('landing')

    # Handle stock status and response updates via POST
    if request.method == 'POST':
        if 'stock_status' in request.POST:
            new_status = request.POST.get('stock_status')
            if new_status in ('stable', 'low', 'critical'):
                hospital.stock_status = new_status
                hospital.save(update_fields=['stock_status'])
                messages.success(request, f"Statut du stock mis a jour.")
                return redirect('hospital_dashboard')
                
        response_id = request.POST.get('response_id')
        action = request.POST.get('action')
        if response_id and action:
            resp = get_object_or_404(RequestResponse, pk=response_id, urgent_request__hospital=hospital)
            if action == 'confirm':
                resp.status = 'confirmed'
                resp.save()
                messages.success(request, f"Reponse de {resp.donor.user.get_full_name()} confirmee.")
            elif action == 'cancel':
                resp.status = 'cancelled'
                resp.save()
                messages.info(request, f"Reponse de {resp.donor.user.get_full_name()} annulee.")
            return redirect('hospital_dashboard')

    active_requests = UrgentRequest.objects.filter(
        hospital=hospital, status='open'
    ).order_by('-urgency', 'deadline')

    closed_requests = UrgentRequest.objects.filter(
        hospital=hospital
    ).exclude(status='open').order_by('-created_at')[:10]

    campaigns = Campaign.objects.filter(hospital=hospital).order_by('-date')

    recent_responses = RequestResponse.objects.filter(
        urgent_request__hospital=hospital
    ).select_related('donor__user', 'urgent_request').order_by('-responded_at')[:15]

    # Stats
    total_requests = UrgentRequest.objects.filter(hospital=hospital).count()
    total_fulfilled = UrgentRequest.objects.filter(hospital=hospital, status='fulfilled').count()
    total_responses = RequestResponse.objects.filter(urgent_request__hospital=hospital).count()

    return render(request, 'hospital/hospital_dashboard.html', {
        'hospital': hospital,
        'active_requests': active_requests,
        'closed_requests': closed_requests,
        'campaigns': campaigns,
        'recent_responses': recent_responses,
        'total_requests': total_requests,
        'total_fulfilled': total_fulfilled,
        'total_responses': total_responses,
    })


@login_required
def create_urgent_request(request):
    """Hospital creates a new urgent blood request."""
    try:
        hospital = request.user.hospital
    except Hospital.DoesNotExist:
        messages.error(request, "Acces reserve aux hopitaux.")
        return redirect('landing')

    if not hospital.is_validated:
        messages.warning(request, "Votre compte doit etre valide par un administrateur.")
        return redirect('hospital_dashboard')

    if request.method == 'POST':
        from donations.forms import UrgentRequestForm
        form = UrgentRequestForm(request.POST)
        if form.is_valid():
            req = form.save(commit=False)
            req.hospital = hospital
            req.save()
            # Notify compatible donors
            notify_compatible_request(req)
            messages.success(request, f"Demande urgente pour {req.blood_group} publiee avec succes.")
            return redirect('hospital_dashboard')
    else:
        from donations.forms import UrgentRequestForm
        form = UrgentRequestForm()

    return render(request, 'hospital/create_request.html', {
        'form': form,
        'hospital': hospital,
    })


@login_required
def edit_urgent_request(request, request_id):
    """Hospital edits an existing urgent request."""
    try:
        hospital = request.user.hospital
    except Hospital.DoesNotExist:
        return redirect('landing')

    urgent_req = get_object_or_404(UrgentRequest, pk=request_id, hospital=hospital)

    if request.method == 'POST':
        from donations.forms import UrgentRequestForm
        form = UrgentRequestForm(request.POST, instance=urgent_req)
        if form.is_valid():
            form.save()
            messages.success(request, "Demande mise a jour avec succes.")
            return redirect('hospital_dashboard')
    else:
        from donations.forms import UrgentRequestForm
        form = UrgentRequestForm(instance=urgent_req)

    return render(request, 'hospital/edit_request.html', {
        'form': form,
        'urgent_request': urgent_req,
    })


@login_required
def close_urgent_request(request, request_id):
    """Hospital closes an urgent request."""
    try:
        hospital = request.user.hospital
    except Hospital.DoesNotExist:
        return redirect('landing')

    urgent_req = get_object_or_404(UrgentRequest, pk=request_id, hospital=hospital)

    if request.method == 'POST':
        new_status = request.POST.get('status', 'closed')
        urgent_req.status = new_status
        urgent_req.save()
        label = 'satisfaite' if new_status == 'fulfilled' else 'fermee'
        messages.success(request, f"Demande marquee comme {label}.")

    return redirect('hospital_dashboard')


@login_required
def view_responses(request, request_id):
    """Hospital views donor responses to a specific request."""
    try:
        hospital = request.user.hospital
    except Hospital.DoesNotExist:
        return redirect('landing')

    urgent_req = get_object_or_404(UrgentRequest, pk=request_id, hospital=hospital)
    responses = urgent_req.responses.select_related('donor__user').order_by('-responded_at')

    if request.method == 'POST':
        response_id = request.POST.get('response_id')
        action = request.POST.get('action')
        resp = get_object_or_404(RequestResponse, pk=response_id, urgent_request=urgent_req)
        
        if action == 'confirm':
            resp.status = 'confirmed'
            resp.save()
            # Update quantity fulfilled
            urgent_req.quantity_fulfilled += 1
            if urgent_req.quantity_fulfilled >= urgent_req.quantity_needed:
                urgent_req.status = 'fulfilled'
            urgent_req.save()
            messages.success(request, f"Reponse de {resp.donor.user.get_full_name()} confirmee.")
            
        elif action == 'cancel':
            # If cancelling a confirmed response, decrease quantity
            if resp.status == 'confirmed':
                urgent_req.quantity_fulfilled = max(0, urgent_req.quantity_fulfilled - 1)
                if urgent_req.quantity_fulfilled < urgent_req.quantity_needed:
                    urgent_req.status = 'open'
                urgent_req.save()
            resp.status = 'cancelled'
            resp.save()
            messages.info(request, f"Reponse de {resp.donor.user.get_full_name()} annulee.")
            
        elif action == 'register_donation':
            # Check if donor already donated this month
            from datetime import date
            today = date.today()
            month_start = date(today.year, today.month, 1)
            if today.month == 12:
                month_end = date(today.year + 1, 1, 1)
            else:
                month_end = date(today.year, today.month + 1, 1)
            
            existing_donation = Donation.objects.filter(
                donor=resp.donor,
                donation_date__gte=month_start,
                donation_date__lt=month_end
            ).first()
            
            if existing_donation:
                messages.error(
                    request,
                    f"{resp.donor.user.get_full_name()} a deja fait un don ce mois-ci le {existing_donation.donation_date.strftime('%d/%m/%Y')}. "
                    f"Un donneur ne peut donner qu'une fois par mois."
                )
            else:
                # Check if donation already exists for this response
                existing = Donation.objects.filter(
                    donor=resp.donor,
                    urgent_request=urgent_req,
                    donation_date=today
                ).first()
                
                if not existing:
                    donation = Donation.objects.create(
                        donor=resp.donor,
                        hospital=hospital,
                        urgent_request=urgent_req,
                        donation_date=today,
                        is_verified=True,
                        verified_by=request.user
                    )
                    messages.success(request, f"Don de {resp.donor.user.get_full_name()} enregistre avec succes.")
                else:
                    messages.info(request, "Ce don a deja ete enregistre.")

    return render(request, 'hospital/view_responses.html', {
        'urgent_request': urgent_req,
        'responses': responses,
    })


@login_required
def matched_donors(request, request_id):
    """Hospital views intelligently ranked donors for a specific request."""
    try:
        hospital = request.user.hospital
    except Hospital.DoesNotExist:
        return redirect('landing')

    urgent_req = get_object_or_404(UrgentRequest, pk=request_id, hospital=hospital)
    ranked = get_matched_donors(urgent_req, limit=30)

    return render(request, 'hospital/matched_donors.html', {
        'urgent_request': urgent_req,
        'ranked_donors': ranked,
    })


@login_required
def register_donation(request):
    """Hospital registers a completed donation from a donor."""
    try:
        hospital = request.user.hospital
    except Hospital.DoesNotExist:
        messages.error(request, "Acces reserve aux hopitaux.")
        return redirect('landing')

    if request.method == 'POST':
        from donations.forms import DonationForm
        form = DonationForm(request.POST, hospital=hospital)
        if form.is_valid():
            donation = form.save(commit=False)
            donation.hospital = hospital
            donation.is_verified = True
            donation.verified_by = request.user
            donation.save()
            messages.success(request, f"Don de {donation.donor} enregistre avec succes.")
            return redirect('hospital_dashboard')
    else:
        from donations.forms import DonationForm
        form = DonationForm(hospital=hospital)

    return render(request, 'hospital/register_donation.html', {
        'form': form,
        'hospital': hospital,
    })


# -----------------------------------------------
#  HELPER
# -----------------------------------------------

def _redirect_by_role(user):
    """Redirect user to appropriate dashboard based on their role."""
    if user.is_superuser or user.is_staff:
        return redirect('admin_dashboard')
    if hasattr(user, 'donor'):
        return redirect('donor_dashboard')
    if hasattr(user, 'hospital'):
        return redirect('hospital_dashboard')
    return redirect('landing')


def home(request):
    """Redirect authenticated users to their dashboard, others to landing."""
    if request.user.is_authenticated:
        return _redirect_by_role(request.user)
    return redirect('landing')
