# 🩸 BloodConnect REST API - Guide Simple

## Qu'est-ce qu'une API REST ?

**API REST** = Interface de Programmation d'Application (Application Programming Interface) qui utilise le protocole HTTP pour permettre à différentes applications de communiquer entre elles.

### Pourquoi utiliser une API REST ?

1. **Séparation Frontend/Backend** : Le site web et l'API peuvent fonctionner indépendamment
2. **Applications mobiles** : Une app mobile peut utiliser la même API que le site web
3. **Intégration** : D'autres systèmes (hôpitaux, laboratoires) peuvent se connecter à notre plateforme
4. **Automatisation** : Scripts et outils peuvent accéder aux données automatiquement

---

## 📋 Structure de l'API BloodConnect

Notre API est organisée en **8 endpoints principaux** :

### 1. **Donors** (Donneurs)
- **URL** : `/api/donors/`
- **Données** : Profils des donneurs, groupe sanguin, éligibilité, historique

### 2. **Hospitals** (Hôpitaux)
- **URL** : `/api/hospitals/`
- **Données** : Profils des hôpitaux, statut de validation, stock de sang

### 3. **Urgent Requests** (Demandes Urgentes)
- **URL** : `/api/urgent-requests/`
- **Données** : Demandes de sang urgentes, niveau d'urgence, statut

### 4. **Donations** (Dons)
- **URL** : `/api/donations/`
- **Données** : Historique des dons, vérifications, certificats

### 5. **Request Responses** (Réponses aux Demandes)
- **URL** : `/api/request-responses/`
- **Données** : Réponses des donneurs aux demandes urgentes

### 6. **Campaigns** (Campagnes)
- **URL** : `/api/campaigns/`
- **Données** : Campagnes de don, dates, lieux, inscriptions

### 7. **Time Slots** (Créneaux Horaires)
- **URL** : `/api/time-slots/`
- **Données** : Créneaux horaires des campagnes, capacité, disponibilité

### 8. **Registrations** (Inscriptions)
- **URL** : `/api/registrations/`
- **Données** : Inscriptions aux campagnes, statut, présence

---

## 🔧 Comment Tester l'API ?

### Méthode 1 : Navigateur Web (Le Plus Simple)

1. **Démarrer le serveur** :
   ```bash
   cd c:\Users\hp\Desktop\DDjango\sangbank
   py manage.py runserver 8001
   ```

2. **Ouvrir dans le navigateur** :
   - Page principale API : http://127.0.0.1:8001/api/
   - Liste des donneurs : http://127.0.0.1:8001/api/donors/
   - Liste des hôpitaux : http://127.0.0.1:8001/api/hospitals/
   - Demandes urgentes : http://127.0.0.1:8001/api/urgent-requests/

3. **Interface Browsable** : Django REST Framework fournit une interface web interactive pour tester l'API directement dans le navigateur.

### Méthode 2 : PowerShell / CMD

```powershell
# Obtenir la liste des donneurs
curl http://127.0.0.1:8001/api/donors/

# Obtenir un donneur spécifique (ID 1)
curl http://127.0.0.1:8001/api/donors/1/

# Filtrer par groupe sanguin
curl "http://127.0.0.1:8001/api/donors/?blood_group=O+"

# Obtenir les demandes critiques
curl http://127.0.0.1:8001/api/urgent-requests/critical/
```

### Méthode 3 : Postman (Outil Professionnel)

1. Télécharger Postman : https://www.postman.com/downloads/
2. Créer une nouvelle requête GET
3. Entrer l'URL : `http://127.0.0.1:8001/api/donors/`
4. Cliquer sur "Send"

---

## 📊 Exemples de Requêtes API

### 1. Obtenir tous les donneurs éligibles
**URL** : `GET /api/donors/eligible/`
```
http://127.0.0.1:8001/api/donors/eligible/
```
**Résultat** : Liste des donneurs qui peuvent donner maintenant (éligibles + disponibles)

### 2. Obtenir les demandes urgentes critiques
**URL** : `GET /api/urgent-requests/critical/`
```
http://127.0.0.1:8001/api/urgent-requests/critical/
```
**Résultat** : Demandes avec urgence "critique" et statut "ouvert"

### 3. Filtrer les donneurs par ville
**URL** : `GET /api/donors/?city=Tunis`
```
http://127.0.0.1:8001/api/donors/?city=Tunis
```
**Résultat** : Tous les donneurs de Tunis

### 4. Obtenir les hôpitaux avec stock critique
**URL** : `GET /api/hospitals/critical_stock/`
```
http://127.0.0.1:8001/api/hospitals/critical_stock/
```
**Résultat** : Hôpitaux validés avec stock de sang critique

### 5. Statistiques des dons
**URL** : `GET /api/donations/statistics/`
```
http://127.0.0.1:8001/api/donations/statistics/
```
**Résultat** : Nombre total de dons, dons vérifiés, répartition par groupe sanguin

### 6. Campagnes à venir
**URL** : `GET /api/campaigns/upcoming/`
```
http://127.0.0.1:8001/api/campaigns/upcoming/
```
**Résultat** : Campagnes actives avec dates futures

---

## 🎯 Filtres Disponibles

### Donneurs (`/api/donors/`)
- `?blood_group=O+` - Filtrer par groupe sanguin
- `?city=Tunis` - Filtrer par ville
- `?availability=available` - Filtrer par disponibilité
- `?search=Ahmed` - Rechercher par nom

### Hôpitaux (`/api/hospitals/`)
- `?city=Sfax` - Filtrer par ville
- `?is_validated=true` - Seulement les hôpitaux validés
- `?stock_status=critical` - Filtrer par statut de stock
- `?search=Hopital` - Rechercher par nom

### Demandes Urgentes (`/api/urgent-requests/`)
- `?blood_group=A+` - Filtrer par groupe sanguin
- `?status=open` - Filtrer par statut
- `?urgency=critical` - Filtrer par niveau d'urgence
- `?hospital__city=Tunis` - Filtrer par ville de l'hôpital

### Dons (`/api/donations/`)
- `?donor__blood_group=O+` - Filtrer par groupe sanguin du donneur
- `?hospital__city=Tunis` - Filtrer par ville de l'hôpital
- `?is_verified=true` - Seulement les dons vérifiés
- `?donation_date=2026-05-01` - Filtrer par date

### Campagnes (`/api/campaigns/`)
- `?city=Tunis` - Filtrer par ville
- `?is_active=true` - Seulement les campagnes actives
- `?date=2026-06-01` - Filtrer par date
- `?search=urgence` - Rechercher dans nom/description

---

## 📱 Format des Données (JSON)

### Exemple : Donneur
```json
{
  "id": 1,
  "full_name": "Ahmed Ben Ali",
  "blood_group": "O+",
  "city": "Tunis",
  "availability": "available",
  "is_eligible": true,
  "total_donations": 5,
  "badge_tier": "Argent",
  "days_until_eligible": 0,
  "next_eligible_date": null
}
```

### Exemple : Demande Urgente
```json
{
  "id": 3,
  "hospital": {
    "id": 2,
    "name": "Hopital Charles Nicolle",
    "city": "Tunis"
  },
  "blood_group": "A+",
  "quantity_needed": 5,
  "quantity_fulfilled": 2,
  "fulfillment_percentage": 40,
  "deadline": "2026-05-20T18:00:00Z",
  "hours_remaining": 48,
  "urgency": "critical",
  "urgency_label": "Critique",
  "status": "open",
  "response_count": 8
}
```

---

## 🔐 Sécurité et Permissions

- **Lecture publique** : Toutes les données sont accessibles en lecture (GET)
- **Modification** : Nécessite une authentification (pour les futures versions)
- **Pagination** : 10 résultats par page par défaut

---

## 📚 Actions Spéciales (Custom Endpoints)

### Donneurs
- `/api/donors/eligible/` - Donneurs éligibles maintenant
- `/api/donors/by_blood_group/` - Grouper par groupe sanguin

### Hôpitaux
- `/api/hospitals/validated/` - Hôpitaux validés uniquement
- `/api/hospitals/critical_stock/` - Stock critique

### Demandes Urgentes
- `/api/urgent-requests/open_requests/` - Demandes ouvertes
- `/api/urgent-requests/critical/` - Demandes critiques
- `/api/urgent-requests/{id}/responses/` - Réponses à une demande

### Dons
- `/api/donations/verified/` - Dons vérifiés
- `/api/donations/statistics/` - Statistiques globales

### Campagnes
- `/api/campaigns/active/` - Campagnes actives
- `/api/campaigns/upcoming/` - Campagnes à venir
- `/api/campaigns/{id}/registrations/` - Inscriptions d'une campagne

### Créneaux Horaires
- `/api/time-slots/available/` - Créneaux avec places disponibles

### Inscriptions
- `/api/registrations/confirmed/` - Inscriptions confirmées
- `/api/registrations/statistics/` - Statistiques d'inscriptions

---

## 🎓 Questions Fréquentes du Professeur

### Q1 : Pourquoi utiliser une API REST dans ce projet ?
**R** : Pour permettre :
- L'accès aux données depuis une future application mobile
- L'intégration avec d'autres systèmes hospitaliers
- La séparation du frontend et du backend
- L'automatisation des rapports et statistiques

### Q2 : Quels sont les fichiers principaux de l'API ?
**R** :
- `sangbank/settings.py` - Configuration REST Framework
- `accounts/serializers.py` - Conversion des modèles Donor/Hospital en JSON
- `donations/serializers.py` - Conversion des modèles UrgentRequest/Donation en JSON
- `campaigns/serializers.py` - Conversion des modèles Campaign/Registration en JSON
- `accounts/api_views.py` - ViewSets pour Donors et Hospitals
- `donations/api_views.py` - ViewSets pour UrgentRequests et Donations
- `campaigns/api_views.py` - ViewSets pour Campaigns et Registrations
- `sangbank/urls.py` - Routes API

### Q3 : Comment les données sont-elles liées ?
**R** :
```
Donor (Donneur)
  ↓
  ├─→ Donation (Don) ←─ Hospital (Hôpital)
  ├─→ RequestResponse (Réponse) ←─ UrgentRequest (Demande) ←─ Hospital
  └─→ Registration (Inscription) ←─ TimeSlot (Créneau) ←─ Campaign (Campagne) ←─ Hospital
```

### Q4 : Quelle est la différence entre Serializer et ViewSet ?
**R** :
- **Serializer** : Convertit les données du modèle Django en JSON (et vice versa)
- **ViewSet** : Gère les requêtes HTTP (GET, POST, etc.) et applique les filtres

### Q5 : Comment tester rapidement l'API ?
**R** : Ouvrir http://127.0.0.1:8001/api/ dans le navigateur après avoir démarré le serveur.

---

## 🚀 Installation et Démarrage

### 1. Installer Django REST Framework
```bash
pip install djangorestframework django-filter
```

### 2. Démarrer le serveur
```bash
cd c:\Users\hp\Desktop\DDjango\sangbank
py manage.py runserver 8001
```

### 3. Accéder à l'API
- Interface principale : http://127.0.0.1:8001/api/
- Documentation interactive : Naviguer dans le navigateur

---

## 📖 Ressources Supplémentaires

- Documentation Django REST Framework : https://www.django-rest-framework.org/
- Tutoriel REST API : https://www.django-rest-framework.org/tutorial/quickstart/
- Format JSON : https://www.json.org/json-fr.html

---

## ✅ Checklist de Démonstration

Pour présenter l'API au professeur :

1. ✅ Démarrer le serveur : `py manage.py runserver 8001`
2. ✅ Ouvrir http://127.0.0.1:8001/api/ dans le navigateur
3. ✅ Montrer la liste des endpoints disponibles
4. ✅ Cliquer sur `/api/donors/` pour voir les donneurs
5. ✅ Montrer les filtres : `?blood_group=O+`
6. ✅ Montrer un endpoint spécial : `/api/donors/eligible/`
7. ✅ Montrer les demandes critiques : `/api/urgent-requests/critical/`
8. ✅ Expliquer la structure JSON d'un objet
9. ✅ Montrer les relations entre les modèles
10. ✅ Expliquer les cas d'usage (app mobile, intégration)

---

**Créé pour BloodConnect - Projet Universitaire 2026**
