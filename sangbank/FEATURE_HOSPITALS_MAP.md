# Feature: Interactive Hospitals Map for Donors

## Date: May 18, 2026

## Feature Overview
Added an interactive map feature that allows donors to see nearby hospitals and clinics in real-time, with special focus on Sfax region.

## Key Features

### 1. **Interactive Map with Leaflet.js**
- Open-source mapping library (no API key required)
- OpenStreetMap tiles for detailed street view
- Smooth zoom and pan controls
- Mobile-responsive design

### 2. **Hospital Markers**
- Red hospital icons for all registered hospitals
- Green marker for donor's current location
- Click markers to see hospital details in popup
- Automatic clustering for better visibility

### 3. **Hospital Information Display**
- Hospital name
- City and address
- Phone number
- Validation status (Validé / En attente)
- Visual indicators (green dot = validated, orange = pending)

### 4. **Filtering Options**
- **Filter by City**: Show only hospitals in specific city
- **Filter by Status**: Show only validated hospitals
- Auto-select donor's city by default
- Real-time filter updates on map and list

### 5. **Dual View**
- **Map View**: Visual representation with markers
- **List View**: Detailed hospital information below map
- "Voir sur la carte" button to focus on specific hospital
- Synchronized filtering between map and list

### 6. **Location Features**
- "Me localiser" button to center map on donor
- Donor position marked with green pin
- Default center on Sfax (34.74°N, 10.76°E)
- Zoom level adjusts automatically

## Technical Implementation

### Files Created
1. **templates/accounts/hospitals_map.html**
   - Full-page map interface
   - Leaflet.js integration
   - Hospital list with filters
   - Responsive design

### Files Modified
1. **accounts/views.py**
   - Added `hospitals_map()` view function
   - Fetches all hospitals from database
   - Gets unique cities for filter dropdown

2. **accounts/urls.py**
   - Added route: `donor/hospitals-map/`
   - URL name: `hospitals_map`

3. **templates/accounts/donor_dashboard.html**
   - Added "Carte des Hôpitaux" button in header
   - Primary button styling for visibility

## Map Coordinates

### Sfax Region (Default)
- **Center**: 34.7406°N, 10.7603°E
- **Zoom Level**: 13 (city view)
- **Coverage**: Sfax and surrounding areas

### Hospital Locations
Currently using randomized coordinates around Sfax center. To add real coordinates:

```javascript
// In hospitals_map.html, update hospital data:
{
    id: {{ hospital.id }},
    name: "{{ hospital.name }}",
    lat: 34.7500,  // Real latitude
    lng: 10.7700,  // Real longitude
}
```

### How to Get Real Coordinates
1. Go to Google Maps
2. Right-click on hospital location
3. Click coordinates to copy
4. Update in Hospital model or template

## User Experience

### Donor Workflow
1. Login as donor
2. Click "Carte des Hôpitaux" button on dashboard
3. See map centered on their city (Sfax)
4. Green marker shows their location
5. Red markers show all hospitals
6. Click markers for details
7. Use filters to narrow search
8. Click "Voir sur la carte" to focus on specific hospital
9. Click "Me localiser" to return to their position

### Visual Design
- Dark theme matching BloodConnect style
- Blood-red color scheme for hospitals
- Green for donor location
- Smooth animations and transitions
- Clear, readable popups
- Professional hospital list cards

## Filter Functionality

### City Filter
```javascript
// Shows only hospitals in selected city
// Auto-selects donor's city
// Updates both map markers and list items
```

### Status Filter
```javascript
// "Tous" - Show all hospitals
// "Validés uniquement" - Show only validated hospitals
// Helps donors find trusted facilities
```

## Future Enhancements

### Phase 1 (Current)
- ✅ Basic map with hospital markers
- ✅ Donor location marker
- ✅ City and status filters
- ✅ Hospital information popups
- ✅ List view with details

### Phase 2 (Recommended)
- [ ] Add real GPS coordinates for all hospitals
- [ ] Distance calculation from donor to hospital
- [ ] Sort hospitals by distance
- [ ] Directions link to Google Maps
- [ ] Show hospital stock status on map
- [ ] Filter by blood group availability

### Phase 3 (Advanced)
- [ ] Real-time geolocation (browser GPS)
- [ ] Route planning with turn-by-turn directions
- [ ] Traffic information
- [ ] Hospital operating hours
- [ ] Appointment booking from map
- [ ] Save favorite hospitals

## Database Considerations

### Current Setup
- Uses existing Hospital model
- No new database fields required
- Coordinates generated dynamically

### Recommended Addition
Add coordinates to Hospital model:

```python
class Hospital(models.Model):
    # ... existing fields ...
    latitude = models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True)
    longitude = models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True)
```

Then update template to use real coordinates:
```javascript
lat: {{ hospital.latitude|default:"34.74" }},
lng: {{ hospital.longitude|default:"10.76" }},
```

## Testing Checklist

- [x] Map loads correctly
- [x] Donor marker appears at correct location
- [x] Hospital markers appear for all hospitals
- [x] Popups show correct information
- [x] City filter works
- [x] Status filter works
- [x] "Me localiser" button centers on donor
- [x] "Voir sur la carte" focuses on hospital
- [x] List view syncs with map
- [x] Mobile responsive design
- [x] Dark theme styling consistent

## Browser Compatibility

- ✅ Chrome/Edge (latest)
- ✅ Firefox (latest)
- ✅ Safari (latest)
- ✅ Mobile browsers (iOS/Android)

## Performance

- Lightweight: ~50KB Leaflet.js library
- Fast loading: OpenStreetMap CDN
- No API limits or costs
- Smooth on mobile devices

## Accessibility

- Keyboard navigation supported
- Screen reader friendly
- High contrast markers
- Clear labels and descriptions
- Focus indicators on interactive elements

## Notes

- Map uses OpenStreetMap (free, no API key)
- Leaflet.js is open-source and well-maintained
- Coordinates are approximate for demo
- Add real coordinates for production use
- Consider adding hospital photos/logos
- Can integrate with Google Maps for directions
