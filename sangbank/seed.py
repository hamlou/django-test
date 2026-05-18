import os
import django
from datetime import date, timedelta
import random

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'sangbank.settings')
django.setup()

from django.contrib.auth.models import User
from accounts.models import Donor, Hospital, BLOOD_GROUP_CHOICES, AVAILABILITY_CHOICES, STOCK_STATUS_CHOICES
from donations.models import UrgentRequest, Donation, RequestResponse, URGENCY_CHOICES
from campaigns.models import Campaign, TimeSlot, Registration, REG_STATUS_CHOICES
from notifications.models import Notification
from django.utils import timezone

def seed():
    print("Clearing existing data...")
    Notification.objects.all().delete()
    RequestResponse.objects.all().delete()
    Registration.objects.all().delete()
    TimeSlot.objects.all().delete()
    Donation.objects.all().delete()
    UrgentRequest.objects.all().delete()
    Campaign.objects.all().delete()
    Hospital.objects.all().delete()
    Donor.objects.all().delete()
    User.objects.exclude(username='admin').delete() # Keep admin if it exists

    # Admin
    if not User.objects.filter(username='admin').exists():
        print("Creating admin user (admin / admin1234)...")
        User.objects.create_superuser('admin', 'admin@bloodconnect.app', 'admin1234')

    CITIES = ['Sfax', 'Tunis', 'Sousse', 'Bizerte', 'Nabeul', 'Gabes', 'Ariana', 'Monastir', 'Mahdia', 'Kairouan']
    BLOOD_GROUPS = [c[0] for c in BLOOD_GROUP_CHOICES]

    # Hospitals
    print("Creating 25 hospitals...")
    hospitals = []
    for i in range(1, 26):
        city = random.choice(CITIES)
        h_user = User.objects.create_user(f'hopital_{i}', f'contact{i}@hopital.tn', 'password')
        stock = random.choice(['stable', 'stable', 'low', 'critical'])
        is_val = random.random() > 0.1  # 90% validated
        h = Hospital.objects.create(
            user=h_user, name=f'Centre Hospitalier {city} {i}', city=city, 
            address=f'Rue de la Sante {i}', approval_number=f'AGR-{1000+i}', 
            phone=f'7{random.randint(1000000, 9999999)}', is_validated=is_val, stock_status=stock
        )
        if is_val:
            hospitals.append(h)

    # Donors
    print("Creating 850 donors...")
    donors = []
    users_to_create = []
    for i in range(1, 851):
        u = User(username=f'donneur{i}', email=f'donneur{i}@mail.com', first_name=f'Donneur{i}')
        u.set_password('password')
        users_to_create.append(u)
    
    User.objects.bulk_create(users_to_create)
    created_users = list(User.objects.filter(username__startswith='donneur'))

    donors_to_create = []
    for u in created_users:
        bg = random.choice(BLOOD_GROUPS)
        city = random.choice(CITIES)
        last_donation = timezone.now().date() - timedelta(days=random.randint(10, 365))
        availability = random.choices(['available', 'unavailable'], weights=[0.8, 0.2])[0]
        total_dons = random.randint(0, 15)
        
        donors_to_create.append(Donor(
            user=u, blood_group=bg, sex=random.choice(['M', 'F']),
            date_of_birth=date(1970 + random.randint(0, 35), random.randint(1, 12), random.randint(1, 28)), 
            city=city, phone=f'2{random.randint(1000000, 9999999)}',
            availability=availability,
            last_donation_date=last_donation if total_dons > 0 else None, 
            total_donations=total_dons
        ))
    Donor.objects.bulk_create(donors_to_create)
    donors = list(Donor.objects.all())

    # Donations (Historical)
    print("Creating 300 donations history...")
    donations_to_create = []
    for _ in range(300):
        d = random.choice(donors)
        h = random.choice(hospitals)
        donations_to_create.append(Donation(
            donor=d, hospital=h, 
            donation_date=timezone.now().date() - timedelta(days=random.randint(1, 300)),
            is_verified=random.random() > 0.05 # 95% verified
        ))
    Donation.objects.bulk_create(donations_to_create)

    # Urgent Requests
    print("Creating 65 urgent requests...")
    for i in range(65):
        h = random.choice(hospitals)
        bg = random.choice(BLOOD_GROUPS)
        urgency = random.choices(['normal', 'urgent', 'critical'], weights=[0.4, 0.4, 0.2])[0]
        qty = random.randint(3, 25)
        is_fulfilled = random.random() > 0.6 # 40% fulfilled
        fulfilled_qty = qty if is_fulfilled else random.randint(0, qty-1)
        
        req = UrgentRequest.objects.create(
            hospital=h, blood_group=bg, quantity_needed=qty,
            quantity_fulfilled=fulfilled_qty, 
            deadline=timezone.now() + timedelta(days=random.randint(-10, 5)),
            description=f"Besoin urgent de {qty} poches de sang {bg} pour intervention.",
            urgency=urgency,
            status='fulfilled' if is_fulfilled else 'open'
        )
        
        # Add some responses to open requests
        if req.status == 'open':
            for _ in range(random.randint(0, 5)):
                d = random.choice(donors)
                RequestResponse.objects.create(
                    donor=d, urgent_request=req, status=random.choice(['pending', 'confirmed'])
                )

    # Campaigns
    print("Creating 12 campaigns...")
    for i in range(12):
        h = random.choice(hospitals)
        c = Campaign.objects.create(
            hospital=h, name=f'Collecte de Sang - {h.city} {i}', 
            description='Rejoignez-nous pour cette grande journee de solidarite.',
            date=timezone.now().date() + timedelta(days=random.randint(-5, 30)), 
            location=f'Centre {h.city}', city=h.city
        )
        
        # TimeSlots
        t1 = TimeSlot.objects.create(campaign=c, start_time="09:00", end_time="11:00", capacity=15)
        t2 = TimeSlot.objects.create(campaign=c, start_time="11:00", end_time="13:00", capacity=15)
        
        if c.date >= timezone.now().date():
            # Registrations
            for _ in range(random.randint(2, 10)):
                Registration.objects.create(donor=random.choice(donors), slot=random.choice([t1, t2]), status='confirmed')

    print("\n✅ Seed completed successfully! Massive dataset generated.")

if __name__ == '__main__':
    seed()
