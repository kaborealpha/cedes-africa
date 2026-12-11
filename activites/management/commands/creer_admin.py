import os

from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand


class Command(BaseCommand):
    help = ("Crée le compte administrateur à partir des variables DJANGO_SUPERUSER_USERNAME, "
            "DJANGO_SUPERUSER_EMAIL et DJANGO_SUPERUSER_PASSWORD, s'il n'existe pas encore.")

    def handle(self, *args, **opts):
        nom = os.environ.get("DJANGO_SUPERUSER_USERNAME")
        mdp = os.environ.get("DJANGO_SUPERUSER_PASSWORD")
        if not nom or not mdp:
            self.stdout.write("Variables DJANGO_SUPERUSER_* absentes : aucun compte créé.")
            return
        User = get_user_model()
        if User.objects.filter(username=nom).exists():
            self.stdout.write(f"Le compte « {nom} » existe déjà.")
            return
        User.objects.create_superuser(nom, os.environ.get("DJANGO_SUPERUSER_EMAIL", ""), mdp)
        self.stdout.write(self.style.SUCCESS(f"Compte administrateur « {nom} » créé."))
