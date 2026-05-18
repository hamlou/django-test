# Installing PDF Export Feature

## Quick Install

To enable PDF export functionality, install reportlab:

```bash
pip install reportlab
```

That's it! The PDF export buttons will now work.

---

## What Gets Enabled

Once reportlab is installed, you'll have:

1. **📄 PDF Donneurs** button in admin dashboard
   - Exports all donors to professional PDF table
   - Includes: ID, Name, Blood Group, City, Phone, Availability, Donations, Badge

2. **📄 PDF Urgences** button in admin dashboard
   - Exports all urgent requests to professional PDF table
   - Includes: ID, Hospital, City, Blood Group, Urgency, Quantities, Status, Responses

---

## If You Don't Install reportlab

No problem! The system will still work:
- CSV exports will continue to function normally
- PDF buttons will show a friendly error message
- No crashes or errors

---

## Testing PDF Export

1. Install reportlab:
   ```bash
   pip install reportlab
   ```

2. Restart Django server:
   ```bash
   python manage.py runserver 8001
   ```

3. Login as admin: http://127.0.0.1:8001/admin-portal/

4. Click **📄 PDF Donneurs** or **📄 PDF Urgences**

5. PDF file downloads automatically

---

## PDF Features

- **Professional Layout:** Clean table design with headers
- **Color Coding:** Red header matching BloodConnect branding
- **Landscape Orientation:** Fits more columns
- **Auto-sizing:** Adjusts to content
- **Pagination:** Handles large datasets
- **Date Stamped:** Filename includes export date

---

## Troubleshooting

### Error: "PDF export n'est pas disponible"
**Solution:** Install reportlab
```bash
pip install reportlab
```

### Error: "No module named 'reportlab'"
**Solution:** Make sure you're in the correct virtual environment
```bash
# Activate virtual environment first
env\Scripts\activate  # Windows
source env/bin/activate  # Linux/Mac

# Then install
pip install reportlab
```

### PDF downloads but is empty
**Solution:** Check that you have data in the database
- Add some donors
- Create some urgent requests
- Try export again

---

## Alternative: Use CSV Export

If you prefer not to install reportlab, CSV exports work perfectly:
- **📊 CSV Donneurs** - Always available
- **📊 CSV Urgences** - Always available
- **📊 CSV Campagnes** - Always available

CSV files can be opened in Excel, Google Sheets, or any spreadsheet software.

---

## Summary

| Feature | Requires reportlab? | Status |
|---------|-------------------|--------|
| CSV Export | ❌ No | ✅ Always works |
| PDF Export | ✅ Yes | ✅ Works after install |
| Dashboard | ❌ No | ✅ Always works |
| All other features | ❌ No | ✅ Always works |

**Recommendation:** Install reportlab for the best experience, but it's optional.

---

**Installation Time:** < 1 minute
**File Size:** ~2 MB
**Dependencies:** None (reportlab is standalone)
