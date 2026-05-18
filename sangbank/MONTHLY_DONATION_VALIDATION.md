# Monthly Donation Validation

## Overview
Implemented a system-wide validation to prevent donors from donating more than once per month, regardless of which hospital they donate to.

## Changes Made

### 1. Utility Function (`donations/models.py`)
Added `has_donated_this_month()` helper function that:
- Checks if a donor has already donated in a given month
- Returns both a boolean flag and the existing donation object
- Can check against any date (defaults to today)

```python
def has_donated_this_month(donor, check_date=None):
    """
    Check if a donor has already donated in the same month as check_date.
    Returns (has_donated: bool, existing_donation: Donation or None)
    """
```

### 2. Urgent Request Responses (`accounts/views.py`)
Updated `respond_to_request()` view to:
- Check if donor has donated this month before allowing them to volunteer
- Display warning message with the date and hospital of their previous donation
- Prevent the donor from responding to urgent requests until next month

### 3. Campaign Registrations (`campaigns/views.py`)
Updated `register_for_slot()` view to:
- Check if donor has donated this month before allowing campaign registration
- Use the campaign date for validation (not today's date)
- Display warning message with previous donation details
- Prevent registration until the next month

### 4. Donation Form (`donations/forms.py`)
Enhanced `DonationForm.clean_donor_username()` to:
- Check for existing donations in the same month
- Show which hospital the donor already donated to
- Properly exclude the current instance when editing
- Display clear error message preventing duplicate monthly donations

## User Experience

When a donor tries to donate/volunteer twice in the same month, they will see:

**Warning Message:**
```
Vous avez deja fait un don ce mois-ci le DD/MM/YYYY a [Hospital Name]. 
Un donneur ne peut donner qu'une fois par mois.
```

## Validation Points

The monthly donation check is enforced at three critical points:

1. **Volunteering for Urgent Requests** - When donor clicks to respond to an urgent blood request
2. **Registering for Campaigns** - When donor tries to register for a campaign time slot
3. **Recording Donations** - When hospital staff manually records a completed donation

## Technical Details

- Month calculation handles year boundaries correctly (December → January)
- Validation uses the donation/campaign date, not the current date
- Form validation properly excludes the current instance during edits
- All error messages are in French to match the application language
- The validation is consistent across all entry points

## Testing Recommendations

Test the following scenarios:
1. Donor donates at Hospital A, then tries to volunteer for urgent request at Hospital B (same month) → Should be blocked
2. Donor donates at Hospital A, then tries to register for campaign at Hospital B (same month) → Should be blocked
3. Donor donates in January, tries to donate in February → Should be allowed
4. Hospital tries to record a donation for a donor who already donated this month → Should show error
5. Editing an existing donation record → Should not trigger false positive
