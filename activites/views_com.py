"""Espace admin : affiches, contacts, campagnes et réponses automatiques."""
import base64
import csv
import io
import re

from django.conf import settings
from django.contrib import messages
from django.core.files.base import ContentFile
from django.db.models import Q
from django.http import HttpResponse, JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.utils.text import slugify
from django.views.decorators.http import require_POST

from . import messagerie as msg
from .forms import CampagneForm, ContactAdminForm, ImportContactsForm, ModeleMessageForm
from .models import Activite, Campagne, Contact, Envoi, Inscription, ModeleMessage, Parametres
from .views_espace import staff


# --- affiches ----------------------------------------------------------------
ILLUSTRATIONS = {"auto": "Automatique (selon le titre)", "excel": "Classeur Excel",
                 "collecte": "Collecte mobile (KoboToolbox, ODK…)", "tableau": "Tableau de bord"}
MOIS = ["", "janvier", "février", "mars", "avril", "mai", "juin", "juillet", "août", "septembre", "octobre",
        "novembre", "décembre"]
MOTS_VIDES = {"avec", "de", "des", "du", "en", "et", "la", "le", "les", "pour", "sur", "à", "au", "aux", "d'", "l'"}
ABREGES = {"tableaux croisés dynamiques": "TCD"}


def _jour(d):
    return "1er" if d.day == 1 else str(d.day)


def date_affiche(a):
    d, f = a.date_debut, a.date_fin
    if d == f:
        return f"Le {_jour(d)} {MOIS[d.month]} {d.year}"
    if d.year != f.year:
        return f"Du {_jour(d)} {MOIS[d.month]} {d.year} au {_jour(f)} {MOIS[f.month]} {f.year}"
    if d.month != f.month:
        return f"Du {_jour(d)} {MOIS[d.month]} au {_jour(f)} {MOIS[f.month]} {f.year}"
    return f"Du {_jour(d)} au {_jour(f)} {MOIS[f.month]} {f.year}"


def horaire_affiche(h):
    m = re.match(r"^\s*(\S+)\s*[–—-]\s*(\S+)(.*)$", h or "")
    return f"De {m.group(1)} à {m.group(2)}{m.group(3)}" if m else (h or "")


def lieu_affiche(a):
    if a.modalite == Activite.Modalite.EN_LIGNE:
        return f"En ligne sur {a.lieu}" if a.lieu else "En ligne"
    if a.modalite == Activite.Modalite.HYBRIDE:
        return f"{a.lieu} et en ligne" if a.lieu else "Présentiel et en ligne"
    return a.lieu or "Présentiel"


def lignes_titre(titre):
    """Découpe le titre en deux lignes et choisit le mot à mettre en vert (modifiable dans l'éditeur)."""
    for sep in (" en ", " avec "):
        if sep in titre:
            avant, apres = titre.split(sep, 1)
            l1, l2 = (avant + " en", apres) if sep == " en " else (avant, "avec " + apres)
            break
    else:
        mots = titre.split()
        coupe = max(1, len(mots) // 2)
        l1, l2 = " ".join(mots[:coupe]), " ".join(mots[coupe:])
    mot = next((m for m in l2.split() if m.lower() not in MOTS_VIDES and m[:1].isupper()), l2.split()[0] if l2 else "")
    return l1, l2, mot


def illustration_auto(a):
    collecte = ("kobo", "odk", "collecte", "enquête", "cspro", "xlsform")
    for texte in (a.titre.lower(), a.programme.lower()):   # le titre passe en priorité
        if any(k in texte for k in collecte):
            return "collecte"
        if "excel" in texte:
            return "excel"
    return "tableau"


@staff
def affiches(request):
    return render(request, "espace/affiches.html", {
        "activites": Activite.objects.exclude(statut=Activite.Statut.ANNULE).order_by("-date_debut")[:60]})


def _qr_svg(url):
    import qrcode
    import qrcode.image.svg
    q = qrcode.QRCode(border=0, error_correction=qrcode.constants.ERROR_CORRECT_M,
                      image_factory=qrcode.image.svg.SvgPathImage)
    q.add_data(url)
    q.make(fit=True)
    svg = q.make_image().to_string(encoding="unicode")
    svg = re.sub(r"<\?xml.*?\?>", "", svg)
    return re.sub(r'width="[^"]*" height="[^"]*"', "", svg, count=1)


@staff
def affiche(request, pk):
    a = get_object_or_404(Activite, pk=pk)
    g = request.GET
    base = msg.base_url(request)
    lien = base + a.get_absolute_url()
    d1, d2, dmot = lignes_titre(a.titre)
    etiquettes_def = ", ".join(ABREGES.get(m["titre"].lower(), m["titre"]) for m in a.programme_liste[:5])
    o = {
        "l1": g.get("l1", d1).strip(), "l2": g.get("l2", d2).strip(), "mot": g.get("mot", dmot).strip(),
        "illustration": g.get("illustration") if g.get("illustration") in ILLUSTRATIONS else "auto",
        "etiquettes": g.get("etiquettes", etiquettes_def),
        "date": g.get("date", date_affiche(a)),
        "horaire": g.get("horaire", horaire_affiche(a.horaire)),
        "lieu": g.get("lieu", lieu_affiche(a)),
        "qr": g.get("qr", "1") == "1", "formateur": g.get("formateur", "1") == "1",
    }
    # mot en vert dans la 2e ligne
    i = o["l2"].lower().find(o["mot"].lower()) if o["mot"] else -1
    o["avant"], o["vert"], o["apres"] = (o["l2"][:i], o["l2"][i:i + len(o["mot"])], o["l2"][i + len(o["mot"]):]) \
        if i >= 0 else (o["l2"], "", "")
    # tailles adaptées à la longueur des lignes
    # largeur utile de l'encadré ≈ 470 px ; Montserrat extra-gras ≈ 0,62 em par caractère
    o["t1"] = max(24, min(48, int(470 / (max(len(o["l1"]), 1) * 0.62))))
    o["t2"] = max(26, min(62, int(470 / (max(len(o["l2"]), 1) * 0.64))))
    illu = illustration_auto(a) if o["illustration"] == "auto" else o["illustration"]
    p = Parametres.charger()
    return render(request, "espace/affiche.html", {
        "a": a, "o": o, "illu": illu, "illustrations": ILLUSTRATIONS,
        "chips": [c.strip() for c in o["etiquettes"].split(",") if c.strip()][:6],
        "qr_svg": _qr_svg(lien) if o["qr"] else "", "lien": lien, "url_locale": not p.url_site,
    })


@staff
@require_POST
def affiche_enregistrer(request, pk):
    a = get_object_or_404(Activite, pk=pk)
    donnees = request.POST.get("image", "")
    if not donnees.startswith("data:image/png;base64,"):
        return JsonResponse({"ok": False, "erreur": "Image invalide."}, status=400)
    contenu = base64.b64decode(donnees.split(",", 1)[1])
    if len(contenu) > 12 * 1024 * 1024:
        return JsonResponse({"ok": False, "erreur": "Image trop lourde."}, status=400)
    a.image.save(f"affiche-{slugify(a.titre)[:60]}.png", ContentFile(contenu), save=True)
    return JsonResponse({"ok": True, "url": a.image.url})


# --- contacts ----------------------------------------------------------------
@staff
def contacts(request):
    qs = Contact.objects.all()
    q, filtre = request.GET.get("q", "").strip(), request.GET.get("filtre", "")
    if q:
        qs = qs.filter(Q(nom__icontains=q) | Q(prenom__icontains=q) | Q(email__icontains=q) |
                       Q(telephone__icontains=q) | Q(organisation__icontains=q))
    if filtre == "abonnes":
        qs = qs.filter(desabonne=False)
    elif filtre == "desabonnes":
        qs = qs.filter(desabonne=True)
    total = Contact.objects.count()
    return render(request, "espace/contacts.html", {
        "contacts": qs[:500], "q": q, "filtre": filtre, "total": total,
        "nb_email": Contact.objects.filter(desabonne=False, accepte_email=True).exclude(email="").count(),
        "nb_wa": Contact.objects.filter(desabonne=False, accepte_whatsapp=True).exclude(telephone="").count(),
    })


@staff
def contact_form(request, pk=None):
    contact = get_object_or_404(Contact, pk=pk) if pk else None
    form = ContactAdminForm(request.POST or None, instance=contact)
    if request.method == "POST" and form.is_valid():
        obj = form.save(commit=False)
        if not obj.pk:
            obj.source = Contact.Source.MANUEL
        obj.save()
        messages.success(request, "Contact enregistré.")
        return redirect("espace:contacts")
    return render(request, "espace/contact_form.html", {"form": form, "contact": contact})


@staff
@require_POST
def contact_supprimer(request, pk):
    get_object_or_404(Contact, pk=pk).delete()
    messages.success(request, "Contact supprimé.")
    return redirect("espace:contacts")


@staff
def contacts_import(request):
    form = ImportContactsForm(request.POST or None, request.FILES or None)
    if request.method == "POST" and form.is_valid():
        brut = form.cleaned_data["fichier"].read()
        try:
            texte = brut.decode("utf-8-sig")
        except UnicodeDecodeError:
            texte = brut.decode("latin-1")
        delim = ";" if texte.count(";") >= texte.count(",") else ","
        lecteur = csv.DictReader(io.StringIO(texte), delimiter=delim)
        cles = {slugify(k or "").replace("-", ""): k for k in (lecteur.fieldnames or [])}

        def col(ligne, *noms):
            for n in noms:
                if n in cles:
                    return (ligne.get(cles[n]) or "").strip()
            return ""
        crees = maj = ignores = 0
        for ligne in lecteur:
            email = col(ligne, "email", "mail", "courriel", "adressemail").lower()
            tel = col(ligne, "telephone", "tel", "whatsapp", "numero", "contact")
            if not email and not tel:
                ignores += 1
                continue
            c = (Contact.objects.filter(email__iexact=email).first() if email else None) or \
                (Contact.objects.filter(telephone=tel).first() if tel else None)
            nouveau = c is None
            c = c or Contact(source=Contact.Source.IMPORT)
            c.prenom = col(ligne, "prenom", "prenoms", "firstname") or c.prenom
            c.nom = col(ligne, "nom", "name", "lastname", "nomcomplet") or c.nom
            c.email = email or c.email
            c.telephone = tel or c.telephone
            c.organisation = col(ligne, "organisation", "structure", "entreprise", "societe") or c.organisation
            c.save()
            crees, maj = crees + nouveau, maj + (not nouveau)
        messages.success(request, f"Import terminé : {crees} contact(s) ajouté(s), {maj} mis à jour, "
                                  f"{ignores} ligne(s) ignorée(s) sans e-mail ni téléphone.")
        return redirect("espace:contacts")
    return render(request, "espace/contacts_import.html", {"form": form})


@staff
def contacts_export(request):
    rep = HttpResponse(content_type="text/csv; charset=utf-8")
    rep["Content-Disposition"] = 'attachment; filename="contacts-cedes-africa.csv"'
    rep.write("﻿")
    w = csv.writer(rep, delimiter=";")
    w.writerow(["prenom", "nom", "email", "telephone", "organisation", "accepte_email", "accepte_whatsapp",
                "desabonne", "source", "ajoute_le"])
    for c in Contact.objects.all():
        w.writerow([c.prenom, c.nom, c.email, c.telephone, c.organisation, "oui" if c.accepte_email else "non",
                    "oui" if c.accepte_whatsapp else "non", "oui" if c.desabonne else "non",
                    c.get_source_display(), c.cree_le.strftime("%d/%m/%Y")])
    return rep


# --- campagnes ---------------------------------------------------------------
@staff
def campagnes(request):
    return render(request, "espace/campagnes.html", {"campagnes": Campagne.objects.select_related("activite")[:100],
                                                     "wa_api": msg.whatsapp_api_active()})


@staff
def campagne_form(request, pk=None):
    campagne = get_object_or_404(Campagne, pk=pk) if pk else None
    initial = {}
    if not campagne and request.GET.get("activite"):
        a = Activite.objects.filter(pk=request.GET["activite"]).first()
        if a:
            initial = {"activite": a, "titre": f"Annonce : {a.titre}", "sujet": f"{a.get_type_display()} : {a.titre}",
                       "message": "Bonjour {prenom},\n\nCEDES Africa organise « {activite} » ({dates}).\n\n"
                                  f"{a.resume}\n\nModalité : {a.get_modalite_display()}"
                                  f"{', ' + a.lieu if a.lieu else ''}\n\n"
                                  "Programme et inscription : {lien}\n\nCordialement,\nL'équipe CEDES Africa"}
    form = CampagneForm(request.POST or None, instance=campagne, initial=initial)
    form.fields["activite"].queryset = Activite.objects.order_by("-date_debut")
    if request.method == "POST" and form.is_valid():
        obj = form.save(commit=False)
        if campagne and campagne.statut != Campagne.Statut.BROUILLON and campagne.statut != Campagne.Statut.TERMINEE:
            obj.statut = Campagne.Statut.BROUILLON  # la liste des destinataires devra être refaite
            obj.save()
            obj.envois.all().delete()
        else:
            obj.save()
        messages.success(request, "Campagne enregistrée. Préparez maintenant la liste des destinataires.")
        return redirect("espace:campagne", pk=obj.pk)
    return render(request, "espace/campagne_form.html", {"form": form, "campagne": campagne})


@staff
def campagne_detail(request, pk):
    c = get_object_or_404(Campagne.objects.select_related("activite"), pk=pk)
    base = msg.base_url(request)
    envois = list(c.envois.select_related("contact")[:1000])
    assiste = c.canal == Campagne.Canal.WHATSAPP and not msg.whatsapp_api_active()
    if assiste:
        for e in envois:
            texte, _ = msg.texte_pour(e, base)
            e.lien_wa = msg.lien_whatsapp(e.telephone, texte)
    apercu_texte, apercu_sujet = msg.texte_pour(Envoi(campagne=c, prenom="Awa", nom="Ouédraogo"), base)
    p = Parametres.charger()
    return render(request, "espace/campagne_detail.html", {
        "c": c, "envois": envois, "compte": c.compte(), "assiste": assiste,
        "apercu_texte": apercu_texte, "apercu_sujet": apercu_sujet,
        "wa_api": msg.whatsapp_api_active(), "wa_modele": p.wa_modele_campagne, "email_admin": p.email,
        "smtp": "smtp" in settings.EMAIL_BACKEND,
    })


@staff
@require_POST
def campagne_preparer(request, pk):
    c = get_object_or_404(Campagne, pk=pk)
    if c.statut == Campagne.Statut.EN_COURS:
        messages.error(request, "Un envoi est en cours.")
    else:
        n = msg.preparer_destinataires(c)
        messages.success(request, f"{n} destinataire(s) retenu(s).")
    return redirect("espace:campagne", pk=pk)


@staff
@require_POST
def campagne_lancer(request, pk):
    c = get_object_or_404(Campagne, pk=pk)
    if c.statut not in (Campagne.Statut.PRETE, Campagne.Statut.TERMINEE) or \
            not c.envois.filter(statut=Envoi.Statut.EN_ATTENTE).exists():
        messages.error(request, "Préparez d'abord la liste des destinataires.")
    elif c.canal == Campagne.Canal.WHATSAPP and not (msg.whatsapp_api_active() and Parametres.charger().wa_modele_campagne):
        messages.error(request, "L'envoi WhatsApp automatique nécessite l'API WhatsApp Business et un modèle approuvé.")
    else:
        msg.lancer_envoi(c, msg.base_url(request))
        messages.success(request, "Envoi lancé. Actualisez la page pour suivre la progression.")
    return redirect("espace:campagne", pk=pk)


@staff
@require_POST
def campagne_test(request, pk):
    c = get_object_or_404(Campagne, pk=pk)
    p = Parametres.charger()
    if not p.email:
        messages.error(request, "Renseignez d'abord l'e-mail du cabinet dans « Coordonnées du site ».")
    else:
        texte, sujet = msg.texte_pour(Envoi(campagne=c, prenom="Prénom", nom="Nom"), msg.base_url(request))
        piece = msg.piece_jointe(c.activite) if c.joindre_affiche else None
        ok = msg._silencieux(msg.envoyer_email, p.email, "[TEST] " + (sujet or c.titre), texte, piece=piece)
        messages.success(request, f"E-mail de test envoyé à {p.email}.") if ok else \
            messages.error(request, "L'envoi a échoué : vérifiez la configuration SMTP.")
    return redirect("espace:campagne", pk=pk)


@staff
@require_POST
def envoi_marquer(request, pk):
    e = get_object_or_404(Envoi, pk=pk)
    e.statut = Envoi.Statut.ENVOYE if request.POST.get("statut") != "ignore" else Envoi.Statut.IGNORE
    e.envoye_le = timezone.now()
    e.save(update_fields=["statut", "envoye_le"])
    c = e.campagne
    if not c.envois.filter(statut=Envoi.Statut.EN_ATTENTE).exists():
        c.statut, c.envoyee_le = Campagne.Statut.TERMINEE, timezone.now()
        c.save(update_fields=["statut", "envoyee_le"])
    if request.headers.get("x-requested-with") == "fetch":
        return JsonResponse({"ok": True})
    return redirect("espace:campagne", pk=c.pk)


@staff
@require_POST
def campagne_supprimer(request, pk):
    c = get_object_or_404(Campagne, pk=pk)
    if c.statut == Campagne.Statut.EN_COURS:
        messages.error(request, "Impossible de supprimer une campagne en cours d'envoi.")
        return redirect("espace:campagne", pk=pk)
    c.delete()
    messages.success(request, "Campagne supprimée.")
    return redirect("espace:campagnes")


# --- réponses automatiques ---------------------------------------------------
@staff
def reponses_auto(request):
    modeles = [ModeleMessage.obtenir(code) for code, _ in ModeleMessage.CODES]
    forms_ = [ModeleMessageForm(request.POST or None, instance=m, prefix=m.code) for m in modeles]
    if request.method == "POST" and all(f.is_valid() for f in forms_):
        for f in forms_:
            f.save()
        messages.success(request, "Réponses automatiques enregistrées.")
        return redirect("espace:reponses_auto")
    p = Parametres.charger()
    return render(request, "espace/reponses_auto.html", {
        "blocs": list(zip(modeles, forms_)), "wa_api": msg.whatsapp_api_active(), "p": p,
        "smtp": "smtp" in settings.EMAIL_BACKEND})


@staff
@require_POST
def reponse_test(request, code):
    p = Parametres.charger()
    insc = Inscription.objects.select_related("activite").first()
    if not p.email or not insc:
        messages.error(request, "Il faut l'e-mail du cabinet (Coordonnées du site) et au moins une inscription "
                                "existante pour faire un test.")
        return redirect("espace:reponses_auto")
    m = ModeleMessage.obtenir(code)
    v = msg.valeurs_inscription(insc, msg.base_url(request))
    ok = msg._silencieux(msg.envoyer_email, p.email, "[TEST] " + msg.remplir(m.sujet, v), msg.remplir(m.corps, v))
    messages.success(request, f"Test envoyé à {p.email}.") if ok else messages.error(request, "L'envoi a échoué.")
    return redirect("espace:reponses_auto")
