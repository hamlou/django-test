# Fix: Hospitals Map URL Error

## Date: May 18, 2026

## Error
```
NoReverseMatch at /accounts/donor/dashboard/
Reverse for 'hospitals_map' not found. 'hospitals_map' is not a valid view function or pattern name.
```

## Root Cause
There was a **syntax error in the hospitals_map.html template** that prevented Django from loading the URL patterns properly.

### The Bug
In `templates/accounts/hospitals_map.html` line ~145:
```javascript
// WRONG - Missing closing quote after "Sfax
lng: {% if hospital.city == "Sfax %}10.76 + (Math.random() * 0.05){% else %}10.18 + (Math.random() * 0.1){% endif %}
```

### The Fix
```javascript
// CORRECT - Added closing quote
lng: {% if hospital.city == "Sfax" %}10.76 + (Math.random() * 0.05){% else %}10.18 + (Math.random() * 0.1){% endif %}
```

## Solution Applied
Fixed the template syntax error by adding the missing closing quote in the Django template condition.

## Files Modified
- `templates/accounts/hospitals_map.html` - Fixed syntax error on line ~145

## Next Steps
**IMPORTANT**: Restart the Django development server for changes to take effect:

```bash
# Stop the current server (Ctrl+C)
# Then restart:
python manage.py runserver 8001
```

## Verification Steps
1. Restart Django server
2. Login as donor
3. Navigate to donor dashboard
4. Click "Carte des Hôpitaux" button
5. Map page should load successfully

## Why This Happened
Django template syntax errors can sometimes prevent URL patterns from being recognized properly. The missing quote caused a parsing error that cascaded through the URL resolution system.

## All Components Are Now in Place
✅ View function: `hospitals_map()` in `accounts/views.py`
✅ URL pattern: `donor/hospitals-map/` in `accounts/urls.py`
✅ Template: `templates/accounts/hospitals_map.html` (syntax fixed)
✅ Button: Added to donor dashboard

After restarting the server, the map feature should work correctly!
