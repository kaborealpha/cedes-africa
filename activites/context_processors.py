from django.utils import timezone

from .models import Inscription, MessageContact, Parametres


def site(request):
    p = Parametres.charger()
    racine = (p.url_site or request.build_absolute_uri("/")).rstrip("/")
    ctx = {
        "parametres": p,
        "annee": timezone.localdate().year,
        "site_racine": racine,
        "url_canonique": racine + request.path,
    }
    if request.path.startswith("/espace-admin/") and request.user.is_authenticated and request.user.is_staff:
        ctx["nb_attente_global"] = Inscription.objects.filter(
            statut=Inscription.Statut.EN_ATTENTE, activite__date_fin__gte=timezone.localdate()).count()
        ctx["nb_messages_global"] = MessageContact.objects.filter(traite=False).count()
    return ctx
