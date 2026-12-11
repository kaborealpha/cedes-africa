"""Données structurées schema.org (JSON-LD) pour Google."""
import json

from django import template
from django.templatetags.static import static
from django.utils.safestring import mark_safe

register = template.Library()


def _script(donnees):
    texte = json.dumps(donnees, ensure_ascii=False, indent=None).replace("</", "<\\/")
    return mark_safe(f'<script type="application/ld+json">{texte}</script>')


def _organisation(p, racine):
    org = {
        "@type": "ProfessionalService",
        "@id": racine + "/#organisation",
        "name": "CEDES Africa",
        "alternateName": "Center for Data, Evaluation and Digital Systems",
        "description": ("Cabinet de recherche appliquée, de conseil stratégique et de solutions numériques : "
                        "statistiques, suivi-évaluation, data science, intelligence artificielle, systèmes "
                        "d'information et évaluation des politiques publiques."),
        "url": racine + "/",
        "logo": racine + static("img/logo-cedes-africa-web.png"),
        "image": racine + static("img/partage-cedes-africa.png"),
        "areaServed": "Afrique",
        "knowsAbout": ["Statistiques", "Suivi-évaluation", "Data science", "Intelligence artificielle",
                       "Systèmes d'information", "Évaluation des politiques publiques", "Excel avancé",
                       "KoboToolbox", "Collecte de données"],
    }
    if p.telephone:
        org["telephone"] = p.telephone
    if p.email:
        org["email"] = p.email
    if p.adresse:
        ville, _, pays = p.adresse.partition(",")
        org["address"] = {"@type": "PostalAddress", "addressLocality": ville.strip(),
                          "addressCountry": pays.strip() or "Burkina Faso"}
    liens = [u for u in (p.facebook, p.linkedin) if u]
    if liens:
        org["sameAs"] = liens
    return org


@register.simple_tag(takes_context=True)
def jsonld_site(context):
    p, racine = context["parametres"], context["site_racine"]
    return _script({"@context": "https://schema.org", "@graph": [
        _organisation(p, racine),
        {"@type": "WebSite", "@id": racine + "/#site", "url": racine + "/", "name": "CEDES Africa",
         "inLanguage": "fr", "publisher": {"@id": racine + "/#organisation"}},
    ]})


@register.simple_tag(takes_context=True)
def jsonld_activite(context, a):
    p, racine = context["parametres"], context["site_racine"]
    return _jsonld_activite(p, racine, a)


@register.simple_tag(takes_context=True)
def jsonld_service(context, e):
    from django.urls import reverse
    racine = context["site_racine"]
    url = racine + reverse("public:expertise", args=[e["slug"]])
    service = {
        "@context": "https://schema.org",
        "@type": "Service",
        "name": e["titre"],
        "serviceType": e["titre_seo"],
        "description": e["meta"],
        "url": url,
        "provider": {"@id": racine + "/#organisation"},
        "areaServed": "Afrique",
        "hasOfferCatalog": {"@type": "OfferCatalog", "name": e["titre"],
                            "itemListElement": [{"@type": "Offer", "itemOffered": {"@type": "Service", "name": p}}
                                                for p in e["points"]]},
    }
    fil = {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": 1, "name": "Accueil", "item": racine + "/"},
        {"@type": "ListItem", "position": 2, "name": "Expertises", "item": racine + "/expertises/"},
        {"@type": "ListItem", "position": 3, "name": e["titre"], "item": url},
    ]}
    return _script(service) + _script(fil)


def _jsonld_activite(p, racine, a):
    url = racine + a.get_absolute_url()
    en_ligne = a.modalite == a.Modalite.EN_LIGNE
    lieu_virtuel = {"@type": "VirtualLocation", "url": url}
    lieu_physique = {"@type": "Place", "name": a.lieu or "CEDES Africa",
                     "address": {"@type": "PostalAddress", "addressLocality": (p.adresse or "Ouagadougou").split(",")[0],
                                 "addressCountry": "BF"}}
    evenement = {
        "@context": "https://schema.org",
        "@type": "EducationEvent",
        "name": a.titre,
        "description": a.resume,
        "url": url,
        "startDate": a.date_debut.isoformat(),
        "endDate": a.date_fin.isoformat(),
        "eventStatus": "https://schema.org/EventCancelled" if a.statut == a.Statut.ANNULE
        else "https://schema.org/EventScheduled",
        "eventAttendanceMode": "https://schema.org/OnlineEventAttendanceMode" if en_ligne else
        ("https://schema.org/MixedEventAttendanceMode" if a.modalite == a.Modalite.HYBRIDE
         else "https://schema.org/OfflineEventAttendanceMode"),
        "location": lieu_virtuel if en_ligne else
        ([lieu_physique, lieu_virtuel] if a.modalite == a.Modalite.HYBRIDE else lieu_physique),
        "organizer": {"@type": "Organization", "name": "CEDES Africa", "url": racine + "/"},
        "image": [racine + static("img/partage-cedes-africa.png")] if not a.image else [a.image.url if a.image.url.startswith("http") else racine + a.image.url],
        "inLanguage": "fr",
    }
    if a.formateur:
        evenement["performer"] = {"@type": "Person", "name": a.formateur}
    if a.tarif is not None:
        evenement["offers"] = {"@type": "Offer", "price": str(a.tarif), "priceCurrency": "XOF", "url": url,
                               "availability": "https://schema.org/InStock" if a.inscriptions_ouvertes
                               else "https://schema.org/SoldOut"}
    fil = {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": 1, "name": "Accueil", "item": racine + "/"},
        {"@type": "ListItem", "position": 2, "name": "Formations et événements", "item": racine + "/formations-et-evenements/"},
        {"@type": "ListItem", "position": 3, "name": a.titre, "item": url},
    ]}
    return _script(evenement) + _script(fil)
