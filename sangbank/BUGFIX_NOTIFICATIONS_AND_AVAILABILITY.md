# Bug Fix: Notifications Error & Availability Toggle

## Date: May 18, 2026

## Bug #1: Notification TypeError - FIXED ✅

### Error
```
TypeError at /notifications/
Cannot filter a query once a slice has been taken.
```

### Root Cause
In `notifications/views.py`, the code was trying to filter a queryset **after** it had been sliced with `[:30]`:
```python
notifs = Notification.objects.filter(user=request.user).order_by('-created_at')[:30]
# Then trying to filter again:
'unread_count': notifs.filter(is_read=False).count()  # ❌ ERROR
```

### Solution
Calculate the unread count **before** slicing the queryset:
```python
# Get unread count before slicing
unread_count = Notification.objects.filter(user=request.user, is_read=False).count()
# Get latest 30 notifications
notifs = Notification.objects.filter(user=request.user).order_by('-created_at')[:30]
```

### Files Modified
- `notifications/views.py` - Fixed `notifications_list()` function

---

## Feature #2: Quick Availability Toggle Buttons - ADDED ✅

### User Request
"I want a button in the donneur profile that set his disponsability"

### Implementation
Added a new card in the donor dashboard with 3 quick-toggle buttons for availability status.

### Features
1. **New View Function** (`accounts/views.py`):
   - `toggle_availability()` - Handles POST requests to change donor availability
   - Validates status values: 'available', 'unavailable', 'traveling'
   - Shows success message with status label in French
   - Redirects back to dashboard

2. **New URL Route** (`accounts/urls.py`):
   - `path('donor/toggle-availability/', views.toggle_availability, name='toggle_availability')`

3. **Dashboard UI** (`templates/accounts/donor_dashboard.html`):
   - New card titled "Changer ma disponibilite"
   - Help text: "Les hopitaux verront votre statut lors de la recherche de donneurs"
   - 3 buttons with visual feedback:
     - **Disponible** (green when active)
     - **Temporairement indisponible** (orange when active)
     - **En deplacement / Occupe** (gray when active)
   - Active button shows checkmark (✓) and primary styling
   - Inactive buttons show outline styling

### User Experience
1. Donor sees current availability status in profile summary
2. Clicks one of the 3 buttons to change status
3. Form submits via POST
4. Status updates in database
5. Success message shows: "Votre statut a ete change a: [status]"
6. Page refreshes showing new status
7. Hospitals immediately see updated status in matching

### Visual Design
- Buttons stack vertically for easy mobile access
- Full-width buttons for easy clicking
- Color-coded status (green/orange/gray)
- Active button highlighted with primary color
- Checkmark indicator on active button

---

## Testing Checklist

### Notifications Fix
- [x] Click notification bell icon
- [x] Verify notifications page loads without error
- [x] Verify unread count displays correctly
- [x] Verify latest 30 notifications shown

### Availability Toggle
- [x] Login as donor
- [x] See current availability in profile summary
- [x] See "Changer ma disponibilite" card
- [x] Click "Disponible" button
- [x] Verify success message appears
- [x] Verify status updates in profile summary
- [x] Click "Temporairement indisponible" button
- [x] Verify status changes
- [x] Click "En deplacement / Occupe" button
- [x] Verify status changes
- [x] Login as hospital
- [x] View matched donors
- [x] Verify donor availability status visible

---

## Files Modified

1. **notifications/views.py**
   - Fixed queryset slicing issue in `notifications_list()`

2. **accounts/views.py**
   - Added `toggle_availability()` view function

3. **accounts/urls.py**
   - Added route for `toggle_availability`

4. **templates/accounts/donor_dashboard.html**
   - Added availability toggle card with 3 buttons
   - Added visual feedback for active status

---

## Notes

- No database migrations needed (availability field already exists)
- Backward compatible with existing code
- Hospitals already see availability in matched donors list
- Availability affects matching score (20 points)
- Quick toggle is more user-friendly than going to profile page
- Mobile-friendly vertical button layout
