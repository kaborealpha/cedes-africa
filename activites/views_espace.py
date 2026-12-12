import calendar
import csv
from datetime import date, timedelta

from django.contrib import messages
from django.contrib.admin.views.decorators import staff_member_required
from django.db.models import Count, Q
from django.http import HttpResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.utils.http import url_has_allowed_host_and_scheme
from django.views.decorators.http import require_POST

from . import messagerie
from .forms import ActiviteForm, InscriptionAdminForm, ParametresForm
from .models import Activite, Inscription, MessageContact, Parametres

staff = staff_member_required(login_url="espace:connexion")

MOIS = ["", "janvier", "février", "mars", "avril", "mai", "juin", "juillet", "août", "septembre", "octobre",
        "novembre", "décembre"]


@staff
def tableau(request):
    today = timezone.localdate()
    a_venir = Activite.objects.exclude(statut=Activite.Statut.ANNULE).a_venir().annotate(
        n=Count("inscriptions", filter=~Q(inscriptions__statut=Inscription.Statut.ANNULEE)))
    return render(request, "espace/tableau.html", {
        "nb_a_venir": a_venir.count(),
        "nb_attente": Inscription.objects.filter(statut=Inscription.Statut.EN_ATTENTE,
                                                 activite__date_fin__gte=today).count(),
        "nb_30j": Inscription.objects.filter(cree_le__gte=timezone.now() - timedelta(days=30)).count(),
        "nb_messages": MessageContact.objects.filter(traite=False).count(),
        "prochaines": a_venir[:6],
        "dernieres": Inscription.objects.select_related("activite")[:8],
        "brouillons": Activite.objects.filter(statut=Activite.Statut.BROUILLON).a_venir()[:5],
    })


@staff
def calendrier(request):
    today = timezone.localdate()
    try:
        annee, mois = int(request.GET.get("a", today.year)), int(request.GET.get("m", today.month))
        premier = date(annee, mois, 1)
    except ValueError:
        premier = today.replace(day=1)
    semaines = calendar.Calendar(firstweekday=0).monthdatescalendar(premier.year, premier.month)
    debut, fin = semaines[0][0], semaines[-1][-1]
    acts = list(Activite.objects.filter(date_debut__lte=fin, date_fin__gte=debut).exclude(statut=Activite.Statut.ANNULE))
    grille = [[{"jour": j, "hors_mois": j.month != premier.month, "aujourdhui": j == today,
                "activites": [a for a in acts if a.date_debut <= j <= a.date_fin]} for j in sem] for sem in semaines]
    prec = (premier - timedelta(days=1)).replace(day=1)
    suiv = (premier + timedelta(days=32)).replace(day=1)
    return render(request, "espace/calendrier.html", {
        "grille": grille, "titre_mois": f"{MOIS[premier.month].capitalize()} {premier.year}",
        "prec": prec, "suiv": suiv, "jours": ["Lun", "Mar", "Mer", "Jeu", "Ven", "Sam", "Dim"],
        "liste": sorted(acts, key=lambda a: a.date_debut),
    })


@staff
def activites(request):
    filtre = request.GET.get("filtre", "a_venir")
    qs = Activite.objects.annotate(n=Count("inscriptions", filter=~Q(inscriptions__statut=Inscription.Statut.ANNULEE)))
    if filtre == "passees":
        qs = qs.passees().order_by("-date_debut")
    elif filtre == "brouillons":
        qs = qs.filter(statut=Activite.Statut.BROUILLON)
    elif filtre == "toutes":
        qs = qs.order_by("-date_debut")
    else:
        filtre, qs = "a_venir", qs.a_venir()
    return render(request, "espace/activites.html", {"activites": qs, "filtre": filtre})


@staff
def activite_form(request, pk=None):
    activite = get_object_or_404(Activite, pk=pk) if pk else None
    initial = {}
    if not activite and request.GET.get("date"):
        initial = {"date_debut": request.GET["date"], "date_fin": request.GET["date"]}
    form = ActiviteForm(request.POST or None, request.FILES or None, instance=activite, initial=initial)
    if request.method == "POST" and form.is_valid():
        obj = form.save()
        messages.success(request, f"« {obj.titre} » a été {'mise à jour' if activite else 'créée'}.")
        return redirect("espace:activite", pk=obj.pk)
    return render(request, "espace/activite_form.html", {"form": form, "activite": activite})


@staff
def activite_detail(request, pk):
    activite = get_object_or_404(Activite, pk=pk)
    statut = request.GET.get("statut", "")
    inscriptions = activite.inscriptions.all()
    if statut in Inscription.Statut.values:
        inscriptions = inscriptions.filter(statut=statut)
    compte = {s: activite.inscriptions.filter(statut=s).count() for s in Inscription.Statut.values}
    return render(request, "espace/activite_detail.html", {
        "activite": activite, "inscriptions": inscriptions, "statut": statut, "compte": compte,
        "statuts": Inscription.Statut.choices,
    })


@staff
@require_POST
def activite_dupliquer(request, pk):
    src = get_object_or_404(Activite, pk=pk)
    src.pk, src.slug, src.statut, src.mise_en_avant = None, "", Activite.Statut.BROUILLON, False
    src.titre = f"{src.titre} (copie)"
    src.save()
    messages.success(request, "Copie créée en brouillon. Ajustez les dates puis publiez-la.")
    return redirect("espace:activite_modifier", pk=src.pk)


@staff
def activite_supprimer(request, pk):
    activite = get_object_or_404(Activite, pk=pk)
    if request.method == "POST":
        titre = activite.titre
        activite.delete()
        messages.success(request, f"« {titre} » a été supprimée.")
        return redirect("espace:activites")
    return render(request, "espace/confirmer_suppression.html", {"activite": activite})


@staff
def export_csv(request, pk):
    activite = get_object_or_404(Activite, pk=pk)
    reponse = HttpResponse(content_type="text/csv; charset=utf-8")
    reponse["Content-Disposition"] = f'attachment; filename="inscriptions-{activite.slug}.csv"'
    reponse.write("﻿")  # BOM : Excel ouvre correctement les accents
    w = csv.writer(reponse, delimiter=";")
    w.writerow(["Référence", "Date d'inscription", "Prénom", "Nom", "E-mail", "Téléphone", "Structure",
                "Fonction", "Pays", "Statut", "Message", "Note interne"])
    for i in activite.inscriptions.order_by("cree_le"):
        w.writerow([i.reference, timezone.localtime(i.cree_le).strftime("%d/%m/%Y %H:%M"), i.prenom, i.nom, i.email,
                    i.telephone, i.organisation, i.fonction, i.pays, i.get_statut_display(), i.message, i.note_interne])
    return reponse


@staff
def inscriptions(request):
    qs = Inscription.objects.select_related("activite")
    q, statut = request.GET.get("q", "").strip(), request.GET.get("statut", "")
    if q:
        qs = qs.filter(Q(nom__icontains=q) | Q(prenom__icontains=q) | Q(email__icontains=q) |
                       Q(organisation__icontains=q) | Q(activite__titre__icontains=q))
    if statut in Inscription.Statut.values:
        qs = qs.filter(statut=statut)
    return render(request, "espace/inscriptions.html", {
        "inscriptions": qs[:300], "q": q, "statut": statut, "statuts": Inscription.Statut.choices})


@staff
def inscription_form(request, pk=None, activite_pk=None):
    if pk:
        inscription = get_object_or_404(Inscription, pk=pk)
    else:
        inscription = Inscription(activite=get_object_or_404(Activite, pk=activite_pk))
    form = InscriptionAdminForm(request.POST or None, instance=inscription)
    if request.method == "POST" and form.is_valid():
        doublon = Inscription.objects.filter(activite=inscription.activite, email__iexact=form.cleaned_data["email"]) \
            .exclude(pk=inscription.pk).exists()
        if doublon:
            form.add_error("email", "Cette adresse est déjà inscrite à cette activité.")
        else:
            ancien = Inscription.objects.filter(pk=inscription.pk).values_list("statut", flat=True).first()
            obj = form.save()
            messages.success(request, "Inscription enregistrée.")
            if obj.statut == Inscription.Statut.CONFIRMEE and ancien != Inscription.Statut.CONFIRMEE:
                messagerie.notifier_inscription_confirmee(obj, messagerie.base_url(request))
                messages.success(request, "Un e-mail de confirmation a été envoyé au participant.")
            return redirect("espace:activite", pk=inscription.activite_id)
    return render(request, "espace/inscription_form.html", {"form": form, "inscription": inscription})


@staff
@require_POST
def inscription_statut(request, pk):
    inscription = get_object_or_404(Inscription, pk=pk)
    nouveau = request.POST.get("statut")
    if nouveau in Inscription.Statut.values and nouveau != inscription.statut:
        inscription.statut = nouveau
        inscription.save(update_fields=["statut"])
        texte = f"{inscription.nom_complet} : {inscription.get_statut_display().lower()}."
        if nouveau == Inscription.Statut.CONFIRMEE:
            messagerie.notifier_inscription_confirmee(inscription, messagerie.base_url(request))
            texte += " Un e-mail de confirmation lui a été envoyé."
        messages.success(request, texte)
    suivant = request.POST.get("suivant", "")
    if suivant and url_has_allowed_host_and_scheme(suivant, allowed_hosts={request.get_host()}):
        return redirect(suivant)
    return redirect("espace:activite", pk=inscription.activite_id)


@staff
@require_POST
def inscription_supprimer(request, pk):
    inscription = get_object_or_404(Inscription, pk=pk)
    activite_pk = inscription.activite_id
    inscription.delete()
    messages.success(request, "Inscription supprimée.")
    return redirect("espace:activite", pk=activite_pk)


@staff
def messages_contact(request):
    return render(request, "espace/messages.html", {"liste": MessageContact.objects.all()[:200]})


@staff
@require_POST
def message_traite(request, pk):
    m = get_object_or_404(MessageContact, pk=pk)
    m.traite = not m.traite
    m.save(update_fields=["traite"])
    return redirect("espace:messages")


@staff
def parametres(request):
    p = Parametres.charger()
    form = ParametresForm(request.POST or None, request.FILES or None, instance=p)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Coordonnées mises à jour.")
        return redirect("espace:parametres")
    return render(request, "espace/parametres.html", {"form": form, "signature": p.signature_png})
