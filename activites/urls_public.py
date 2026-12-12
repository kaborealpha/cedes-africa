from django.urls import path

from . import views_attestations as at
from . import views_public as v

app_name = "public"
urlpatterns = [
    path("", v.accueil, name="accueil"),
    path("le-cabinet/", v.cabinet, name="cabinet"),
    path("expertises/", v.expertises, name="expertises"),
    path("expertises/<slug:slug>/", v.expertise_detail, name="expertise"),
    path("formations-et-evenements/", v.activites, name="activites"),
    path("formations-et-evenements/<slug:slug>/", v.activite_detail, name="activite"),
    path("formations-et-evenements/<slug:slug>/inscription-enregistree/", v.inscription_merci, name="inscription_merci"),
    path("contact/", v.contact, name="contact"),
    path("desabonnement/<uuid:jeton>/", v.desabonnement, name="desabonnement"),
    path("sante/", v.sante, name="sante"),
    path("attestations/verifier/<uuid:code>/", at.verifier, name="attestation_verifier"),
]
