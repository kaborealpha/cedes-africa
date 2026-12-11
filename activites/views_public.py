from django.contrib import messages
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse

from .forms import ContactForm, InscriptionForm
from .messagerie import base_url, notifier_inscription_recue, synchroniser_contact
from .models import Activite, Contact, Inscription
from .notifications import notifier_contact

EXPERTISES = [
    {
        "slug": "statistiques",
        "icone": "bar-chart",
        "titre": "Statistiques et enquêtes",
        "court": "Conception d'enquêtes, échantillonnage, collecte et analyse de données quantitatives et qualitatives.",
        "points": ["Plans de sondage et calcul de taille d'échantillon", "Questionnaires et collecte numérique (KoboToolbox, ODK, CSPro)",
                   "Apurement, pondération et analyse statistique", "Rapports d'analyse et tableaux de résultats"],
    },
    {
        "slug": "suivi-evaluation",
        "icone": "clipboard-check",
        "titre": "Suivi-évaluation",
        "court": "Dispositifs de suivi, cadres de résultats et évaluations de projets et programmes.",
        "points": ["Cadres logiques, théories du changement et indicateurs", "Études de référence, mi-parcours et finales",
                   "Systèmes de suivi des indicateurs", "Évaluations d'impact et de processus"],
    },
    {
        "slug": "politiques-publiques",
        "icone": "landmark",
        "titre": "Évaluation des politiques publiques",
        "court": "Analyse de la pertinence, de l'efficacité et des effets des politiques et réformes.",
        "points": ["Évaluations ex ante et ex post", "Analyse coûts-efficacité", "Revues de dépenses et de performance",
                   "Notes d'aide à la décision"],
    },
    {
        "slug": "data-science-ia",
        "icone": "cpu",
        "titre": "Data science et intelligence artificielle",
        "court": "Valorisation des données par la modélisation, l'apprentissage automatique et la visualisation.",
        "points": ["Modèles prédictifs et classification", "Traitement automatique de textes et d'enquêtes ouvertes",
                   "Tableaux de bord décisionnels (Power BI, Excel)", "Automatisation de traitements avec R et Python"],
    },
    {
        "slug": "systemes-information",
        "icone": "database",
        "titre": "Systèmes d'information",
        "court": "Conception et déploiement de bases de données et d'outils numériques de gestion.",
        "points": ["Analyse des besoins et architecture des données", "Bases de données et applications web",
                   "Plateformes de collecte et de suivi en ligne", "Accompagnement à la prise en main"],
    },
    {
        "slug": "formation",
        "icone": "graduation",
        "titre": "Formation et renforcement de capacités",
        "court": "Formations pratiques pour les équipes techniques, en présentiel ou à distance.",
        "points": ["Excel avancé, Power BI, SPSS, Stata, R, Python", "Suivi-évaluation axé sur les résultats",
                   "Collecte mobile de données", "Programmes sur mesure pour les organisations"],
    },
]


def accueil(request):
    a_venir = Activite.objects.publiees().a_venir()
    vedette = a_venir.filter(mise_en_avant=True).first() or a_venir.first()
    return render(request, "public/accueil.html", {
        "vedette": vedette,
        "prochaines": a_venir.exclude(pk=vedette.pk)[:3] if vedette else [],
        "expertises": EXPERTISES,
    })


def cabinet(request):
    return render(request, "public/cabinet.html")


def expertises(request):
    return render(request, "public/expertises.html", {"expertises": EXPERTISES})


def activites(request):
    type_choisi = request.GET.get("type", "")
    qs = Activite.objects.publiees()
    if type_choisi in Activite.Type.values:
        qs = qs.filter(type=type_choisi)
    return render(request, "public/activites.html", {
        "a_venir": qs.a_venir(),
        "passees": qs.passees().order_by("-date_debut")[:6],
        "types": Activite.Type.choices,
        "type_choisi": type_choisi,
    })


def activite_detail(request, slug):
    activite = get_object_or_404(Activite.objects.exclude(statut=Activite.Statut.BROUILLON), slug=slug)
    form = InscriptionForm(request.POST or None, activite=activite)
    if request.method == "POST" and form.is_valid():
        inscription = form.save(commit=False)
        inscription.activite = activite
        inscription.save()
        synchroniser_contact(inscription)
        notifier_inscription_recue(inscription, base_url(request))
        request.session["inscription_id"] = inscription.pk
        return redirect(reverse("public:inscription_merci", args=[activite.slug]))
    return render(request, "public/activite_detail.html", {"activite": activite, "form": form})


def inscription_merci(request, slug):
    pk = request.session.get("inscription_id")
    inscription = Inscription.objects.filter(pk=pk, activite__slug=slug).select_related("activite").first()
    if not inscription:
        return redirect("public:activite", slug=slug)
    return render(request, "public/inscription_merci.html", {"inscription": inscription, "activite": inscription.activite})


def contact(request):
    form = ContactForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        msg = form.save()
        notifier_contact(msg)
        messages.success(request, "Votre message a bien été envoyé. Nous vous répondrons dans les meilleurs délais.")
        return redirect("public:contact")
    return render(request, "public/contact.html", {"form": form})


def desabonnement(request, jeton):
    contact = get_object_or_404(Contact, jeton=jeton)
    if request.method == "POST":
        contact.desabonne = True
        contact.save(update_fields=["desabonne"])
        return render(request, "public/desabonnement.html", {"contact": contact, "fait": True})
    return render(request, "public/desabonnement.html", {"contact": contact, "fait": contact.desabonne})


def sante(request):
    """Page de contrôle appelée par le robot de réveil : vérifie que le site et la base répondent."""
    from django.db import connection
    from django.http import JsonResponse
    try:
        with connection.cursor() as c:
            c.execute("SELECT 1")
        return JsonResponse({"statut": "ok"})
    except Exception:
        return JsonResponse({"statut": "erreur base de données"}, status=503)
