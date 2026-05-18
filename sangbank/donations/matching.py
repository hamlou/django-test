"""
BloodConnect -- Intelligent Donor Matching Engine
Scores and ranks donors for a given urgent blood request.
"""
from accounts.models import Donor, COMPATIBILITY


def score_donor(donor, urgent_request):
    """
    Score a donor for a given urgent request (0-100 scale).
    Factors:
      - Blood compatibility    : +40 (required, 0 if not compatible)
      - Eligibility            : +25
      - Availability           : +20
      - Same-city proximity    : +15
    """
    score = 0

    # 1. Blood compatibility (mandatory filter — but also scored)
    compatible_groups = COMPATIBILITY.get(donor.blood_group, [])
    if urgent_request.blood_group not in compatible_groups:
        return 0  # Not compatible at all
    score += 40

    # 2. Eligibility
    if donor.is_eligible:
        score += 25

    # 3. Availability
    if donor.availability == 'available':
        score += 20
    elif donor.availability == 'unavailable':
        score += 5  # Small score: might become available

    # 4. Same city
    if donor.city.strip().lower() == urgent_request.hospital.city.strip().lower():
        score += 15

    return score


def get_matched_donors(urgent_request, limit=50):
    """
    Return a ranked list of (donor, score) tuples for a given request.
    Only includes donors with score > 0 (i.e. compatible blood group).
    """
    # Pre-filter: only donors with compatible blood groups
    compatible_groups = []
    for donor_bg, recipients in COMPATIBILITY.items():
        if urgent_request.blood_group in recipients:
            compatible_groups.append(donor_bg)

    donors = Donor.objects.filter(
        blood_group__in=compatible_groups,
    ).select_related('user')

    scored = []
    for donor in donors:
        s = score_donor(donor, urgent_request)
        if s > 0:
            scored.append((donor, s))

    # Sort by score descending
    scored.sort(key=lambda x: x[1], reverse=True)
    return scored[:limit]
