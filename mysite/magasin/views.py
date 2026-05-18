from django.shortcuts import render, redirect, get_object_or_404
from .models import Produit, Categorie, Fournisseur
from .forms import ProduitForm, FournisseurForm, CommandeForm, UserRegistrationForm, CommandeLigneFormSet
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib.auth import login, authenticate
from django.contrib import messages
from django.db.models import Q, Count, Sum
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.conf import settings
import json
import resend
import stripe
from openai import OpenAI
from .models import Produit, Categorie, Fournisseur, Commande, CommandeLigne, Livreur
from django.core.signing import TimestampSigner, BadSignature, SignatureExpired
from django.urls import reverse

# Configure Stripe
stripe.api_key = settings.STRIPE_SECRET_KEY

# Configure Resend API Key
resend.api_key = "re_KBkrf6C6_3M2CYDLp9xsieFHniivTBWkr"

# Configure NVIDIA API Key
nvidia_client = OpenAI(
    base_url="https://integrate.api.nvidia.com/v1",
    api_key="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"
)

def index(request):
    category_id = request.GET.get('category')
    search_query = request.GET.get('q', '')
    
    products = Produit.objects.all()
    
    if category_id:
        products = products.filter(categorie_id=category_id)
        
    if search_query:
        products = products.filter(
            Q(libelle__icontains=search_query) | 
            Q(description__icontains=search_query)
        )
        
    categories = Categorie.objects.all()
    context = {
        'products': products,
        'categories': categories,
        'active_category': int(category_id) if category_id and category_id.isdigit() else None,
        'search_query': search_query
    }
    return render(request, 'magasin/mesProduits.html', context)

@login_required
@user_passes_test(lambda u: u.is_staff, login_url='index')
def nouveau_produit(request):
    if request.method == "POST":
        form = ProduitForm(request.POST, request.FILES)
        if form.is_valid():
            form.save()
            return redirect('index')
    else:
        form = ProduitForm()
    return render(request, 'magasin/majProduits.html', {'form': form})

def vitrine(request):
    search_query = request.GET.get('q', '')
    list_produits = Produit.objects.all()
    
    if search_query:
        list_produits = list_produits.filter(
            Q(libelle__icontains=search_query) | 
            Q(description__icontains=search_query)
        )
        
    return render(request, 'magasin/vitrine.html', {
        'list': list_produits,
        'search_query': search_query
    })

@login_required
@user_passes_test(lambda u: u.is_staff, login_url='index')
def nouveauFournisseur(request):
    if request.method == "POST":
        form = FournisseurForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('nouveauFour')
    else:
        form = FournisseurForm()
    
    fournisseurs_list = Fournisseur.objects.all()
    return render(request, 'magasin/fournisseur.html', {'form': form, 'fournisseurs': fournisseurs_list})

@login_required
def commande(request):
    if request.method == "POST":
        form = CommandeForm(request.POST)
        if form.is_valid():
            commande = form.save(commit=False)
            commande.client = request.user
            if not request.user.is_staff:
                commande.etat = 'soumise'
            commande.save()
            
            formset = CommandeLigneFormSet(request.POST, instance=commande)
            if formset.is_valid():
                formset.save()
                messages.success(request, "Commande enregistrée avec succès!")
                return redirect('index')
            else:
                # Si le formset n'est pas valide, on doit supprimer la commande or handle error
                commande.delete()
                messages.error(request, "Erreur dans les lignes de commande.")
    else:
        form = CommandeForm()
        formset = CommandeLigneFormSet()
        
    return render(request, 'magasin/commande.html', {'form': form, 'formset': formset})

def register(request):
    if request.method == 'POST':
        form = UserRegistrationForm(request.POST)
        if form.is_valid():
            user = form.save()
            username = form.cleaned_data.get('username')
            messages.success(request, f'Bienvenue {username} ! Votre compte a été créé avec succès.')
            login(request, user)
            
            # Send Welcome Email via Resend
            try:
                user_email = form.cleaned_data.get('email')
                if user_email:
                    signer = TimestampSigner()
                    token = signer.sign(username)
                    verification_url = request.build_absolute_uri(reverse('verify_email', args=[token]))
                    
                    email_html = f"""
                    <!DOCTYPE html>
                    <html>
                    <head>
                        <meta charset="utf-8">
                        <style>
                            @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;600;700&display=swap');
                            body {{ font-family: 'Inter', sans-serif; background-color: #f8fafc; margin: 0; padding: 0; }}
                            .container {{ max-width: 600px; margin: 40px auto; background: white; border-radius: 16px; overflow: hidden; box-shadow: 0 4px 6px rgba(0,0,0,0.05); }}
                            .header {{ background: linear-gradient(135deg, #1e1b4b 0%, #4338ca 100%); padding: 40px 20px; text-align: center; color: white; }}
                            .header h1 {{ margin: 0; font-size: 28px; font-weight: 700; }}
                            .content {{ padding: 40px 30px; color: #334155; line-height: 1.6; text-align: center; }}
                            .content h2 {{ color: #0f172a; margin-top: 0; }}
                            .btn {{ display: inline-block; background: #4f46e5; color: white !important; text-decoration: none; padding: 14px 32px; border-radius: 8px; font-weight: 600; margin: 24px 0; }}
                            .footer {{ background: #f1f5f9; padding: 20px; text-align: center; color: #64748b; font-size: 12px; }}
                        </style>
                    </head>
                    <body>
                        <div class="container">
                            <div class="header">
                                <h1>Bienvenue sur Magasin</h1>
                            </div>
                            <div class="content">
                                <h2>Bonjour {username},</h2>
                                <p>Nous sommes ravis de vous compter parmi nous ! Pour profiter de toutes les fonctionnalités et sécuriser votre compte, veuillez vérifier votre adresse email en cliquant sur le bouton ci-dessous.</p>
                                <a href="{verification_url}" class="btn">Vérifier mon email</a>
                                <p style="font-size: 14px; color: #64748b; margin-top: 20px;">Si le bouton ne fonctionne pas, copiez et collez ce lien dans votre navigateur :<br><a href="{verification_url}" style="color: #4f46e5; word-break: break-all;">{verification_url}</a></p>
                            </div>
                            <div class="footer">
                                &copy; 2026 Magasin ERP. Tous droits réservés.
                            </div>
                        </div>
                    </body>
                    </html>
                    """
                    
                    # Note: onboarding@resend.dev only works for the email you signed up with in Resend unless you verify a domain.
                    params = {
                        "from": "onboarding@resend.dev",
                        "to": [user_email],
                        "subject": "Bienvenue sur Magasin ERP",
                        "html": email_html
                    }
                    
                    email = resend.Emails.send(params)
                    print(f"Email sent successfully: {email}")
            except Exception as e:
                print(f"CRITICAL ERROR sending email: {e}")
                # Log specifically for Resend potential issues
                if "403" in str(e):
                    print("Hint: Resend testing mode only allows sending to your own email address.")
                
            return redirect('accueil')
        else:
            messages.error(request, "Veuillez corriger les erreurs ci-dessous.")
    else:
        form = UserRegistrationForm()
    return render(request, 'registration/register.html', {'form': form})

@login_required
@user_passes_test(lambda u: u.is_staff, login_url='index')
def dashboard(request):
    total_products = Produit.objects.count()
    total_orders = Commande.objects.count()
    total_revenue = Commande.objects.aggregate(Sum('totalCde'))['totalCde__sum'] or 0
    
    # Stock par catégorie (pour Chart.js)
    categories = Categorie.objects.annotate(total_stock=Sum('produit__stock'))
    cat_names = [c.name for c in categories]
    cat_stocks = [c.total_stock or 0 for c in categories]
    
    # Commandes par état
    etats_counts = Commande.objects.values('etat').annotate(count=Count('id'))
    etats_labels = [e['etat'] for e in etats_counts]
    etats_data = [e['count'] for e in etats_counts]
    
    # CRM: Paniers en attente
    active_carts = Commande.objects.filter(etat__in=['en_attente', 'soumise']).prefetch_related('lignes__produit__categorie', 'client')
    cart_users = []
    cart_categories_raw = {}
    
    for cart in active_carts:
        if cart.client:
            cart_users.append({'user': cart.client.username, 'total': cart.totalCde, 'date': cart.dateCde})
        for ligne in cart.lignes.all():
            cat_name = ligne.produit.categorie.name if ligne.produit.categorie else 'Inconnue'
            cart_categories_raw[cat_name] = cart_categories_raw.get(cat_name, 0) + ligne.quantite
            
    cart_cat_names = list(cart_categories_raw.keys())
    cart_cat_counts = list(cart_categories_raw.values())
    
    context = {
        'total_products': total_products,
        'total_orders': total_orders,
        'total_revenue': total_revenue,
        'cat_names': json.dumps(cat_names),
        'cat_stocks': json.dumps(cat_stocks),
        'etats_labels': json.dumps(etats_labels),
        'etats_data': json.dumps(etats_data),
        'cart_users': cart_users,
        'cart_cat_names': json.dumps(cart_cat_names),
        'cart_cat_counts': json.dumps(cart_cat_counts),
    }
    return render(request, 'magasin/dashboard.html', context)

@login_required
@user_passes_test(lambda u: u.is_staff)
def api_crm_data(request):
    total_products = Produit.objects.count()
    total_orders = Commande.objects.count()
    total_revenue = Commande.objects.aggregate(Sum('totalCde'))['totalCde__sum'] or 0
    
    categories = Categorie.objects.annotate(total_stock=Sum('produit__stock'))
    cat_names = [c.name for c in categories]
    cat_stocks = [c.total_stock or 0 for c in categories]
    
    etats_counts = Commande.objects.values('etat').annotate(count=Count('id'))
    etats_labels = [e['etat'] for e in etats_counts]
    etats_data = [e['count'] for e in etats_counts]
    
    active_carts = Commande.objects.filter(etat__in=['en_attente', 'soumise']).prefetch_related('lignes__produit__categorie', 'client')
    cart_users = []
    cart_categories_raw = {}
    
    for cart in active_carts:
        if cart.client:
            cart_users.append({
                'id': cart.id,
                'user': cart.client.username, 
                'total': float(cart.totalCde), 
                'date': cart.dateCde.strftime("%Y-%m-%d") if cart.dateCde else "",
                'telephone': cart.telephone or "N/A",
                'etat': cart.etat,
                'items': [f"{l.quantite}x {l.produit.libelle}" for l in cart.lignes.all()]
            })
        for ligne in cart.lignes.all():
            cat_name = ligne.produit.categorie.name if ligne.produit.categorie else 'Inconnue'
            cart_categories_raw[cat_name] = cart_categories_raw.get(cat_name, 0) + ligne.quantite
            
    cart_cat_names = list(cart_categories_raw.keys())
    cart_cat_counts = list(cart_categories_raw.values())
    
    # Calculate Average Cart Value
    avg_cart_value = sum([c['total'] for c in cart_users]) / len(cart_users) if cart_users else 0
    
    # Include Deliverers
    livreurs = Livreur.objects.all()
    livreurs_data = [{
        'id': l.id,
        'nom': l.nom,
        'telephone': l.telephone,
        'vehicule': l.vehicule,
        'etat': l.etat
    } for l in livreurs]
    
    # Low Stock Alerts
    low_stock_products = Produit.objects.filter(stock__lt=5).order_by('stock')[:10]
    low_stock_data = [{'libelle': p.libelle, 'stock': p.stock} for p in low_stock_products]

    # Full Inventory
    all_products = Produit.objects.all().order_by('libelle')
    inventory_data = [{
        'id': p.id,
        'libelle': p.libelle,
        'stock': p.stock,
        'categorie': p.categorie.name if p.categorie else "N/A"
    } for p in all_products]

    return JsonResponse({
        'total_products': total_products,
        'total_orders': total_orders,
        'total_revenue': float(total_revenue),
        'avg_cart_value': round(avg_cart_value, 2),
        'cat_names': cat_names,
        'cat_stocks': cat_stocks,
        'etats_labels': etats_labels,
        'etats_data': etats_data,
        'cart_users': cart_users,
        'cart_cat_names': cart_cat_names,
        'cart_cat_counts': cart_cat_counts,
        'livreurs': livreurs_data,
        'low_stock': low_stock_data,
        'inventory': inventory_data,
    })

def verify_email(request, token):
    signer = TimestampSigner()
    try:
        username = signer.unsign(token, max_age=86400) # 1 day validity
        from django.contrib.auth.models import User
        user = User.objects.get(username=username)
        # Note: we use is_active=True here or set a custom profile field. 
        # For simplicity we just show a success message.
        messages.success(request, f'Félicitations {username}, votre email a été vérifié avec succès !')
        return redirect('index')
    except (SignatureExpired, BadSignature):
        messages.error(request, 'Le lien de vérification est invalide ou a expiré.')
        return redirect('accueil')


@login_required
def api_generate_description(request):
    if request.method == 'POST':
        try:
            data = json.loads(request.body)
            libelle = data.get('libelle', '')
            categorie = data.get('categorie', '')
            
            if not libelle:
                return JsonResponse({'error': 'Titre du produit requis'}, status=400)
                
            prompt = f"Tu es un expert en marketing francophone. Écris une courte description très attrayante (2 phrases maximum) pour un produit nommé '{libelle}' dans la catégorie '{categorie}'. Ne retourne que la description, sans introduction."
            
            completion = nvidia_client.chat.completions.create(
                model="meta/llama3-8b-instruct",
                messages=[{"role": "user", "content": prompt}],
                temperature=0.7,
                top_p=1,
                max_tokens=100,
            )
            
            desc = completion.choices[0].message.content.strip()
            
            return JsonResponse({'description': desc})
            
        except Exception as e:
            return JsonResponse({'error': str(e)}, status=500)
            
    return JsonResponse({'error': 'Méthode non autorisée'}, status=405)

def support_ticket(request):
    if request.method == 'POST':
        sujet = request.POST.get('sujet')
        message = request.POST.get('message')
        email = request.POST.get('email')
        
        if sujet and message and email:
            try:
                resend.Emails.send({
                    "from": "support@resend.dev",
                    "to": "onboarding@resend.dev", # Dev mode requires verified domains, change in production
                    "subject": f"Nouveau Ticket Support: {sujet}",
                    "html": f"<h3>Nouveau Ticket</h3><p><strong>De:</strong> {email}</p><p><strong>Message:</strong><br>{message}</p>"
                })
                messages.success(request, 'Votre ticket a été envoyé avec succès. Notre équipe vous répondra bientôt.')
            except Exception as e:
                messages.error(request, f"Erreur lors de l'envoi du ticket: {e}")
                
            return redirect('index')
            
    return render(request, 'magasin/ticket.html')

@login_required
def ajouter_panier(request, produit_id):
    # Admins manage products — they do not shop
    if request.user.is_staff:
        messages.info(request, "Les administrateurs ne peuvent pas utiliser le panier.")
        return redirect('dashboard')

    produit = get_object_or_404(Produit, id=produit_id)
    commande, created = Commande.objects.get_or_create(
        client=request.user,
        etat='en_attente',
        defaults={'totalCde': 0}
    )

    ligne, created_ligne = CommandeLigne.objects.get_or_create(
        commande=commande,
        produit=produit,
        defaults={'quantite': 1, 'sous_total': produit.prix}
    )

    if not created_ligne:
        ligne.quantite += 1
        ligne.save()

    messages.success(request, f"{produit.libelle} a été ajouté à votre panier 🛒.")
    return redirect(request.META.get('HTTP_REFERER', 'index'))

@login_required
def api_chat(request):
    if request.method == 'POST':
        try:
            data = json.loads(request.body)
            user_message = data.get('message', '')
            
            if not user_message:
                return JsonResponse({'error': 'Message requis'}, status=400)

            # Build category context with clickable URLs
            categories = Categorie.objects.all()
            base_url = request.build_absolute_uri('/magasin/')
            category_lines = []
            for cat in categories:
                url = f"{base_url}?category={cat.id}"
                category_lines.append(f"- {cat.name} → [{cat.name}]({url})")
            
            category_context = "\n".join(category_lines)
            
            system_prompt = f"""Tu es l'assistant IA de 'Magasin ERP'. Tu aides les clients à trouver des produits et à naviguer dans la boutique.
Tu réponds toujours en français, de façon concise, professionnelle et chaleureuse.

IMPORTANT — Liens de catégories disponibles (utilise-les DIRECTEMENT en format Markdown cliquable quand l'utilisateur demande une catégorie):
{category_context}

Quand l'utilisateur mentionne une catégorie (ex: "meuble", "vêtements", "electroménager", etc.), tu DOIS inclure le lien Markdown cliquable dans ta réponse, comme ceci:
👉 Consultez notre rayon **Meuble** ici : [Voir les Meubles](http://127.0.0.1:8000/magasin/?category=ID)

Ne retourne que du texte Markdown valide. N'explique jamais que tu es une IA."""

            completion = nvidia_client.chat.completions.create(
                model="meta/llama-3.1-8b-instruct",
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_message}
                ],
                temperature=0.5,
                max_tokens=300,
            )
            
            response_text = completion.choices[0].message.content.strip()
            
            return JsonResponse({'response': response_text})
            
        except Exception as e:
            return JsonResponse({'error': str(e)}, status=500)
            
    return JsonResponse({'error': 'Méthode non autorisée'}, status=405)

def api_google_login(request):
    if request.method == 'POST':
        try:
            data = json.loads(request.body)
            email = data.get('email')
            display_name = data.get('display_name', '')

            if not email:
                return JsonResponse({'error': 'Email requis'}, status=400)

            from django.contrib.auth.models import User
            # username must be ≤150 chars; email can be long, truncate safely
            username = email[:150]
            user, created = User.objects.get_or_create(
                username=username,
                defaults={'email': email}
            )

            if created:
                user.set_unusable_password()
                if display_name:
                    parts = display_name.split(' ', 1)
                    user.first_name = parts[0][:30]
                    if len(parts) > 1:
                        user.last_name = parts[1][:150]
                user.save()
            elif user.email != email:
                # Keep email synced for existing users
                user.email = email
                user.save(update_fields=['email'])

            # Must specify backend when user was not authenticated via authenticate()
            login(request, user,
                  backend='django.contrib.auth.backends.ModelBackend')

            return JsonResponse({'status': 'success', 'redirect': '/'})

        except Exception as e:
            return JsonResponse({'error': str(e)}, status=500)

    return JsonResponse({'error': 'Méthode non autorisée'}, status=405)


# ─────────────────────────────────────────────────────────
#  STRIPE PAYMENT VIEWS
# ─────────────────────────────────────────────────────────

@login_required
def mon_panier(request):
    """Display the user's current cart with a Stripe 'Pay Now' button."""
    if request.user.is_staff:
        messages.info(request, "Les administrateurs n'ont pas de panier client.")
        return redirect('dashboard')

    commande = Commande.objects.filter(
        client=request.user, etat='en_attente'
    ).prefetch_related('lignes__produit').first()

    lignes = commande.lignes.all() if commande else []
    total_tnd = commande.totalCde if commande else 0
    rate = getattr(settings, 'TND_TO_EUR_RATE', 0.30)
    total_eur = round(float(total_tnd) * rate, 2)

    return render(request, 'magasin/panier.html', {
        'commande': commande,
        'lignes': lignes,
        'total_tnd': total_tnd,
        'total_eur': total_eur,
        'stripe_public_key': settings.STRIPE_PUBLIC_KEY,
    })


@login_required
def supprimer_ligne_panier(request, ligne_id):
    """Remove a single line from the cart."""
    if request.user.is_staff:
        return redirect('dashboard')
    ligne = get_object_or_404(CommandeLigne, id=ligne_id, commande__client=request.user)
    commande = ligne.commande
    ligne.delete()
    commande.recalculate_total()
    messages.success(request, "Article retiré du panier.")
    return redirect('mon_panier')


@login_required
def create_checkout_session(request):
    """
    Create a Stripe Checkout Session from the user's cart total.
    Stripe does NOT support TND, so we convert to EUR at the configured rate.
    The actual amount charged = totalCde (TND) * TND_TO_EUR_RATE, in cents.
    """
    if request.user.is_staff:
        return JsonResponse({'error': 'Les administrateurs ne peuvent pas effectuer de paiement.'}, status=403)
    if request.method != 'POST':
        return JsonResponse({'error': 'Méthode non autorisée'}, status=405)

    commande = Commande.objects.filter(
        client=request.user, etat='en_attente'
    ).prefetch_related('lignes__produit').first()

    if not commande or commande.totalCde <= 0:
        return JsonResponse({'error': 'Panier vide ou introuvable'}, status=400)

    # Convert TND → EUR, then to cents (Stripe works in smallest currency unit)
    rate = getattr(settings, 'TND_TO_EUR_RATE', 0.30)
    total_eur_cents = int(float(commande.totalCde) * rate * 100)

    if total_eur_cents < 50:   # Stripe minimum is €0.50
        total_eur_cents = 50

    # Build one line-item per product so the Stripe receipt is detailed
    line_items = []
    for ligne in commande.lignes.all():
        unit_eur_cents = max(int(float(ligne.produit.prix) * rate * 100), 1)
        line_items.append({
            'price_data': {
                'currency': settings.STRIPE_CURRENCY,
                'unit_amount': unit_eur_cents,
                'product_data': {
                    'name': ligne.produit.libelle,
                    'description': f"{ligne.produit.prix} TND / unité",
                },
            },
            'quantity': ligne.quantite,
        })

    success_url = request.build_absolute_uri(
        reverse('payment_success') + f'?order_id={commande.id}'
    )
    cancel_url = request.build_absolute_uri(reverse('payment_cancel'))

    try:
        session = stripe.checkout.Session.create(
            payment_method_types=['card'],
            line_items=line_items,
            mode='payment',
            success_url=success_url,
            cancel_url=cancel_url,
            customer_email=request.user.email or None,
            metadata={
                'order_id': str(commande.id),
                'user_id': str(request.user.id),
                'total_tnd': str(commande.totalCde),
            },
        )
        return JsonResponse({'checkout_url': session.url})
    except stripe.StripeError as e:
        return JsonResponse({'error': str(e)}, status=500)


def payment_success(request):
    """
    Stripe redirects here after a successful payment.
    Marks the order as 'confirmee' and shows a success page.
    """
    order_id = request.GET.get('order_id')
    commande = None
    if order_id:
        try:
            commande = Commande.objects.get(id=order_id)
            if commande.etat == 'en_attente':
                commande.etat = 'confirmee'
                commande.save(update_fields=['etat'])
        except Commande.DoesNotExist:
            pass

    return render(request, 'magasin/payment_success.html', {'commande': commande})


def payment_cancel(request):
    """Stripe redirects here when the user clicks 'Back' on the Checkout page."""
    messages.warning(request, "Paiement annulé. Votre panier est toujours disponible.")
    return render(request, 'magasin/payment_cancel.html')

@login_required
def soumettre_commande(request):
    """Marks the current 'en_attente' cart as 'soumise' (awaiting admin approval)."""
    if request.user.is_staff:
        return redirect('dashboard')
        
    commande = Commande.objects.filter(client=request.user, etat='en_attente').first()
    if not commande or not commande.lignes.exists():
        messages.error(request, "Votre panier est vide.")
        return redirect('mon_panier')
    
    if request.method == 'POST':
        phone = request.POST.get('telephone')
        if not phone:
            messages.error(request, "Veuillez fournir un numéro de téléphone pour que nous puissions vous contacter.")
            return redirect('mon_panier')
            
        commande.telephone = phone
        commande.etat = 'soumise'
        commande.save()
        messages.success(request, "Votre commande a été soumise avec succès et est en attente de validation par un administrateur.")
        return redirect('mon_panier')
    
    return redirect('mon_panier')

@login_required
@user_passes_test(lambda u: u.is_staff)
def approuver_commande(request, commande_id):
    """Admin view to approve a submitted order, assign a deliverer, and reduce stock."""
    commande = get_object_or_404(Commande, id=commande_id, etat='soumise')
    
    livreur_id = request.GET.get('livreur_id')
    if livreur_id:
        livreur = get_object_or_404(Livreur, id=livreur_id, etat='actif')
        commande.livreur = livreur
        
    # Reduction of Stock
    for ligne in commande.lignes.all():
        produit = ligne.produit
        if produit.stock >= ligne.quantite:
            produit.stock -= ligne.quantite
        else:
            produit.stock = 0 # Prevent negative stock
        produit.save()
        
    commande.etat = 'confirmee'
    commande.save()
    
    # Detail products reduced for the message
    items_count = sum(l.quantite for l in commande.lignes.all())
    messages.success(request, f"La commande #{commande.id} a été approuvée. {items_count} articles ont été déduits du stock.")
    return redirect('dashboard')

@login_required
@user_passes_test(lambda u: u.is_staff)
def toggle_livreur_status(request, livreur_id):
    """Admin view to toggle a deliverer between Actif and Inactif."""
    livreur = get_object_or_404(Livreur, id=livreur_id)
    livreur.etat = 'inactif' if livreur.etat == 'actif' else 'actif'
    livreur.save()
    messages.success(request, f"Statut de {livreur.nom} mis à jour: {livreur.etat.upper()}")
    return redirect('dashboard')

@login_required
@user_passes_test(lambda u: u.is_staff)
def creer_livreur(request):
    """Admin view to create a new deliverer."""
    if request.method == 'POST':
        nom = request.POST.get('nom')
        telephone = request.POST.get('telephone')
        vehicule = request.POST.get('vehicule')
        
        if nom and telephone:
            Livreur.objects.create(nom=nom, telephone=telephone, vehicule=vehicule)
            messages.success(request, f"Livreur {nom} ajouté avec succès.")
        else:
            messages.error(request, "Veuillez remplir tous les champs obligatoires.")
            
    return redirect('dashboard')
