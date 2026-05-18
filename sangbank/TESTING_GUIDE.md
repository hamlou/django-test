# BloodConnect - Complete Testing Guide

## Overview
This guide will help you test all features of the BloodConnect platform to ensure proper role-based functionality and dynamic linking between Admin, Donor, and Hospital dashboards.

---

## Prerequisites

1. **Start the server:**
   ```bash
   cd c:\Users\hp\Desktop\DDjango\sangbank
   python manage.py runserver 8001
   ```

2. **Create test accounts** (if not already created):
   ```bash
   python manage.py createsuperuser
   # Username: admin
   # Email: admin@bloodconnect.com
   # Password: admin123
   ```

---

## ROLE 1: ADMINISTRATOR TESTING

### 1.1 Access Admin Dashboard
- **URL:** http://127.0.0.1:8001/admin-portal/
- **Login:** Use superuser credentials
- **Expected:** Dashboard with statistics, pending hospitals, recent donations, and requests

### 1.2 Hospital Validation Workflow
**Test Case:** Validate a hospital account

1. Register a new hospital account (see Hospital Testing section)
2. Login as admin
3. Go to Admin Dashboard
4. Find the pending hospital in "Hopitaux en attente de validation"
5. Click **"Valider"** button
6. **Expected Results:**
   - Success message appears
   - Hospital disappears from pending list
   - Hospital receives validation email
   - Hospital can now create urgent requests
   - Validated hospitals count increases

**Test Case:** Reject a hospital account

1. Find another pending hospital
2. Click **"Rejeter"** button
3. **Expected Results:**
   - Hospital account is deleted
   - Hospital receives rejection email
   - Pending hospitals count decreases

### 1.3 CSV Export Testing
**CRITICAL:** These exports should contain REAL DATA, not empty files!

**Test Case:** Export Donors CSV

1. Go to Admin Dashboard
2. Click **"Exporter Donneurs (CSV)"** button
3. **Expected Results:**
   - File downloads: `bloodconnect_donors_YYYY-MM-DD.csv`
   - File contains headers: ID, Nom, Prenom, Email, Groupe Sanguin, etc.
   - File contains ALL donor records with complete data
   - UTF-8 encoding with BOM (opens correctly in Excel)
   - Semicolon delimiter

**Test Case:** Export Requests CSV

1. Click **"Exporter Demandes (CSV)"** button
2. **Expected Results:**
   - File downloads: `bloodconnect_requests_YYYY-MM-DD.csv`
   - Contains: ID, Hopital, Ville, Groupe Sanguin, Urgence, Quantites, etc.
   - All urgent requests included with response counts

**Test Case:** Export Campaign Participants CSV

1. Click **"Exporter Participants Campagnes (CSV)"** button
2. **Expected Results:**
   - File downloads: `bloodconnect_campaign_participants_YYYY-MM-DD.csv`
   - Contains: Campagne, Hopital, Date, Creneau, Donneur, Status, etc.
   - All campaign registrations included

### 1.4 View All Donors
- **URL:** http://127.0.0.1:8001/admin-portal/donors/
- **Test:** Search, filter by blood group, filter by availability
- **Expected:** All donors displayed with complete information

### 1.5 View All Hospitals
- **URL:** http://127.0.0.1:8001/admin-portal/hospitals/
- **Expected:** All hospitals with validation status

---

## ROLE 2: DONOR TESTING

### 2.1 Donor Registration
**Test Case:** Register as a new donor

1. **URL:** http://127.0.0.1:8001/accounts/register/donor/
2. Fill in all fields:
   - Username: `donor_test`
   - Email: `donor@test.com`
   - Password: `donor123`
   - First Name: `Jean`
   - Last Name: `Dupont`
   - Blood Group: `O+`
   - Sex: `M`
   - Date of Birth: `1990-01-01`
   - City: `Tunis`
   - Phone: `+216 12 345 678`
3. Submit form
4. **Expected Results:**
   - Account created successfully
   - Redirected to donor dashboard
   - Profile shows all entered information

### 2.2 Donor Dashboard
**Test Case:** View compatible urgent requests

1. Login as donor
2. **URL:** http://127.0.0.1:8001/accounts/donor/dashboard/
3. **Expected Results:**
   - Dashboard shows donor profile with eligibility status
   - Compatible urgent requests displayed (based on blood compatibility)
   - Requests sorted by: same city first, then urgency, then deadline
   - Badge tier displayed (Nouveau, Bronze, Argent, Or, Platine)
   - Next eligible donation date shown
   - Donation history visible

**Test Case:** Filter requests by city

1. Use city dropdown filter
2. Select a city
3. **Expected:** Only requests from that city displayed

### 2.3 Respond to Urgent Request
**Test Case:** Donor responds to a request

1. Find a compatible urgent request
2. Click **"Je réponds"** button
3. **Expected Checks:**
   - If not eligible: Warning message with next eligible date
   - If unavailable: Warning to update availability
   - If incompatible blood: Error message
   - If already responded: Info message
4. If eligible, fill in notes (optional)
5. Submit response
6. **Expected Results:**
   - Success message
   - Response recorded in database
   - Hospital sees response in their dashboard
   - Request marked as "already responded" for this donor

### 2.4 Update Donor Profile
**Test Case:** Change availability status

1. Go to **Profile** page
2. Change availability to "Temporairement indisponible"
3. Save
4. **Expected Results:**
   - Profile updated
   - Donor no longer sees "Je réponds" buttons (or gets warning)
   - Admin dashboard shows updated availability

**Test Case:** Update contact information

1. Change phone number and city
2. Save
3. **Expected:** Changes reflected immediately in all views

### 2.5 View Donation History
1. Go to **Historique** tab
2. **Expected:** All verified donations listed with:
   - Hospital name
   - Donation date
   - Certificate download link (if verified)

### 2.6 Join Campaign
**Test Case:** Register for a campaign

1. View upcoming campaigns
2. Select a time slot
3. Register
4. **Expected Results:**
   - Registration confirmed
   - Appears in "Mes Inscriptions"
   - Hospital sees registration
   - Slot capacity decreases

---

## ROLE 3: HOSPITAL TESTING

### 3.1 Hospital Registration
**Test Case:** Register as a new hospital

1. **URL:** http://127.0.0.1:8001/accounts/register/hospital/
2. Fill in all fields:
   - Username: `hospital_test`
   - Email: `hospital@test.com`
   - Password: `hospital123`
   - Hospital Name: `Hopital Central`
   - Address: `123 Rue de la Sante, Tunis`
   - City: `Tunis`
   - Approval Number: `HC-2026-001`
   - Phone: `+216 71 123 456`
3. Submit form
4. **Expected Results:**
   - Account created
   - Message: "Votre compte doit etre valide par un administrateur"
   - Cannot create urgent requests yet
   - Appears in admin's pending hospitals list

### 3.2 Hospital Dashboard (Before Validation)
**Test Case:** Unvalidated hospital restrictions

1. Login as unvalidated hospital
2. Try to create urgent request
3. **Expected:** Warning message, redirected to dashboard
4. Try to access other features
5. **Expected:** All features blocked except viewing own dashboard

### 3.3 Hospital Dashboard (After Validation)
**Test Case:** Admin validates hospital

1. Admin validates the hospital (see Admin Testing)
2. Hospital receives validation email
3. Hospital logs in again
4. **Expected Results:**
   - Full access to all features
   - Can create urgent requests
   - Can create campaigns
   - Can view responses
   - Can register donations

### 3.4 Create Urgent Blood Request
**Test Case:** Hospital creates urgent request

1. Click **"Nouvelle Demande Urgente"**
2. Fill in form:
   - Blood Group: `A+`
   - Quantity Needed: `5`
   - Urgency: `Urgent`
   - Deadline: Tomorrow at 18:00
   - Description: `Accident de la route, besoin urgent`
3. Submit
4. **Expected Results:**
   - Request created successfully
   - Appears in hospital's active requests
   - Compatible donors see it in their dashboard
   - Donors receive notification (if notification system active)
   - Admin sees it in dashboard statistics

### 3.5 View Donor Responses
**Test Case:** Hospital manages responses

1. Wait for donors to respond (or create test responses)
2. Go to request detail
3. Click **"Voir les réponses"**
4. **Expected:** List of all donors who responded with:
   - Donor name, blood group, city, phone
   - Response time
   - Notes from donor
   - Status (pending/confirmed/cancelled)

**Test Case:** Confirm a donor response

1. Click **"Confirmer"** on a pending response
2. **Expected Results:**
   - Response status changes to "Confirmed"
   - `quantity_fulfilled` increments by 1
   - Progress bar updates
   - If quantity_fulfilled >= quantity_needed: request status → "fulfilled"
   - **"Enregistrer Don"** button appears

**Test Case:** Register donation from confirmed response

1. Click **"Enregistrer Don"** on confirmed response
2. **Expected Results:**
   - Donation record created
   - Donor's `last_donation_date` updated to today
   - Donor's `total_donations` increments
   - Donor's eligibility recalculated
   - Donor's badge tier may upgrade
   - Donation appears in donor's history
   - Admin sees donation in statistics

**Test Case:** Cancel a response

1. Click **"Annuler"** on a confirmed response
2. **Expected Results:**
   - Response status changes to "Cancelled"
   - `quantity_fulfilled` decrements by 1
   - If was fulfilled: request status → "open"

### 3.6 Edit Urgent Request
**Test Case:** Hospital modifies request

1. Click **"Modifier"** on an active request
2. Change quantity or deadline
3. Save
4. **Expected:** Changes reflected immediately

### 3.7 Close Urgent Request
**Test Case:** Mark request as fulfilled

1. Click **"Marquer Satisfaite"**
2. **Expected Results:**
   - Request status → "fulfilled"
   - Moves to closed requests
   - No longer visible to donors
   - Statistics updated

### 3.8 View Matched Donors
**Test Case:** Hospital finds compatible donors

1. Click **"Trouver Donneurs"** on a request
2. **Expected Results:**
   - List of compatible donors ranked by:
     - Same city (higher priority)
     - Eligibility
     - Availability
     - Total donations (experience)
   - Donor contact information visible
   - Blood group compatibility shown

### 3.9 Update Stock Status
**Test Case:** Hospital updates blood stock

1. In dashboard, use stock status dropdown
2. Select "Stock Bas" or "Stock Critique"
3. **Expected Results:**
   - Status updates immediately
   - Badge color changes
   - Admin sees updated status

### 3.10 Create Campaign
**Test Case:** Hospital creates donation campaign

1. Click **"Créer une Campagne"**
2. Fill in:
   - Name: `Journée Mondiale du Don de Sang`
   - Description: `Grande campagne de sensibilisation`
   - Date: Next week
   - Location: `Centre Culturel, Tunis`
   - City: `Tunis`
   - Target Blood Groups: `["O+", "A+", "B+"]`
3. Add time slots:
   - 09:00-12:00 (capacity: 20)
   - 14:00-17:00 (capacity: 20)
4. Submit
5. **Expected Results:**
   - Campaign created
   - Visible to all donors
   - Donors can register for slots
   - Hospital can manage registrations

### 3.11 Manage Campaign Registrations
**Test Case:** Hospital confirms registrations

1. View campaign registrations
2. Confirm or cancel registrations
3. Mark attendance after campaign
4. **Expected:** All changes reflected in donor dashboards

---

## DYNAMIC LINKING TESTS

### Test 1: Admin → Hospital → Donor Chain
**Scenario:** Admin validates hospital, hospital creates request, donor responds

1. Admin validates hospital
2. Hospital creates urgent request for `O+`
3. Donor with `O+` sees request in dashboard
4. Donor responds
5. Hospital sees response
6. Hospital confirms response
7. **Verify:**
   - `quantity_fulfilled` increments
   - Progress bar updates
   - Admin dashboard statistics update
   - All changes visible in real-time (after refresh)

### Test 2: Hospital → Donor → Admin Chain
**Scenario:** Hospital registers donation, donor stats update, admin sees it

1. Hospital registers donation for a donor
2. **Verify in Donor Dashboard:**
   - `last_donation_date` updated
   - `total_donations` incremented
   - Badge tier may change
   - Next eligible date recalculated
   - Donation appears in history
3. **Verify in Admin Dashboard:**
   - Total donations count increases
   - Donor appears in recent donations
   - CSV export includes new donation

### Test 3: Donor → Hospital → Admin Chain
**Scenario:** Donor updates availability, hospital sees it, admin sees it

1. Donor changes availability to "Indisponible"
2. **Verify in Hospital Dashboard:**
   - Donor no longer in matched donors list (or marked unavailable)
3. **Verify in Admin Dashboard:**
   - Active donors count decreases
   - CSV export shows updated availability

### Test 4: Campaign Full Workflow
**Scenario:** Hospital creates campaign, donors register, hospital manages

1. Hospital creates campaign with 2 slots (capacity 2 each)
2. 3 donors register (2 in slot 1, 1 in slot 2)
3. **Verify:**
   - Slot 1 shows "Complet"
   - Slot 2 shows "1 place restante"
4. Hospital confirms registrations
5. After campaign, hospital marks attendance
6. Hospital registers donations for attendees
7. **Verify:**
   - Donor stats updated
   - Admin sees campaign participants in CSV export

---

## BUTTON & LINK FUNCTIONALITY TESTS

### Admin Dashboard
- ✅ "Valider" button → Validates hospital
- ✅ "Rejeter" button → Deletes hospital
- ✅ "Exporter Donneurs (CSV)" → Downloads CSV with data
- ✅ "Exporter Demandes (CSV)" → Downloads CSV with data
- ✅ "Exporter Participants (CSV)" → Downloads CSV with data
- ✅ "Voir tous les donneurs" → Lists all donors
- ✅ "Voir tous les hopitaux" → Lists all hospitals

### Donor Dashboard
- ✅ "Je réponds" → Opens response form (with eligibility check)
- ✅ "Voir détails" → Shows request details
- ✅ "S'inscrire" → Registers for campaign slot
- ✅ "Annuler inscription" → Cancels registration
- ✅ "Télécharger certificat" → Downloads donation certificate
- ✅ City filter dropdown → Filters requests

### Hospital Dashboard
- ✅ "Nouvelle Demande Urgente" → Opens request form
- ✅ "Créer une Campagne" → Opens campaign form
- ✅ "Voir les réponses" → Shows donor responses
- ✅ "Trouver Donneurs" → Shows matched donors
- ✅ "Modifier" → Opens edit form
- ✅ "Marquer Satisfaite" → Closes request
- ✅ "Confirmer" (response) → Confirms donor + increments quantity
- ✅ "Enregistrer Don" → Creates donation record
- ✅ "Annuler" (response) → Cancels response + decrements quantity
- ✅ Stock status dropdown → Updates stock status

---

## EDGE CASES & ERROR HANDLING

### Test: Donor tries to respond twice
1. Donor responds to request
2. Tries to respond again
3. **Expected:** Info message "Vous avez deja repondu"

### Test: Ineligible donor tries to respond
1. Donor who donated recently tries to respond
2. **Expected:** Warning with next eligible date

### Test: Unavailable donor tries to respond
1. Donor with availability="unavailable" tries to respond
2. **Expected:** Warning to update availability

### Test: Hospital tries to edit another hospital's request
1. Hospital A tries to access Hospital B's request edit URL
2. **Expected:** 404 error (get_object_or_404 with hospital=request.user.hospital)

### Test: Unvalidated hospital tries to create request
1. Unvalidated hospital tries to access create request URL
2. **Expected:** Warning message, redirected to dashboard

### Test: Non-admin tries to access admin dashboard
1. Donor or Hospital tries to access /admin-portal/
2. **Expected:** Redirected to login or access denied

---

## PERFORMANCE TESTS

### Test: Large dataset CSV export
1. Create 100+ donors, 50+ requests, 20+ campaigns
2. Export CSVs
3. **Expected:** Files download within 5 seconds, contain all data

### Test: Dashboard with many requests
1. Create 50+ urgent requests
2. Load donor dashboard
3. **Expected:** Page loads within 2 seconds, requests properly sorted

---

## FINAL CHECKLIST

- [ ] All 3 roles can register and login
- [ ] Admin can validate/reject hospitals
- [ ] Admin CSV exports contain real data (not empty)
- [ ] Unvalidated hospitals are blocked from creating requests
- [ ] Validated hospitals can create requests
- [ ] Donors see only compatible requests
- [ ] Donor responses appear in hospital dashboard
- [ ] Hospital confirming response increments quantity_fulfilled
- [ ] Hospital registering donation updates donor stats
- [ ] Donor stats (donations, eligibility, badge) update correctly
- [ ] Campaign registration workflow works end-to-end
- [ ] All buttons and links are functional (not static)
- [ ] Email notifications sent on hospital validation
- [ ] Portal URL link works (not hardcoded)
- [ ] Cross-hospital access prevented
- [ ] All role-based access controls enforced

---

## REPORTING ISSUES

If any test fails, document:
1. Test case name
2. Steps to reproduce
3. Expected result
4. Actual result
5. Error messages (if any)
6. Screenshots (if applicable)

---

## SUCCESS CRITERIA

✅ **All roles are properly linked**
✅ **Admin actions affect donor and hospital dashboards**
✅ **Hospital actions affect donor stats and admin statistics**
✅ **Donor actions appear in hospital and admin views**
✅ **CSV exports contain complete, accurate data**
✅ **All buttons perform their intended actions**
✅ **No static/dummy functionality**
✅ **Role-based access control enforced everywhere**
✅ **Email notifications working**
✅ **Dynamic updates across all dashboards**

---

**Last Updated:** May 18, 2026
**Version:** 1.0
**Platform:** BloodConnect (SangBank)
