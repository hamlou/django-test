# 🩸 BloodConnect REST API - Quick Reference Card

## 🚀 Quick Start
```
Server: http://127.0.0.1:8001/
API: http://127.0.0.1:8001/api/
```

---

## 📋 8 Main Endpoints

| Endpoint | Description | Example |
|----------|-------------|---------|
| `/api/donors/` | Donor profiles | `?blood_group=O+&city=Tunis` |
| `/api/hospitals/` | Hospital profiles | `?is_validated=true` |
| `/api/urgent-requests/` | Blood requests | `?urgency=critical&status=open` |
| `/api/donations/` | Donation history | `?is_verified=true` |
| `/api/request-responses/` | Donor responses | `?status=confirmed` |
| `/api/campaigns/` | Blood campaigns | `?is_active=true` |
| `/api/time-slots/` | Campaign slots | `?campaign=2` |
| `/api/registrations/` | Campaign registrations | `?status=confirmed` |

---

## ⚡ Special Actions (Custom Endpoints)

### Donors
- `/api/donors/eligible/` - Donors who can donate now
- `/api/donors/by_blood_group/` - Grouped by blood type

### Hospitals
- `/api/hospitals/validated/` - Validated hospitals only
- `/api/hospitals/critical_stock/` - Critical blood stock

### Urgent Requests
- `/api/urgent-requests/open_requests/` - Open requests
- `/api/urgent-requests/critical/` - Critical urgency
- `/api/urgent-requests/{id}/responses/` - Donor responses

### Donations
- `/api/donations/verified/` - Verified donations
- `/api/donations/statistics/` - Statistics

### Campaigns
- `/api/campaigns/active/` - Active campaigns
- `/api/campaigns/upcoming/` - Future campaigns
- `/api/campaigns/{id}/registrations/` - Registrations

### Time Slots
- `/api/time-slots/available/` - Available spots

### Registrations
- `/api/registrations/confirmed/` - Confirmed only
- `/api/registrations/statistics/` - Statistics

---

## 🔍 Common Filters

### Donors
```
?blood_group=O+
?city=Tunis
?availability=available
?search=Ahmed
?ordering=-total_donations
```

### Hospitals
```
?city=Sfax
?is_validated=true
?stock_status=critical
?search=Hopital
```

### Urgent Requests
```
?blood_group=A+
?status=open
?urgency=critical
?hospital__city=Tunis
?search=accident
```

### Donations
```
?donor__blood_group=O+
?hospital__city=Tunis
?is_verified=true
?donation_date=2026-05-01
```

### Campaigns
```
?city=Tunis
?is_active=true
?date=2026-06-01
?search=urgence
```

---

## 📊 Example Responses

### Donor List
```json
{
  "count": 15,
  "next": null,
  "previous": null,
  "results": [
    {
      "id": 1,
      "full_name": "Ahmed Ben Ali",
      "blood_group": "O+",
      "city": "Tunis",
      "availability": "available",
      "is_eligible": true,
      "total_donations": 5,
      "badge_tier": "Argent"
    }
  ]
}
```

### Urgent Request Detail
```json
{
  "id": 3,
  "hospital": {
    "name": "Hopital Charles Nicolle",
    "city": "Tunis"
  },
  "blood_group": "A+",
  "quantity_needed": 5,
  "fulfillment_percentage": 40,
  "urgency": "critical",
  "status": "open",
  "response_count": 8
}
```

### Statistics
```json
{
  "total_donations": 45,
  "verified_donations": 42,
  "by_blood_group": {
    "O+": 15,
    "A+": 12,
    "B+": 8
  }
}
```

---

## 🧪 Quick Tests

### Browser
```
http://127.0.0.1:8001/api/
http://127.0.0.1:8001/api/donors/
http://127.0.0.1:8001/api/donors/eligible/
http://127.0.0.1:8001/api/urgent-requests/critical/
http://127.0.0.1:8001/api/donations/statistics/
```

### PowerShell
```powershell
curl http://127.0.0.1:8001/api/donors/
curl http://127.0.0.1:8001/api/donors/eligible/
curl http://127.0.0.1:8001/api/urgent-requests/critical/
curl http://127.0.0.1:8001/api/donations/statistics/
```

---

## 🎯 Demo Scenario

**Finding a donor for emergency:**

1. **Check critical requests**
   ```
   GET /api/urgent-requests/critical/
   ```

2. **Get request details**
   ```
   GET /api/urgent-requests/3/
   ```

3. **Find compatible donors**
   ```
   GET /api/donors/?blood_group=A+&city=Tunis&availability=available
   ```

4. **Check eligibility**
   ```
   GET /api/donors/eligible/
   ```

5. **View responses**
   ```
   GET /api/urgent-requests/3/responses/
   ```

---

## 💡 Key Features

✅ **Pagination** - 10 items per page
✅ **Filtering** - Multiple filters per endpoint
✅ **Search** - Full-text search
✅ **Ordering** - Sort by any field
✅ **Custom Actions** - Specialized queries
✅ **Nested Data** - Related objects included
✅ **Computed Fields** - Automatic calculations
✅ **Browsable API** - Test in browser

---

## 📚 Full Documentation

- **Complete Guide**: `API_REST_GUIDE.md`
- **Testing Examples**: `API_TESTING_EXAMPLES.md`
- **Changes Summary**: `CHANGES_SUMMARY.md`

---

## 🎓 For Teacher Questions

**Q: What is REST API?**
A: Standard way for applications to communicate using HTTP and JSON.

**Q: Why add it?**
A: Enable mobile apps, third-party integration, automated reporting.

**Q: How to test?**
A: Open http://127.0.0.1:8001/api/ in browser.

**Q: What are the main files?**
A: `serializers.py` (JSON conversion), `api_views.py` (endpoints), `urls.py` (routes).

**Q: How does it relate to the web interface?**
A: Same database, different format (JSON vs HTML).

---

**BloodConnect REST API v1.0 - May 18, 2026**
