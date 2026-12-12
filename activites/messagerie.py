"""
Envoi des messages : e-mails (SMTP), WhatsApp (API officielle WhatsApp Business Cloud
de Meta) et préparation des liens WhatsApp pour l'envoi assisté.
"""
import json
import logging
import re
import threading
import urllib.error
import urllib.request
from urllib.parse import quote

from django.conf import settings
from django.core.mail import EmailMultiAlternatives, get_connection
from django.db import close_old_connections
from django.urls import reverse
from django.utils import timezone
from django.utils.html import escape, linebreaks

from .models import Activite, Campagne, Contact, Envoi, Inscription, ModeleMessage, Parametres

log = logging.getLogger(__name__)
WA_API = "https://graph.facebook.com/v21.0/{phone_id}/messages"


# --- utilitaires -------------------------------------------------------------
def normaliser_tel(numero, indicatif="226"):
    """Retourne le numéro au format international sans « + » (ex. 22670123456), ou ''."""
    chiffres = re.sub(r"\D", "", numero or "")
    if chiffres.startswith("00"):
        chiffres = chiffres[2:]
    if not chiffres:
        return ""
    if len(chiffres) <= 9 and indicatif and not chiffres.startswith(indicatif):
        chiffres = indicatif + chiffres.lstrip("0")
    return chiffres if 8 <= len(chiffres) <= 15 else ""


def remplir(texte, valeurs):
    """Remplace les {variables} connues ; laisse le reste intact."""
    return re.sub(r"\{(\w+)\}", lambda m: str(valeurs.get(m.group(1), m.group(0))), texte or "")


def base_url(request=None):
    p = Parametres.charger()
    if p.url_site:
        return p.url_site.rstrip("/")
    if request is not None:
        return request.build_absolute_uri("/").rstrip("/")
    return ""


def valeurs_activite(activite, base):
    from .templatetags.cedes import periode
    if not activite:
        return {}
    return {
        "activite": activite.titre,
        "dates": periode(activite),
        "horaire": activite.horaire or "à préciser",
        "modalite": activite.get_modalite_display() + (f", {activite.lieu}" if activite.lieu else ""),
        "lieu": activite.lieu,
        "lien": base + activite.get_absolute_url() if base else activite.get_absolute_url(),
    }


def valeurs_inscription(inscription, base):
    v = valeurs_activite(inscription.activite, base)
    v.update(prenom=inscription.prenom, nom=inscription.nom.upper(), reference=inscription.reference,
             telephone_cabinet=Parametres.charger().telephone,
             lien_attestation=(base + reverse("public:attestation_verifier", args=[inscription.attestation_code])
                               if inscription.attestation_code else "(lien de vérification)"))
    return v


def html_email(texte, pied=""):
    corps = linebreaks(escape(texte))
    return f"""<!doctype html><html><body style="margin:0;background:#F5F7FA;font-family:Segoe UI,Arial,sans-serif;color:#2B3447">
<table width="100%" cellpadding="0" cellspacing="0" style="background:#F5F7FA;padding:24px 0"><tr><td align="center">
<table width="600" cellpadding="0" cellspacing="0" style="max-width:600px;background:#fff;border:1px solid #DDE1E8;border-radius:8px">
<tr><td style="padding:20px 28px;border-bottom:3px solid #0047D6;font-weight:700;font-size:20px;color:#0A2A5E">CEDES <span style="color:#12B33E">Africa</span>
<div style="font-weight:400;font-size:12px;color:#5E6779">Center for Data, Evaluation and Digital Systems</div></td></tr>
<tr><td style="padding:26px 28px;font-size:15.5px;line-height:1.6">{corps}</td></tr>
<tr><td style="padding:16px 28px;border-top:1px solid #ECEEF2;font-size:12.5px;color:#5E6779">{pied}</td></tr>
</table></td></tr></table></body></html>"""


def envoyer_email(destinataire, sujet, texte, pied_html="", pied_texte="", piece=None, connexion=None):
    msg = EmailMultiAlternatives(sujet, texte + (f"\n\n--\n{pied_texte}" if pied_texte else ""),
                                 settings.DEFAULT_FROM_EMAIL, [destinataire], connection=connexion)
    msg.attach_alternative(html_email(texte, pied_html), "text/html")
    if piece:
        msg.attach(*piece)
    msg.send()


def piece_jointe(activite):
    """Visuel de l'activité sous forme (nom, contenu, type) — fonctionne en local comme sur Supabase Storage."""
    if not activite or not activite.image:
        return None
    try:
        import mimetypes
        import os
        with activite.image.open("rb") as f:
            contenu = f.read()
        nom = os.path.basename(activite.image.name)
        return nom, contenu, mimetypes.guess_type(nom)[0] or "application/octet-stream"
    except Exception:
        log.exception("Visuel illisible pour l'activité %s", activite.pk)
        return None


# --- WhatsApp Cloud API ------------------------------------------------------
def whatsapp_api_active():
    return bool(getattr(settings, "WHATSAPP_TOKEN", "") and getattr(settings, "WHATSAPP_PHONE_ID", ""))


def envoyer_whatsapp_modele(numero, modele, parametres, langue="fr"):
    """Envoie un message basé sur un modèle approuvé par Meta. Lève une exception en cas d'échec."""
    corps = {
        "messaging_product": "whatsapp", "to": numero, "type": "template",
        "template": {"name": modele, "language": {"code": langue},
                     "components": [{"type": "body",
                                     "parameters": [{"type": "text", "text": _param_wa(p)} for p in parametres]}]},
    }
    req = urllib.request.Request(
        WA_API.format(phone_id=settings.WHATSAPP_PHONE_ID), data=json.dumps(corps).encode(),
        headers={"Authorization": f"Bearer {settings.WHATSAPP_TOKEN}", "Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=20) as r:
            return json.loads(r.read().decode())
    except urllib.error.HTTPError as e:
        detail = e.read().decode(errors="ignore")
        try:
            detail = json.loads(detail)["error"]["message"]
        except Exception:
            pass
        raise RuntimeError(f"WhatsApp : {detail}"[:250]) from None


def _param_wa(valeur):
    """L'API refuse les retours à la ligne, tabulations et plus de 4 espaces consécutifs dans les variables."""
    texte = re.sub(r"\s*[\r\n\t]+\s*", " ", str(valeur or ""))
    return re.sub(r" {4,}", "   ", texte).strip()[:1000] or "-"


def lien_whatsapp(numero, texte):
    return f"https://wa.me/{numero}?text={quote(texte)}"


# --- réponses automatiques ---------------------------------------------------
def notifier_inscription_recue(inscription, base):
    _auto(inscription, ModeleMessage.INSCRIPTION_RECUE, base)
    p = Parametres.charger()
    # notification interne
    if p.email:
        a = inscription.activite
        texte = (f"Nouvelle inscription reçue sur le site.\n\nActivité : {a.titre}\nRéférence : {inscription.reference}\n\n"
                 f"Nom : {inscription.nom_complet}\nE-mail : {inscription.email}\nTéléphone : {inscription.telephone}\n"
                 f"Structure : {inscription.organisation or '—'}\nFonction : {inscription.fonction or '—'}\n"
                 f"Message : {inscription.message or '—'}\n\nInscrits à ce jour : {a.nb_inscrits}"
                 + (f" / {a.places}" if a.places else ""))
        _silencieux(envoyer_email, p.email, f"Nouvelle inscription : {inscription.nom_complet}", texte)
    # WhatsApp automatique (uniquement avec l'API officielle et un modèle approuvé)
    numero = normaliser_tel(inscription.telephone, p.indicatif)
    if whatsapp_api_active() and p.wa_modele_inscription and numero:
        v = valeurs_inscription(inscription, base)
        _silencieux(envoyer_whatsapp_modele, numero, p.wa_modele_inscription,
                    [v["prenom"], v["activite"], v["dates"], v["reference"]], p.wa_langue)


def notifier_inscription_confirmee(inscription, base):
    _auto(inscription, ModeleMessage.INSCRIPTION_CONFIRMEE, base)


def _auto(inscription, code, base):
    modele = ModeleMessage.obtenir(code)
    if not modele.actif:
        return
    v = valeurs_inscription(inscription, base)
    _silencieux(envoyer_email, inscription.email, remplir(modele.sujet, v), remplir(modele.corps, v))


def _silencieux(fonction, *args, **kwargs):
    try:
        fonction(*args, **kwargs)
        return True
    except Exception:
        log.exception("Échec d'envoi")
        return False


def synchroniser_contact(inscription):
    """Ajoute ou met à jour le contact quand l'inscrit accepte de recevoir les annonces."""
    if not inscription.accepte_communications:
        return
    contact = Contact.objects.filter(email__iexact=inscription.email).first() or Contact(email=inscription.email)
    contact.prenom, contact.nom = inscription.prenom, inscription.nom
    contact.telephone = inscription.telephone or contact.telephone
    contact.organisation = inscription.organisation or contact.organisation
    contact.accepte_email = contact.accepte_whatsapp = True
    contact.desabonne = False
    if not contact.pk:
        contact.source = Contact.Source.INSCRIPTION
    contact.save()


# --- campagnes ---------------------------------------------------------------
def preparer_destinataires(campagne):
    """Crée la liste figée des destinataires de la campagne. Retourne le nombre retenu."""
    campagne.envois.all().delete()
    p = Parametres.charger()
    email = campagne.canal == Campagne.Canal.EMAIL
    lignes, vus = [], set()

    if campagne.cible == Campagne.Cible.CONTACTS:
        qs = Contact.objects.filter(desabonne=False)
        qs = qs.filter(accepte_email=True).exclude(email="") if email else qs.filter(accepte_whatsapp=True).exclude(telephone="")
        source = [(c, c.prenom, c.nom, c.email, c.telephone) for c in qs]
    else:
        insc = Inscription.objects.filter(activite=campagne.activite).exclude(statut=Inscription.Statut.ANNULEE)
        if campagne.cible == Campagne.Cible.CONFIRMES:
            insc = insc.filter(statut=Inscription.Statut.CONFIRMEE)
        desabonnes = set(Contact.objects.filter(desabonne=True).values_list("email", flat=True))
        source = [(None, i.prenom, i.nom, i.email, i.telephone) for i in insc if i.email not in desabonnes]

    for contact, prenom, nom, mail, tel in source:
        cle = (mail or "").lower() if email else normaliser_tel(tel, p.indicatif)
        if not cle or cle in vus:
            continue
        vus.add(cle)
        lignes.append(Envoi(campagne=campagne, contact=contact, prenom=prenom, nom=nom, email=mail,
                            telephone=normaliser_tel(tel, p.indicatif) if not email else tel))
    Envoi.objects.bulk_create(lignes)
    campagne.statut = Campagne.Statut.PRETE
    campagne.save(update_fields=["statut"])
    return len(lignes)


def texte_pour(envoi, base):
    c = envoi.campagne
    v = valeurs_activite(c.activite, base)
    v.update(prenom=envoi.prenom or "", nom=(envoi.nom or "").upper())
    return remplir(c.message, v), remplir(c.sujet, v)


def lancer_envoi(campagne, base):
    """Démarre l'envoi automatique en arrière-plan (e-mail ou API WhatsApp)."""
    campagne.statut = Campagne.Statut.EN_COURS
    campagne.save(update_fields=["statut"])
    threading.Thread(target=_envoyer_campagne, args=(campagne.pk, base), daemon=True).start()


def _envoyer_campagne(pk, base):
    close_old_connections()
    try:
        campagne = Campagne.objects.select_related("activite").get(pk=pk)
        p = Parametres.charger()
        piece = piece_jointe(campagne.activite) \
            if campagne.canal == Campagne.Canal.EMAIL and campagne.joindre_affiche else None
        connexion = get_connection() if campagne.canal == Campagne.Canal.EMAIL else None
        if connexion:
            connexion.open()
        for envoi in campagne.envois.filter(statut=Envoi.Statut.EN_ATTENTE):
            texte, sujet = texte_pour(envoi, base)
            try:
                if campagne.canal == Campagne.Canal.EMAIL:
                    jeton = envoi.contact.jeton if envoi.contact else None
                    lien = base + reverse("public:desabonnement", args=[jeton]) if jeton and base else ""
                    pied_txt = "Vous recevez ce message car vous êtes en relation avec CEDES Africa."
                    pied_html = escape(pied_txt) + (f' <a href="{lien}">Se désabonner</a>' if lien else "")
                    envoyer_email(envoi.email, sujet or campagne.titre, texte, pied_html,
                                  pied_txt + (f" Se désabonner : {lien}" if lien else ""), piece, connexion)
                else:
                    envoyer_whatsapp_modele(envoi.telephone, p.wa_modele_campagne, [envoi.prenom or "", texte],
                                            p.wa_langue)
                envoi.statut, envoi.erreur = Envoi.Statut.ENVOYE, ""
            except Exception as e:
                envoi.statut, envoi.erreur = Envoi.Statut.ECHEC, str(e)[:250]
            envoi.envoye_le = timezone.now()
            envoi.save(update_fields=["statut", "erreur", "envoye_le"])
        if connexion:
            connexion.close()
        campagne.statut, campagne.envoyee_le = Campagne.Statut.TERMINEE, timezone.now()
        campagne.save(update_fields=["statut", "envoyee_le"])
    except Exception:
        log.exception("Campagne %s interrompue", pk)
        Campagne.objects.filter(pk=pk).update(statut=Campagne.Statut.PRETE)
    finally:
        close_old_connections()
