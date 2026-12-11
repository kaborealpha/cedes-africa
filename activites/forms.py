from django import forms

from .models import Activite, Inscription, MessageContact, Parametres


class InscriptionForm(forms.ModelForm):
    consentement = forms.BooleanField(
        label="J'accepte que CEDES Africa utilise ces informations pour gérer mon inscription.",
        required=True,
    )

    class Meta:
        model = Inscription
        fields = ["prenom", "nom", "email", "telephone", "organisation", "fonction", "pays", "message",
                  "accepte_communications"]
        widgets = {"message": forms.Textarea(attrs={"rows": 3})}
        labels = {"accepte_communications": "Je souhaite recevoir par e-mail et WhatsApp les annonces des prochaines "
                                            "formations et événements de CEDES Africa (désabonnement possible à tout moment)."}

    def __init__(self, *args, activite=None, **kwargs):
        self.activite = activite
        super().__init__(*args, **kwargs)

    def clean_email(self):
        email = self.cleaned_data["email"].strip().lower()
        if self.activite and self.activite.inscriptions.filter(email__iexact=email).exists():
            raise forms.ValidationError("Une inscription existe déjà avec cette adresse pour cette activité.")
        return email

    def clean(self):
        data = super().clean()
        if self.activite and not self.activite.inscriptions_ouvertes:
            raise forms.ValidationError(self.activite.motif_fermeture)
        return data


class ContactForm(forms.ModelForm):
    class Meta:
        model = MessageContact
        fields = ["nom", "email", "telephone", "organisation", "objet", "message"]
        widgets = {"message": forms.Textarea(attrs={"rows": 6})}


class DateInput(forms.DateInput):
    input_type = "date"

    def __init__(self, **kwargs):
        super().__init__(format="%Y-%m-%d", **kwargs)


class ActiviteForm(forms.ModelForm):
    class Meta:
        model = Activite
        exclude = ["cree_le", "modifie_le"]
        widgets = {
            "date_debut": DateInput(),
            "date_fin": DateInput(),
            "date_limite": DateInput(),
            "description": forms.Textarea(attrs={"rows": 6}),
            "objectifs": forms.Textarea(attrs={"rows": 4}),
            "programme": forms.Textarea(attrs={"rows": 6}),
            "public_cible": forms.Textarea(attrs={"rows": 4}),
        }

    def clean(self):
        data = super().clean()
        debut, fin, limite = data.get("date_debut"), data.get("date_fin"), data.get("date_limite")
        if debut and fin and fin < debut:
            self.add_error("date_fin", "La date de fin doit être postérieure ou égale à la date de début.")
        if limite and fin and limite > fin:
            self.add_error("date_limite", "La date limite ne peut pas dépasser la fin de l'activité.")
        return data


class InscriptionAdminForm(forms.ModelForm):
    class Meta:
        model = Inscription
        fields = ["prenom", "nom", "email", "telephone", "organisation", "fonction", "pays", "message",
                  "statut", "note_interne"]
        widgets = {"message": forms.Textarea(attrs={"rows": 3})}


class ParametresForm(forms.ModelForm):
    class Meta:
        model = Parametres
        fields = "__all__"


# --- Communication ------------------------------------------------------------
from .models import Campagne, Contact, ModeleMessage  # noqa: E402


class ContactAdminForm(forms.ModelForm):
    class Meta:
        model = Contact
        fields = ["prenom", "nom", "email", "telephone", "organisation", "accepte_email", "accepte_whatsapp",
                  "desabonne"]

    def clean(self):
        data = super().clean()
        if not data.get("email") and not data.get("telephone"):
            raise forms.ValidationError("Renseignez au moins un e-mail ou un numéro de téléphone.")
        return data


class ImportContactsForm(forms.Form):
    fichier = forms.FileField(label="Fichier CSV",
                              help_text="Colonnes reconnues : prenom ; nom ; email ; telephone ; organisation "
                                        "(séparateur point-virgule ou virgule, export Excel « CSV UTF-8 »).")
    attestation = forms.BooleanField(
        label="J'atteste que ces personnes ont accepté de recevoir les communications de CEDES Africa.")


class CampagneForm(forms.ModelForm):
    class Meta:
        model = Campagne
        fields = ["titre", "canal", "cible", "activite", "sujet", "message", "joindre_affiche"]
        widgets = {"message": forms.Textarea(attrs={"rows": 9})}

    def clean(self):
        data = super().clean()
        if data.get("cible") in (Campagne.Cible.INSCRITS, Campagne.Cible.CONFIRMES) and not data.get("activite"):
            self.add_error("activite", "Choisissez l'activité dont vous voulez contacter les inscrits.")
        if data.get("canal") == Campagne.Canal.EMAIL and not data.get("sujet"):
            self.add_error("sujet", "L'objet est obligatoire pour un e-mail.")
        return data


class ModeleMessageForm(forms.ModelForm):
    class Meta:
        model = ModeleMessage
        fields = ["actif", "sujet", "corps"]
        widgets = {"corps": forms.Textarea(attrs={"rows": 12})}
