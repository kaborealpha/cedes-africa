from django.contrib.auth import views as auth_views
from django.urls import path

from . import views_attestations as at
from . import views_com as c
from . import views_espace as v

app_name = "espace"
urlpatterns = [
    path("connexion/", auth_views.LoginView.as_view(template_name="espace/connexion.html",
                                                    redirect_authenticated_user=True), name="connexion"),
    path("deconnexion/", auth_views.LogoutView.as_view(), name="deconnexion"),
    path("mot-de-passe/", auth_views.PasswordChangeView.as_view(
        template_name="espace/mot_de_passe.html", success_url="/espace-admin/"), name="mot_de_passe"),

    path("", v.tableau, name="tableau"),
    path("calendrier/", v.calendrier, name="calendrier"),
    path("activites/", v.activites, name="activites"),
    path("activites/nouvelle/", v.activite_form, name="activite_nouvelle"),
    path("activites/<int:pk>/", v.activite_detail, name="activite"),
    path("activites/<int:pk>/modifier/", v.activite_form, name="activite_modifier"),
    path("activites/<int:pk>/dupliquer/", v.activite_dupliquer, name="activite_dupliquer"),
    path("activites/<int:pk>/supprimer/", v.activite_supprimer, name="activite_supprimer"),
    path("activites/<int:pk>/export.csv", v.export_csv, name="export_csv"),
    path("activites/<int:activite_pk>/inscriptions/ajouter/", v.inscription_form, name="inscription_ajouter"),

    path("inscriptions/", v.inscriptions, name="inscriptions"),
    path("inscriptions/<int:pk>/modifier/", v.inscription_form, name="inscription_modifier"),
    path("inscriptions/<int:pk>/statut/", v.inscription_statut, name="inscription_statut"),
    path("inscriptions/<int:pk>/supprimer/", v.inscription_supprimer, name="inscription_supprimer"),

    path("messages/", v.messages_contact, name="messages"),
    path("messages/<int:pk>/traite/", v.message_traite, name="message_traite"),
    path("parametres/", v.parametres, name="parametres"),

    path("affiches/", c.affiches, name="affiches"),
    path("affiches/<int:pk>/", c.affiche, name="affiche"),
    path("affiches/<int:pk>/enregistrer/", c.affiche_enregistrer, name="affiche_enregistrer"),

    path("contacts/", c.contacts, name="contacts"),
    path("contacts/nouveau/", c.contact_form, name="contact_nouveau"),
    path("contacts/<int:pk>/", c.contact_form, name="contact_modifier"),
    path("contacts/<int:pk>/supprimer/", c.contact_supprimer, name="contact_supprimer"),
    path("contacts/importer/", c.contacts_import, name="contacts_import"),
    path("contacts/export.csv", c.contacts_export, name="contacts_export"),

    path("campagnes/", c.campagnes, name="campagnes"),
    path("campagnes/nouvelle/", c.campagne_form, name="campagne_nouvelle"),
    path("campagnes/<int:pk>/", c.campagne_detail, name="campagne"),
    path("campagnes/<int:pk>/modifier/", c.campagne_form, name="campagne_modifier"),
    path("campagnes/<int:pk>/preparer/", c.campagne_preparer, name="campagne_preparer"),
    path("campagnes/<int:pk>/lancer/", c.campagne_lancer, name="campagne_lancer"),
    path("campagnes/<int:pk>/test/", c.campagne_test, name="campagne_test"),
    path("campagnes/<int:pk>/supprimer/", c.campagne_supprimer, name="campagne_supprimer"),
    path("envois/<int:pk>/marquer/", c.envoi_marquer, name="envoi_marquer"),

    path("reponses-automatiques/", c.reponses_auto, name="reponses_auto"),

    path("inscriptions/<int:pk>/presence/", at.presence, name="presence"),
    path("inscriptions/<int:pk>/attestation.pdf", at.attestation_pdf, name="attestation_pdf"),
    path("inscriptions/<int:pk>/attestation/valider/", at.attestation_valider, name="attestation_valider"),
    path("activites/<int:pk>/attestations/valider/", at.attestations_valider_tous, name="attestations_valider_tous"),
    path("activites/<int:pk>/attestations.zip", at.attestations_zip, name="attestations_zip"),
    path("activites/<int:pk>/emargement.pdf", at.emargement, name="emargement"),
    path("reponses-automatiques/<str:code>/test/", c.reponse_test, name="reponse_test"),
]
