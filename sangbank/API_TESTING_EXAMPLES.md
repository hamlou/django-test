# 🧪 BloodConnect API - Exemples de Tests Pratiques

## 🚀 Démarrage Rapide

```bash
cd c:\Users\hp\Desktop\DDjango\sangbank
py manage.py runserver 8001
```

Puis ouvrir : **http://127.0.0.1:8001/api/**

---

## 📋 Tests à Faire Devant le Professeur

### Test 1 : Interface API Principale
**URL** : http://127.0.0.1:8001/api/

**Ce que vous verrez** :
- Liste de tous les endpoints disponibles
- Interface interactive Django REST Framework
- Liens cliquables vers chaque ressource

**À expliquer** :
> "Voici l'interface principale de notre API REST. Elle liste tous les endpoints disponibles : donneurs, hôpitaux, demandes urgentes, dons, campagnes, etc."

---

### Test 2 : Liste des Donneurs
**URL** : http://127.0.0.1:8001/api/donors/

**Ce que vous verrez** :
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
    },
    ...
  ]
}
```

**À expliquer** :
> "Cette requête retourne tous les donneurs avec leurs informations essentielles : groupe sanguin, ville, disponibilité, éligibilité, et nombre de dons."

---

### Test 3 : Détail d'un Donneur
**URL** : http://127.0.0.1:8001/api/donors/1/

**Ce que vous verrez** :
```json
{
  "id": 1,
  "user": {
    "id": 5,
    "username": "ahmed_donor",
    "first_name": "Ahmed",
    "last_name": "Ben Ali",
    "email": "ahmed@example.com"
  },
  "full_name": "Ahmed Ben Ali",
  "blood_group": "O+",
  "sex": "M",
  "date_of_birth": "1995-03-15",
  "city": "Tunis",
  "phone": "+216 20 123 456",
  "availability": "available",
  "availability_display": "Disponible",
  "last_donation_date": "2026-03-20",
  "total_donations": 5,
  "is_eligible": true,
  "days_until_eligible": 0,
  "next_eligible_date": "2026-05-15",
  "badge_tier": "Argent",
  "age": 31
}
```

**À expliquer** :
> "En ajoutant l'ID du donneur, on obtient toutes ses informations détaillées, y compris son éligibilité calculée automatiquement (56 jours pour les hommes, 84 pour les femmes)."

---

### Test 4 : Filtrer les Donneurs par Groupe Sanguin
**URL** : http://127.0.0.1:8001/api/donors/?blood_group=O+

**À expliquer** :
> "On peut filtrer les donneurs par groupe sanguin. Ici, on obtient uniquement les donneurs O+. C'est utile pour trouver rapidement des donneurs compatibles."

---

### Test 5 : Filtrer les Donneurs par Ville
**URL** : http://127.0.0.1:8001/api/donors/?city=Tunis

**À expliquer** :
> "On peut aussi filtrer par ville pour trouver des donneurs proches géographiquement. Cela respecte notre fonctionnalité de proximité."

---

### Test 6 : Donneurs Éligibles (Endpoint Spécial)
**URL** : http://127.0.0.1:8001/api/donors/eligible/

**Ce que vous verrez** :
```json
[
  {
    "id": 1,
    "full_name": "Ahmed Ben Ali",
    "blood_group": "O+",
    "city": "Tunis",
    "availability": "available",
    "is_eligible": true,
    "total_donations": 5,
    "badge_tier": "Argent"
  },
  ...
]
```

**À expliquer** :
> "Cet endpoint spécial retourne uniquement les donneurs qui peuvent donner maintenant : disponibles ET éligibles (respectant le délai de 56/84 jours). C'est très utile pour le matching intelligent."

---

### Test 7 : Liste des Hôpitaux
**URL** : http://127.0.0.1:8001/api/hospitals/

**Ce que vous verrez** :
```json
{
  "count": 8,
  "results": [
    {
      "id": 1,
      "name": "Hopital Charles Nicolle",
      "city": "Tunis",
      "phone": "+216 71 123 456",
      "is_validated": true,
      "stock_status": "critical",
      "stock_display": "Stock Critique"
    },
    ...
  ]
}
```

**À expliquer** :
> "Liste des hôpitaux avec leur statut de validation et leur niveau de stock de sang (stable, bas, critique)."

---

### Test 8 : Hôpitaux avec Stock Critique
**URL** : http://127.0.0.1:8001/api/hospitals/critical_stock/

**À expliquer** :
> "Endpoint spécial qui retourne uniquement les hôpitaux validés avec un stock de sang critique. Permet de prioriser les demandes urgentes."

---

### Test 9 : Demandes Urgentes
**URL** : http://127.0.0.1:8001/api/urgent-requests/

**Ce que vous verrez** :
```json
{
  "count": 12,
  "results": [
    {
      "id": 3,
      "hospital_name": "Hopital Charles Nicolle",
      "hospital_city": "Tunis",
      "blood_group": "A+",
      "quantity_needed": 5,
      "fulfillment_percentage": 40,
      "deadline": "2026-05-20T18:00:00Z",
      "status": "open",
      "urgency": "critical",
      "urgency_label": "Critique"
    },
    ...
  ]
}
```

**À expliquer** :
> "Liste des demandes urgentes avec 3 niveaux d'urgence (normal, urgent, critique). Le pourcentage de satisfaction est calculé automatiquement."

---

### Test 10 : Demandes Critiques Uniquement
**URL** : http://127.0.0.1:8001/api/urgent-requests/critical/

**À expliquer** :
> "Filtre automatique pour obtenir uniquement les demandes avec urgence 'critique' et statut 'ouvert'. Priorité maximale."

---

### Test 11 : Détail d'une Demande Urgente
**URL** : http://127.0.0.1:8001/api/urgent-requests/3/

**Ce que vous verrez** :
```json
{
  "id": 3,
  "hospital": {
    "id": 1,
    "name": "Hopital Charles Nicolle",
    "city": "Tunis",
    "phone": "+216 71 123 456",
    "is_validated": true,
    "stock_status": "critical"
  },
  "blood_group": "A+",
  "quantity_needed": 5,
  "quantity_fulfilled": 2,
  "fulfillment_percentage": 40,
  "deadline": "2026-05-20T18:00:00Z",
  "hours_remaining": 48,
  "description": "Accident de la route, besoin urgent de sang A+",
  "status": "open",
  "urgency": "critical",
  "urgency_label": "Critique",
  "response_count": 8
}
```

**À expliquer** :
> "Détails complets d'une demande urgente, incluant l'hôpital, le temps restant en heures, et le nombre de réponses reçues."

---

### Test 12 : Réponses à une Demande
**URL** : http://127.0.0.1:8001/api/urgent-requests/3/responses/

**Ce que vous verrez** :
```json
[
  {
    "id": 15,
    "donor_name": "Ahmed Ben Ali",
    "donor_blood_group": "A+",
    "donor_phone": "+216 20 123 456",
    "status": "confirmed",
    "responded_at": "2026-05-18T10:30:00Z"
  },
  ...
]
```

**À expliquer** :
> "Endpoint spécial qui montre tous les donneurs qui ont répondu à cette demande urgente, avec leur statut (en attente, confirmé, annulé)."

---

### Test 13 : Historique des Dons
**URL** : http://127.0.0.1:8001/api/donations/

**Ce que vous verrez** :
```json
{
  "count": 45,
  "results": [
    {
      "id": 20,
      "donor_name": "Ahmed Ben Ali",
      "hospital_name": "Hopital Charles Nicolle",
      "donation_date": "2026-03-20",
      "is_verified": true,
      "created_at": "2026-03-20T14:30:00Z"
    },
    ...
  ]
}
```

**À expliquer** :
> "Historique complet de tous les dons effectués, avec statut de vérification. Permet de générer des rapports et certificats."

---

### Test 14 : Statistiques des Dons
**URL** : http://127.0.0.1:8001/api/donations/statistics/

**Ce que vous verrez** :
```json
{
  "total_donations": 45,
  "verified_donations": 42,
  "by_blood_group": {
    "O+": 15,
    "A+": 12,
    "B+": 8,
    "AB+": 4,
    "O-": 2,
    "A-": 1
  }
}
```

**À expliquer** :
> "Endpoint spécial qui calcule automatiquement les statistiques : total des dons, dons vérifiés, et répartition par groupe sanguin."

---

### Test 15 : Campagnes de Don
**URL** : http://127.0.0.1:8001/api/campaigns/

**Ce que vous verrez** :
```json
{
  "count": 6,
  "results": [
    {
      "id": 2,
      "hospital_name": "Hopital Habib Thameur",
      "name": "Journee Mondiale du Donneur",
      "date": "2026-06-14",
      "location": "Centre Culturel de Tunis",
      "city": "Tunis",
      "is_active": true,
      "total_registrations": 35
    },
    ...
  ]
}
```

**À expliquer** :
> "Liste des campagnes de don organisées par les hôpitaux, avec le nombre d'inscriptions pour chaque campagne."

---

### Test 16 : Campagnes à Venir
**URL** : http://127.0.0.1:8001/api/campaigns/upcoming/

**À expliquer** :
> "Filtre automatique pour obtenir uniquement les campagnes actives avec des dates futures. Utile pour afficher les prochains événements."

---

### Test 17 : Détail d'une Campagne avec Créneaux
**URL** : http://127.0.0.1:8001/api/campaigns/2/

**Ce que vous verrez** :
```json
{
  "id": 2,
  "hospital": {
    "id": 2,
    "name": "Hopital Habib Thameur",
    "city": "Tunis"
  },
  "name": "Journee Mondiale du Donneur",
  "description": "Grande campagne de sensibilisation...",
  "date": "2026-06-14",
  "location": "Centre Culturel de Tunis",
  "city": "Tunis",
  "target_blood_groups": ["O+", "A+", "B+"],
  "is_active": true,
  "slots": [
    {
      "id": 5,
      "start_time": "09:00:00",
      "end_time": "11:00:00",
      "capacity": 20,
      "available_spots": 8,
      "is_full": false,
      "registration_count": 12
    },
    ...
  ],
  "total_registrations": 35
}
```

**À expliquer** :
> "Détails complets d'une campagne incluant tous les créneaux horaires avec leur capacité et places disponibles."

---

### Test 18 : Inscriptions à une Campagne
**URL** : http://127.0.0.1:8001/api/campaigns/2/registrations/

**Ce que vous verrez** :
```json
[
  {
    "id": 42,
    "donor_name": "Ahmed Ben Ali",
    "campaign_name": "Journee Mondiale du Donneur",
    "campaign_date": "2026-06-14",
    "time_slot": "09:00 - 11:00",
    "status": "confirmed",
    "attended": null,
    "registered_at": "2026-05-10T15:20:00Z"
  },
  ...
]
```

**À expliquer** :
> "Liste de toutes les inscriptions pour cette campagne, avec le statut (en attente, confirmé, annulé) et la présence."

---

### Test 19 : Statistiques des Inscriptions
**URL** : http://127.0.0.1:8001/api/registrations/statistics/

**Ce que vous verrez** :
```json
{
  "total_registrations": 120,
  "by_status": {
    "pending": 25,
    "confirmed": 80,
    "cancelled": 15
  },
  "attended": 65
}
```

**À expliquer** :
> "Statistiques globales des inscriptions aux campagnes : total, répartition par statut, et nombre de présents."

---

### Test 20 : Recherche Multi-Critères
**URL** : http://127.0.0.1:8001/api/donors/?blood_group=O+&city=Tunis&availability=available

**À expliquer** :
> "On peut combiner plusieurs filtres : ici, on cherche des donneurs O+, à Tunis, et disponibles. C'est la base du matching intelligent."

---

## 🎯 Scénario de Démonstration Complet

### Scénario : "Trouver un donneur pour une urgence"

1. **Voir les demandes critiques** :
   http://127.0.0.1:8001/api/urgent-requests/critical/
   
2. **Choisir une demande (ex: A+ à Tunis)** :
   http://127.0.0.1:8001/api/urgent-requests/3/
   
3. **Trouver des donneurs compatibles** :
   http://127.0.0.1:8001/api/donors/?blood_group=A+&city=Tunis&availability=available
   
4. **Vérifier l'éligibilité** :
   http://127.0.0.1:8001/api/donors/eligible/
   
5. **Voir les réponses reçues** :
   http://127.0.0.1:8001/api/urgent-requests/3/responses/

**À expliquer** :
> "Voici comment l'API permet de gérer une urgence de bout en bout : identifier la demande critique, trouver les donneurs compatibles et disponibles, et suivre les réponses."

---

## 💡 Points Clés à Mentionner

1. **Pagination** : Les résultats sont paginés (10 par page)
2. **Filtres** : Chaque endpoint supporte plusieurs filtres
3. **Relations** : Les données sont liées (donneur → don → hôpital)
4. **Calculs automatiques** : Éligibilité, pourcentages, statistiques
5. **Endpoints spéciaux** : Actions personnalisées (eligible, critical, statistics)
6. **Format JSON** : Standard universel pour les APIs
7. **Interface browsable** : Testable directement dans le navigateur
8. **Sécurité** : Lecture publique, écriture authentifiée (future)

---

## 🔧 Commandes PowerShell (Alternative)

```powershell
# Test 1 : Liste des donneurs
curl http://127.0.0.1:8001/api/donors/

# Test 2 : Donneurs éligibles
curl http://127.0.0.1:8001/api/donors/eligible/

# Test 3 : Demandes critiques
curl http://127.0.0.1:8001/api/urgent-requests/critical/

# Test 4 : Statistiques des dons
curl http://127.0.0.1:8001/api/donations/statistics/

# Test 5 : Campagnes à venir
curl http://127.0.0.1:8001/api/campaigns/upcoming/
```

---

## ✅ Checklist de Tests

- [ ] Interface principale API : http://127.0.0.1:8001/api/
- [ ] Liste des donneurs
- [ ] Détail d'un donneur
- [ ] Donneurs éligibles
- [ ] Filtrer par groupe sanguin
- [ ] Liste des hôpitaux
- [ ] Hôpitaux avec stock critique
- [ ] Demandes urgentes
- [ ] Demandes critiques
- [ ] Réponses à une demande
- [ ] Historique des dons
- [ ] Statistiques des dons
- [ ] Campagnes de don
- [ ] Campagnes à venir
- [ ] Détail d'une campagne
- [ ] Inscriptions à une campagne
- [ ] Statistiques des inscriptions
- [ ] Recherche multi-critères

---

**Temps estimé de démonstration : 10-15 minutes**

**Créé pour BloodConnect - Projet Universitaire 2026**
