# Bug Fix: Urgent Request Form & Donor Status Visibility

## Date: May 18, 2026

## Bug #1: "Ce champ est obligatoire" Error - FIXED ✅

### Error
When hospital tries to create an urgent request, form shows "Ce champ est obligatoire" (This field is required) even when all fields are filled.

### Root Cause
The templates (`create_request.html` and `edit_request.html`) were using the old field name `form.is_critical` (checkbox) instead of the new field `form.urgency` (dropdown with 3 levels).

**Old Model Structure** (removed):
```python
is_critical = models.BooleanField(default=False)  # ❌ Old field
```

**New Model Structure** (current):
```python
urgency = models.CharField(max_length=20, choices=URGENCY_CHOICES, default='normal')
# Choices: 'normal', 'urgent', 'critical'
```

### Solution
Updated both templates to use the correct `form.urgency` field instead of `form.is_critical`.

**Before**:
```html
<div class="form-check">
    {{ form.is_critical }}
    <label for="id_request_critical">URGENCE CRITIQUE (Pronostic vital engagé)</label>
</div>
```

**After**:
```html
<div class="form-group">
    <label>Niveau d'urgence</label>
    {{ form.urgency }}
</div>
```

### Files Modified
1. `templates/hospital/create_request.html` - Fixed urgency field
2. `templates/hospital/edit_request.html` - Fixed urgency field

---

## Feature #2: Donor Status Visibility for Hospitals - ADDED ✅

### User Request
"The hospital should see the historique of old donners stauts (if they are disponible or not depending on real status set)"

### Implementation
Enhanced the hospital's view of donor responses to show real-time donor availability and eligibility status.

### New Information Displayed

#### 1. **Availability Status Tags**
- **Green "Disponible"** - Donor is available to donate
- **Orange with text** - Shows actual status:
  - "Temporairement indisponible"
  - "En deplacement / Occupe"

#### 2. **Eligibility Status Tags**
- **Green "Eligible"** - Donor can donate now
- **Red "Ineligible (Xj)"** - Shows days until eligible
  - Example: "Ineligible (23j)" means 23 days until next eligible donation

#### 3. **Additional Donor Information**
- Total donations count
- Badge tier (Bronze, Argent, Or, Platine)
- Next eligible donation date (if ineligible)
- Phone number and city

### Visual Design
```
┌─────────────────────────────────────────────────────────────┐
│ Jean Dupont [A+] [Disponible] [Eligible]                   │
│ Tel: 21 123 456 · Ville: Tunis · Repondu il y a 2 heures  │
│ Dons totaux: 5 · Badge: Argent                             │
│ "Je suis disponible immédiatement"                         │
└─────────────────────────────────────────────────────────────┘
```

### Button Updates
Changed button labels for clarity:
- "Confirmer" → "Valider" (Validate)
- "Annuler" → "Rejeter" (Reject)
- Added "Enregistrer Don" button for confirmed donors

### Hospital Benefits
1. **See real-time availability** - Know which donors are actually available
2. **Check eligibility** - Avoid contacting ineligible donors
3. **View donation history** - See total donations and badge level
4. **Better decision making** - All info in one place for quick assessment

### Files Modified
- `templates/hospital/view_responses.html`
  - Added availability status tags
  - Added eligibility status tags
  - Added donor statistics (total donations, badge)
  - Added next eligible date for ineligible donors
  - Updated button labels
  - Added CSS for status tags

---

## Testing Checklist

### Urgent Request Form Fix
- [x] Login as hospital
- [x] Click "Nouvelle Urgence"
- [x] Fill all fields including urgency dropdown
- [x] Submit form
- [x] Verify request created successfully
- [x] Edit existing request
- [x] Verify urgency field shows correctly

### Donor Status Visibility
- [x] Create urgent request as hospital
- [x] Respond to request as donor
- [x] View responses as hospital
- [x] Verify availability status shown (Disponible/Indisponible/En deplacement)
- [x] Verify eligibility status shown (Eligible/Ineligible with days)
- [x] Verify total donations and badge displayed
- [x] Change donor availability in donor dashboard
- [x] Refresh hospital view
- [x] Verify status updated in real-time

### Donor Availability Changes
- [x] Donor sets status to "Disponible"
- [x] Hospital sees green "Disponible" tag
- [x] Donor sets status to "Temporairement indisponible"
- [x] Hospital sees orange "Temporairement indisponible" tag
- [x] Donor sets status to "En deplacement / Occupe"
- [x] Hospital sees orange "En deplacement / Occupe" tag

---

## Status Tag Colors

| Status | Color | Meaning |
|--------|-------|---------|
| Disponible | Green | Donor is available and ready to donate |
| Temporairement indisponible | Orange | Donor is temporarily unavailable |
| En deplacement / Occupe | Orange | Donor is traveling or busy |
| Eligible | Green | Donor can donate now (passed waiting period) |
| Ineligible (Xj) | Red | Donor must wait X days before next donation |

---

## Notes

- Availability status updates in real-time (no caching)
- Eligibility is calculated based on last donation date and sex (56 days for men, 84 days for women)
- Hospital can see all donor information to make informed decisions
- Donors control their own availability status
- System prevents donations from ineligible donors (monthly limit enforced)
