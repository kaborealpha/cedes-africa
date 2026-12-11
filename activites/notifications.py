import logging

from django.conf import settings
from django.core.mail import send_mail
from django.template.loader import render_to_string

from .models import Parametres

log = logging.getLogger(__name__)


def notifier_contact(message):
    p = Parametres.charger()
    if not p.email:
        return
    try:
        send_mail(f"Message du site : {message.objet}", render_to_string("emails/contact_admin.txt", {"m": message}),
                  settings.DEFAULT_FROM_EMAIL, [p.email])
    except Exception:
        log.exception("Échec d'envoi de la notification de contact")
