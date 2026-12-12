"""Attestations de participation, feuille d'émargement et vérification publique."""
import threading
import uuid

from django.contrib import messages
from django.db import close_old_connections
from django.http import HttpResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.utils.http import url_has_allowed_host_and_scheme
from django.views.decorators.http import require_POST

from . import attestations as att
from . import messagerie as msg
from .models import Activite, Inscription, ModeleMessage
from .views_espace import staff


def _retour(request, inscription):
    suivant = request.POST.get("suivant", "")
    if suivant and url_has_allowed_host_and_scheme(suivant, allowed_hosts={request.get_host()}):
        return redirect(suivant)
    return redirect("espace:activite", pk=inscription.activite_id)


def valider_et_envoyer(inscription, base):
    """Valide l'attestation (numéro + code de vérification) puis l'envoie par e-mail. Retourne True si envoyée."""
    if not inscription.attestation_code:
        inscription.attestation_code = uuid.uuid4()
    if not inscription.attestation_validee_le:
        inscription.attestation_validee_le = timezone.now()
    inscription.present = True
    inscription.save(update_fields=["attestation_code", "attestation_validee_le", "present"])
    modele = ModeleMessage.obtenir(ModeleMessage.ATTESTATION)
    if not modele.actif:
        return False
    valeurs = msg.valeurs_inscription(inscription, base)
    valeurs["lien_attestation"] = att.lien_verification(inscription, base)
    piece = (att.nom_fichier(inscription), att.pdf_attestation(inscription, base), "application/pdf")
    ok = msg._silencieux(msg.envoyer_email, inscription.email, msg.remplir(modele.sujet, valeurs),
                         msg.remplir(modele.corps, valeurs), piece=piece)
    if ok:
        inscription.attestation_envoyee_le = timezone.now()
        inscription.save(update_fields=["attestation_envoyee_le"])
    return ok


@staff
@require_POST
def presence(request, pk):
    i = get_object_or_404(Inscription, pk=pk)
    i.present = not i.present
    i.save(update_fields=["present"])
    return _retour(request, i)


@staff
def attestation_pdf(request, pk):
    i = get_object_or_404(Inscription.objects.select_related("activite"), pk=pk)
    apercu = not i.attestation_validee_le
    contenu = att.pdf_attestation(i, msg.base_url(request), apercu=apercu)
    rep = HttpResponse(contenu, content_type="application/pdf")
    rep["Content-Disposition"] = f'inline; filename="{att.nom_fichier(i)}"'
    return rep


@staff
@require_POST
def attestation_valider(request, pk):
    i = get_object_or_404(Inscription.objects.select_related("activite"), pk=pk)
    if i.statut != Inscription.Statut.CONFIRMEE:
        messages.error(request, "L'inscription doit d'abord être confirmée.")
        return _retour(request, i)
    deja = bool(i.attestation_envoyee_le)
    if valider_et_envoyer(i, msg.base_url(request)):
        messages.success(request, f"Attestation {i.numero_attestation} {'renvoyée' if deja else 'validée et envoyée'} "
                                  f"à {i.email}.")
    else:
        messages.warning(request, f"Attestation {i.numero_attestation} validée, mais l'e-mail n'a pas pu partir "
                                  "(envoi désactivé ou serveur d'e-mails indisponible). Vous pouvez la télécharger.")
    return _retour(request, i)


@staff
@require_POST
def attestations_valider_tous(request, pk):
    a = get_object_or_404(Activite, pk=pk)
    cibles = list(a.inscriptions.filter(statut=Inscription.Statut.CONFIRMEE, present=True,
                                        attestation_envoyee_le__isnull=True))
    if not cibles:
        messages.info(request, "Aucune attestation à envoyer : cochez d'abord les participants présents "
                               "(inscriptions confirmées).")
        return redirect("espace:activite", pk=pk)
    base = msg.base_url(request)
    ids = [i.pk for i in cibles]

    def tache():
        close_old_connections()
        try:
            for i in Inscription.objects.select_related("activite").filter(pk__in=ids):
                valider_et_envoyer(i, base)
        finally:
            close_old_connections()
    threading.Thread(target=tache, daemon=True).start()
    messages.success(request, f"{len(ids)} attestation(s) en cours de validation et d'envoi. "
                              "Actualisez la page dans quelques instants.")
    return redirect("espace:activite", pk=pk)


@staff
def attestations_zip(request, pk):
    a = get_object_or_404(Activite, pk=pk)
    valides = a.inscriptions.filter(attestation_validee_le__isnull=False).select_related("activite")
    if not valides.exists():
        messages.info(request, "Aucune attestation validée pour cette activité.")
        return redirect("espace:activite", pk=pk)
    rep = HttpResponse(att.zip_attestations(valides, msg.base_url(request)), content_type="application/zip")
    rep["Content-Disposition"] = f'attachment; filename="attestations-{a.slug}.zip"'
    return rep


@staff
def emargement(request, pk):
    a = get_object_or_404(Activite, pk=pk)
    participants = a.inscriptions.exclude(statut=Inscription.Statut.ANNULEE).order_by("nom", "prenom")
    rep = HttpResponse(att.pdf_emargement(a, participants), content_type="application/pdf")
    rep["Content-Disposition"] = f'inline; filename="emargement-{a.slug}.pdf"'
    return rep


def verifier(request, code):
    i = Inscription.objects.select_related("activite").filter(attestation_code=code,
                                                              attestation_validee_le__isnull=False).first()
    return render(request, "public/attestation_verifier.html", {"i": i}, status=200 if i else 404)
