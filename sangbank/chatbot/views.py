"""
BloodConnect -- Chatbot View
Uses OpenRouter free API (google/gemma-3-1b-it:free) with rule-based fallback.
"""
from django.http import JsonResponse
from django.conf import settings
import json
import urllib.request
import urllib.error


# ── Rule-based fallback responses ────────────────────────────────────────────
RULES = [
    (["bonjour", "salut", "hello", "bonsoir"], "Bonjour ! Je suis BloodBot, l'assistant de BloodConnect. Comment puis-je vous aider concernant le don de sang ?"),
    (["groupe sanguin", "blood group", "compatible", "compatibilité"],
     "Voici les compatibilités principales :\n- **O-** : donneur universel (compatible avec tous)\n- **AB+** : receveur universel (reçoit de tous)\n- **O+** → A+, B+, AB+, O+\n- **A+** → A+, AB+\n- **B+** → B+, AB+\nVous pouvez voir votre compatibilité dans votre tableau de bord."),
    (["éligible", "eligible", "quand", "délai", "attente", "prochain don"],
     "Le délai entre deux dons est de **56 jours pour les hommes** et **84 jours pour les femmes**. Vérifiez votre éligibilité dans votre tableau de bord — la section 'Éligibilité' vous indique exactement quand vous pouvez donner."),
    (["urgence", "urgent", "demande", "hôpital a besoin"],
     "Les demandes urgentes des hôpitaux apparaissent dans votre tableau de bord sous 'Urgences Compatibles'. Cliquez sur **Je réponds** pour vous porter volontaire. L'hôpital vous contactera pour confirmer."),
    (["campagne", "collecte", "inscription"],
     "Les campagnes de collecte sont accessibles via le menu **Campagnes**. Vous pouvez vous inscrire à un créneau horaire directement depuis la page de la campagne."),
    (["disponibilité", "disponible", "indisponible", "occupé", "déplacement"],
     "Vous pouvez changer votre statut de disponibilité directement depuis votre tableau de bord — cherchez la section **Changer ma disponibilité**. Les hôpitaux voient ce statut lors de la recherche de donneurs."),
    (["don", "donner", "comment", "processus"],
     "Pour donner votre sang :\n1. Vérifiez votre éligibilité (56j hommes / 84j femmes)\n2. Répondez à une urgence ou inscrivez-vous à une campagne\n3. Rendez-vous à l'hôpital\n4. Le don dure environ 10-15 minutes\n5. Votre certificat sera disponible après vérification."),
    (["certificat", "attestation"],
     "Votre certificat de don est disponible dans **Historique des Dons** une fois que l'hôpital a vérifié votre don. Cliquez sur l'icône document à côté du don vérifié."),
    (["carte", "hôpitaux proches", "clinique", "map"],
     "La carte des hôpitaux proches est intégrée dans votre tableau de bord. Elle affiche les hôpitaux BloodConnect (rouge) et les établissements OpenStreetMap (bleu) autour de votre ville."),
    (["merci", "thank", "super", "parfait", "excellent"],
     "Avec plaisir ! Chaque don peut sauver jusqu'à 3 vies. Merci pour votre engagement !"),
    (["urgence médicale", "accident", "appel", "secours", "samu"],
     "En cas d'urgence médicale, appelez immédiatement le **190 (SAMU)** ou le **197 (Protection Civile)** en Tunisie. Ne tardez pas !"),
]

def rule_based_response(message):
    msg_lower = message.lower()
    for keywords, response in RULES:
        if any(kw in msg_lower for kw in keywords):
            return response
    return None


def chatbot_api(request):
    if request.method != 'POST':
        return JsonResponse({'error': 'Method not allowed'}, status=405)

    try:
        data = json.loads(request.body)
        user_message = data.get('message', '').strip()
    except Exception:
        user_message = request.POST.get('message', '').strip()

    if not user_message:
        return JsonResponse({'response': 'Veuillez saisir un message.'})

    # Build system prompt
    system_prompt = (
        "Tu es BloodBot, l'assistant intelligent de BloodConnect — une plateforme tunisienne de don de sang. "
        "Tu aides les donneurs à comprendre leur éligibilité, les groupes sanguins, les campagnes et les urgences. "
        "Compatibilité sanguine: O- donneur universel, AB+ receveur universel. "
        "Délai entre dons: 56 jours hommes, 84 jours femmes. "
        "Sois chaleureux, encourageant et précis médicalement. "
        "Ne pose jamais de diagnostic médical. "
        "En cas d'urgence médicale, dirige vers le 190 (SAMU Tunisie). "
        "Réponds dans la langue de l'utilisateur (français ou anglais). "
        "Sois concis (max 3 paragraphes)."
    )

    # Add user context if authenticated donor
    if request.user.is_authenticated:
        try:
            donor = request.user.donor
            system_prompt += (
                f" Contexte utilisateur: {request.user.get_full_name()}, "
                f"groupe {donor.blood_group}, {donor.total_donations} dons, "
                f"ville {donor.city}, "
                f"{'éligible' if donor.is_eligible else f'eligible le {donor.next_eligible_date}'}."
            )
        except Exception:
            pass

    # ── Try OpenRouter free API ───────────────────────────────────────────────
    openrouter_key = getattr(settings, 'OPENROUTER_API_KEY', '') or ''
    
    if openrouter_key and openrouter_key.startswith('sk-'):
        try:
            payload = json.dumps({
                "model": "google/gemma-3-1b-it:free",
                "messages": [
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_message}
                ],
                "max_tokens": 512,
                "temperature": 0.7,
            }).encode('utf-8')

            req = urllib.request.Request(
                'https://openrouter.ai/api/v1/chat/completions',
                data=payload,
                headers={
                    'Authorization': f'Bearer {openrouter_key}',
                    'Content-Type': 'application/json',
                    'HTTP-Referer': 'http://127.0.0.1:8001',
                    'X-Title': 'BloodConnect',
                },
                method='POST'
            )
            with urllib.request.urlopen(req, timeout=15) as resp:
                result = json.loads(resp.read().decode('utf-8'))
                ai_response = result['choices'][0]['message']['content']
                return JsonResponse({'response': ai_response})
        except Exception:
            pass  # Fall through to rule-based

    # ── Try NVIDIA API ────────────────────────────────────────────────────────
    nvidia_key = getattr(settings, 'NVIDIA_API_KEY', '') or ''
    nvidia_url = getattr(settings, 'NVIDIA_BASE_URL', '') or ''
    nvidia_model = getattr(settings, 'NVIDIA_MODEL', 'meta/llama-3.1-8b-instruct')

    if nvidia_key and nvidia_url:
        try:
            payload = json.dumps({
                "model": nvidia_model,
                "messages": [
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_message}
                ],
                "max_tokens": 512,
                "temperature": 0.7,
            }).encode('utf-8')

            req = urllib.request.Request(
                f'{nvidia_url.rstrip("/")}/chat/completions',
                data=payload,
                headers={
                    'Authorization': f'Bearer {nvidia_key}',
                    'Content-Type': 'application/json',
                },
                method='POST'
            )
            with urllib.request.urlopen(req, timeout=15) as resp:
                result = json.loads(resp.read().decode('utf-8'))
                ai_response = result['choices'][0]['message']['content']
                return JsonResponse({'response': ai_response})
        except Exception:
            pass  # Fall through to rule-based

    # ── Rule-based fallback (always works, no API needed) ─────────────────────
    response = rule_based_response(user_message)
    if not response:
        response = (
            "Je suis BloodBot ! Je peux vous aider sur :\n"
            "- **Éligibilité** au don de sang\n"
            "- **Compatibilité** des groupes sanguins\n"
            "- **Urgences** et demandes des hôpitaux\n"
            "- **Campagnes** de collecte\n"
            "- **Disponibilité** et profil donneur\n\n"
            "Posez-moi une question plus précise !"
        )
    return JsonResponse({'response': response})
