# BloodConnect - Quick Start Guide

## 🚀 Starting the Server

### 1. Navigate to the project directory
```bash
cd c:\Users\hp\Desktop\DDjango\sangbank
```

### 2. Activate virtual environment (if you have one)
```bash
# Windows
env\Scripts\activate

# Or if using venv
.venv\Scripts\activate
```

### 3. Install dependencies (if needed)
```bash
pip install django pillow resend openai
```

### 4. Run migrations (if needed)
```bash
python manage.py makemigrations
python manage.py migrate
```

### 5. Create superuser (if not already created)
```bash
python manage.py createsuperuser
# Username: admin
# Email: admin@bloodconnect.com
# Password: admin123
```

### 6. Start the development server
```bash
python manage.py runserver 8001
```

### 7. Access the application
- **Landing Page:** http://127.0.0.1:8001/
- **Admin Dashboard:** http://127.0.0.1:8001/admin-portal/
- **Django Admin:** http://127.0.0.1:8001/admin/

---

## 🧪 Quick Testing

### Test as Admin
1. Go to http://127.0.0.1:8001/admin-portal/
2. Login with superuser credentials
3. Check dashboard statistics
4. Try CSV exports (should download files with data)

### Test as Hospital
1. Register: http://127.0.0.1:8001/accounts/register/hospital/
2. Login and note the validation message
3. As admin, validate the hospital
4. Login as hospital again - now you can create requests

### Test as Donor
1. Register: http://127.0.0.1:8001/accounts/register/donor/
2. View compatible urgent requests
3. Respond to a request
4. Check your donation history

---

## 📊 Seeding Test Data (Optional)

If you have seed scripts:
```bash
python seed.py
# or
python seed_fast.py
```

---

## 🔧 Environment Variables (Optional)

Create a `.env` file in the sangbank directory:

```env
# Email notifications (get free key from resend.com)
RESEND_API_KEY=re_your_key_here

# AI Chatbot (get free key from nvidia.com)
NVIDIA_API_KEY=nvapi_your_key_here

# URLs
BASE_URL=http://127.0.0.1:8001
PORTAL_URL=http://127.0.0.1:8000
```

Then install python-decouple:
```bash
pip install python-decouple
```

And update settings.py to use:
```python
from decouple import config
RESEND_API_KEY = config('RESEND_API_KEY', default='re_placeholder')
```

---

## 📝 Testing Checklist

Follow the comprehensive testing guide in `TESTING_GUIDE.md`

Quick checks:
- [ ] Admin can validate hospitals
- [ ] CSV exports download with data
- [ ] Hospital can create urgent requests (after validation)
- [ ] Donors see compatible requests
- [ ] Confirming response updates quantity
- [ ] Registering donation updates donor stats

---

## 🐛 Troubleshooting

### Server won't start
```bash
# Check if port 8001 is already in use
netstat -ano | findstr :8001

# Kill the process if needed
taskkill /PID <process_id> /F

# Or use a different port
python manage.py runserver 8002
```

### Database errors
```bash
# Reset database (WARNING: deletes all data)
del db.sqlite3
python manage.py migrate
python manage.py createsuperuser
```

### Import errors
```bash
# Reinstall dependencies
pip install -r requirements.txt

# Or install individually
pip install django pillow resend openai
```

### Email notifications not working
- Check RESEND_API_KEY in settings.py
- Note: Free Resend accounts can only send to verified email addresses
- Check console for error messages

---

## 📚 Documentation

- **Testing Guide:** `TESTING_GUIDE.md` - Complete testing procedures
- **Changes Summary:** `CHANGES_SUMMARY.md` - All modifications made
- **This Guide:** `QUICK_START.md` - Getting started

---

## 🎯 Key Features to Test

1. **Role-Based Access**
   - Admin, Donor, Hospital have different dashboards
   - Unvalidated hospitals are restricted

2. **Dynamic Linking**
   - Admin validates hospital → Hospital can create requests
   - Hospital confirms response → Quantity updates
   - Hospital registers donation → Donor stats update

3. **CSV Exports**
   - All exports contain real data (not empty)
   - UTF-8 encoding works in Excel

4. **Email Notifications**
   - Hospitals receive validation/rejection emails

5. **Workflow Integration**
   - Request → Response → Confirmation → Donation
   - All steps update relevant dashboards

---

## ✅ Success Indicators

You'll know everything is working when:
- ✅ All 3 roles can register and access their dashboards
- ✅ Admin dashboard shows real statistics
- ✅ CSV exports download with actual data
- ✅ Hospital validation workflow completes
- ✅ Donor responses appear in hospital dashboard
- ✅ Confirming responses updates progress bars
- ✅ Registering donations updates donor stats
- ✅ Email notifications are sent

---

## 🆘 Need Help?

1. Check `TESTING_GUIDE.md` for detailed test cases
2. Check `CHANGES_SUMMARY.md` for what was modified
3. Check Django logs in the console
4. Check browser console for JavaScript errors

---

**Happy Testing! 🩸**
