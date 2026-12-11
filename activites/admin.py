from django.contrib import admin

from .models import Activite, Inscription, MessageContact, Parametres


class InscriptionInline(admin.TabularInline):
    model = Inscription
    extra = 0
    fields = ["prenom", "nom", "email", "telephone", "statut"]


@admin.register(Activite)
class ActiviteAdmin(admin.ModelAdmin):
    list_display = ["titre", "type", "date_debut", "statut", "nb_inscrits"]
    list_filter = ["type", "statut", "modalite"]
    search_fields = ["titre"]
    prepopulated_fields = {"slug": ["titre"]}
    inlines = [InscriptionInline]


@admin.register(Inscription)
class InscriptionAdmin(admin.ModelAdmin):
    list_display = ["nom_complet", "email", "activite", "statut", "cree_le"]
    list_filter = ["statut", "activite"]
    search_fields = ["nom", "prenom", "email", "organisation"]


admin.site.register(MessageContact)
admin.site.register(Parametres)
