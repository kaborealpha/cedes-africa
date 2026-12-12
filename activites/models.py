from django.db import models
from django.urls import reverse
from django.utils import timezone
from django.utils.text import slugify


class Parametres(models.Model):
    """Coordonnées du cabinet, modifiables depuis l'espace admin (une seule ligne)."""
    telephone = models.CharField("Téléphone principal", max_length=40, blank=True, default="+226 72 30 98 23")
    telephone_2 = models.CharField("Téléphone secondaire", max_length=40, blank=True, default="+226 70 76 71 96")
    whatsapp = models.CharField("Numéro WhatsApp (chiffres uniquement, avec indicatif)", max_length=20, blank=True,
                                default="22672309823")
    email = models.EmailField("E-mail de contact", blank=True,
                              help_text="Reçoit aussi les notifications d'inscription et de contact.")
    adresse = models.CharField("Adresse", max_length=200, blank=True, default="Ouagadougou, Burkina Faso")
    facebook = models.URLField("Page Facebook", blank=True)
    linkedin = models.URLField("Page LinkedIn", blank=True)
    url_site = models.URLField("Adresse publique du site", blank=True,
                               help_text="Ex. : https://www.cedes-africa.com — utilisée dans les QR codes et les liens des messages.")
    indicatif = models.CharField("Indicatif téléphonique par défaut", max_length=5, default="226",
                                 help_text="Ajouté aux numéros saisis sans indicatif (ex. 226 pour le Burkina Faso).")
    wa_modele_campagne = models.CharField("Modèle WhatsApp pour les campagnes", max_length=100, blank=True,
                                          help_text="Nom du modèle approuvé par Meta. Variables : {{1}} prénom, {{2}} message.")
    wa_modele_inscription = models.CharField("Modèle WhatsApp de confirmation d'inscription", max_length=100,
                                             blank=True,
                                             help_text="Nom du modèle approuvé par Meta. Variables : {{1}} prénom, "
                                                       "{{2}} activité, {{3}} dates, {{4}} référence.")
    wa_langue = models.CharField("Langue des modèles WhatsApp", max_length=10, default="fr")
    signature_png = models.TextField("Signature (image encodée)", blank=True, editable=False)
    signataire_nom = models.CharField("Nom du signataire des attestations", max_length=120, blank=True,
                                      default="Alphonse KABORE")
    signataire_fonction = models.CharField("Fonction du signataire", max_length=120, blank=True,
                                           default="Directeur")
    ville_signature = models.CharField("Ville indiquée sur les attestations (« Fait à … »)", max_length=80,
                                       blank=True, default="Ouagadougou")
    google_verification = models.CharField(
        "Code de vérification Google Search Console", max_length=120, blank=True,
        help_text="Search Console › Ajouter une propriété › Balise HTML : copiez uniquement la valeur de content=\"…\".")

    class Meta:
        verbose_name = "paramètres du site"
        verbose_name_plural = "paramètres du site"

    def __str__(self):
        return "Paramètres du site"

    @classmethod
    def charger(cls):
        obj, _ = cls.objects.get_or_create(pk=1)
        return obj


class ActiviteQuerySet(models.QuerySet):
    def publiees(self):
        return self.filter(statut=Activite.Statut.PUBLIE)

    def a_venir(self):
        return self.filter(date_fin__gte=timezone.localdate())

    def passees(self):
        return self.filter(date_fin__lt=timezone.localdate())


class Activite(models.Model):
    class Type(models.TextChoices):
        FORMATION = "formation", "Formation"
        ATELIER = "atelier", "Atelier"
        WEBINAIRE = "webinaire", "Webinaire"
        SEMINAIRE = "seminaire", "Séminaire"
        CONFERENCE = "conference", "Conférence"

    class Modalite(models.TextChoices):
        PRESENTIEL = "presentiel", "Présentiel"
        EN_LIGNE = "en_ligne", "En ligne"
        HYBRIDE = "hybride", "Hybride (présentiel et en ligne)"

    class Statut(models.TextChoices):
        BROUILLON = "brouillon", "Brouillon (non visible)"
        PUBLIE = "publie", "Publié"
        ANNULE = "annule", "Annulé"

    titre = models.CharField(max_length=160)
    slug = models.SlugField(max_length=180, unique=True, blank=True,
                            help_text="Adresse de la page. Laisser vide pour la générer à partir du titre.")
    type = models.CharField(max_length=20, choices=Type.choices, default=Type.FORMATION)
    resume = models.CharField("Résumé", max_length=300, help_text="Une ou deux phrases, affichées dans les listes.")
    description = models.TextField(help_text="Présentation détaillée. Séparez les paragraphes par une ligne vide.")
    objectifs = models.TextField(blank=True, help_text="Un objectif par ligne.")
    programme = models.TextField(blank=True, help_text="Un module par ligne. Format conseillé : Titre du module : détail")
    public_cible = models.TextField("Public cible", blank=True, help_text="Un profil par ligne.")
    prerequis = models.CharField("Prérequis", max_length=300, blank=True)

    date_debut = models.DateField("Date de début")
    date_fin = models.DateField("Date de fin")
    horaire = models.CharField(max_length=80, blank=True, help_text="Ex. : 18h30 – 20h30 (GMT)")
    modalite = models.CharField("Modalité", max_length=20, choices=Modalite.choices, default=Modalite.EN_LIGNE)
    lieu = models.CharField(max_length=200, blank=True, help_text="Ex. : Google Meet, ou adresse de la salle")
    formateur = models.CharField("Formateur / intervenant", max_length=120, blank=True)
    formateur_titre = models.CharField("Titre de l'intervenant", max_length=200, blank=True)

    volume_horaire = models.PositiveSmallIntegerField("Volume horaire (heures)", null=True, blank=True,
                                                      help_text="Affiché sur les attestations. Ex. : 10")
    tarif = models.PositiveIntegerField("Tarif (FCFA)", null=True, blank=True,
                                        help_text="Laisser vide si non communiqué, 0 si gratuit.")
    places = models.PositiveIntegerField("Nombre de places", null=True, blank=True,
                                         help_text="Laisser vide pour un nombre illimité.")
    date_limite = models.DateField("Date limite d'inscription", null=True, blank=True)
    inscriptions_actives = models.BooleanField("Inscriptions en ligne ouvertes", default=True)

    image = models.ImageField("Visuel / affiche", upload_to="activites/", blank=True)
    statut = models.CharField(max_length=20, choices=Statut.choices, default=Statut.BROUILLON)
    mise_en_avant = models.BooleanField("Mettre en avant sur l'accueil", default=False)

    cree_le = models.DateTimeField(auto_now_add=True)
    modifie_le = models.DateTimeField(auto_now=True)

    objects = ActiviteQuerySet.as_manager()

    class Meta:
        ordering = ["date_debut"]
        verbose_name = "activité"

    def __str__(self):
        return self.titre

    def save(self, *args, **kwargs):
        if not self.slug:
            base = slugify(self.titre)[:160] or "activite"
            slug, i = base, 2
            while Activite.objects.filter(slug=slug).exclude(pk=self.pk).exists():
                slug, i = f"{base}-{i}", i + 1
            self.slug = slug
        super().save(*args, **kwargs)

    def get_absolute_url(self):
        return reverse("public:activite", args=[self.slug])

    # --- informations calculées ---
    @staticmethod
    def _lignes(texte):
        return [l.strip(" -•\t") for l in (texte or "").splitlines() if l.strip(" -•\t")]

    @property
    def objectifs_liste(self):
        return self._lignes(self.objectifs)

    @property
    def public_liste(self):
        return self._lignes(self.public_cible)

    @property
    def programme_liste(self):
        modules = []
        for ligne in self._lignes(self.programme):
            titre, _, detail = ligne.partition(":")
            modules.append({"titre": titre.strip(), "detail": detail.strip()})
        return modules

    @property
    def paragraphes(self):
        return [p.strip() for p in (self.description or "").split("\n\n") if p.strip()]

    @property
    def est_passee(self):
        return self.date_fin < timezone.localdate()

    @property
    def nb_jours(self):
        return (self.date_fin - self.date_debut).days + 1

    @property
    def nb_inscrits(self):
        return self.inscriptions.exclude(statut=Inscription.Statut.ANNULEE).count()

    @property
    def places_restantes(self):
        if self.places is None:
            return None
        return max(self.places - self.nb_inscrits, 0)

    @property
    def taux_remplissage(self):
        if not self.places:
            return None
        return min(round(self.nb_inscrits * 100 / self.places), 100)

    @property
    def inscriptions_ouvertes(self):
        today = timezone.localdate()
        if self.statut != self.Statut.PUBLIE or not self.inscriptions_actives:
            return False
        if self.date_limite and today > self.date_limite:
            return False
        if self.date_debut < today:
            return False
        if self.places is not None and self.places_restantes == 0:
            return False
        return True

    @property
    def motif_fermeture(self):
        if self.statut == self.Statut.ANNULE:
            return "Cette activité a été annulée."
        if self.est_passee:
            return "Cette activité est terminée."
        if self.places is not None and self.places_restantes == 0:
            return "Toutes les places ont été attribuées."
        return "Les inscriptions en ligne sont closes. Contactez-nous pour toute demande."


class Inscription(models.Model):
    class Statut(models.TextChoices):
        EN_ATTENTE = "en_attente", "En attente"
        CONFIRMEE = "confirmee", "Confirmée"
        ANNULEE = "annulee", "Annulée"

    activite = models.ForeignKey(Activite, on_delete=models.CASCADE, related_name="inscriptions")
    prenom = models.CharField("Prénom", max_length=80)
    nom = models.CharField(max_length=80)
    email = models.EmailField("E-mail")
    telephone = models.CharField("Téléphone / WhatsApp", max_length=40)
    organisation = models.CharField("Structure / organisation", max_length=150, blank=True)
    fonction = models.CharField(max_length=120, blank=True)
    pays = models.CharField(max_length=80, blank=True)
    message = models.TextField("Attentes ou questions", blank=True)
    accepte_communications = models.BooleanField("Accepte de recevoir les annonces", default=False)
    statut = models.CharField(max_length=20, choices=Statut.choices, default=Statut.EN_ATTENTE)
    note_interne = models.CharField("Note interne", max_length=255, blank=True)
    present = models.BooleanField("A suivi la formation", default=False)
    attestation_code = models.UUIDField("Code de vérification de l'attestation", null=True, blank=True,
                                        unique=True, editable=False)
    attestation_validee_le = models.DateTimeField("Attestation validée le", null=True, blank=True)
    attestation_envoyee_le = models.DateTimeField("Attestation envoyée le", null=True, blank=True)
    cree_le = models.DateTimeField("Date d'inscription", auto_now_add=True)

    class Meta:
        ordering = ["-cree_le"]
        constraints = [models.UniqueConstraint(fields=["activite", "email"], name="inscription_unique_par_email")]

    def __str__(self):
        return f"{self.prenom} {self.nom} — {self.activite}"

    @property
    def reference(self):
        return f"CED-{self.cree_le:%y}-{self.pk:04d}" if self.pk and self.cree_le else ""

    @property
    def nom_complet(self):
        return f"{self.prenom} {self.nom.upper()}"

    @property
    def numero_attestation(self):
        if not self.attestation_validee_le:
            return ""
        return f"ATT-{self.activite.date_debut:%Y}-{self.pk:04d}"

    @property
    def attestation_possible(self):
        return self.statut == self.Statut.CONFIRMEE and self.present


class MessageContact(models.Model):
    nom = models.CharField("Nom complet", max_length=120)
    email = models.EmailField("E-mail")
    telephone = models.CharField("Téléphone", max_length=40, blank=True)
    organisation = models.CharField(max_length=150, blank=True)
    objet = models.CharField(max_length=160)
    message = models.TextField()
    traite = models.BooleanField("Traité", default=False)
    cree_le = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-cree_le"]
        verbose_name = "message de contact"

    def __str__(self):
        return f"{self.nom} — {self.objet}"


# ---------------------------------------------------------------------------
# Communication : réponses automatiques, contacts, campagnes
# ---------------------------------------------------------------------------
import uuid  # noqa: E402

VARIABLES_AIDE = ("Variables disponibles : {prenom}, {nom}, {activite}, {dates}, {horaire}, {modalite}, "
                  "{lieu}, {reference}, {lien}, {telephone_cabinet}")


class ModeleMessage(models.Model):
    """Textes des e-mails automatiques, modifiables depuis l'espace admin."""
    INSCRIPTION_RECUE = "inscription_recue"
    INSCRIPTION_CONFIRMEE = "inscription_confirmee"
    ATTESTATION = "attestation"
    CODES = [(INSCRIPTION_RECUE, "Accusé de réception d'inscription"),
             (INSCRIPTION_CONFIRMEE, "Confirmation de place"),
             (ATTESTATION, "Envoi de l'attestation de participation")]

    DEFAUTS = {
        INSCRIPTION_RECUE: (
            "Votre inscription : {activite}",
            "Bonjour {prenom},\n\n"
            "Nous avons bien reçu votre inscription à « {activite} ».\n\n"
            "Dates : {dates}\nHoraire : {horaire}\nModalité : {modalite}\n\n"
            "Votre référence : {reference}\n\n"
            "Notre équipe vous contactera prochainement pour confirmer votre place.\n"
            "Détails de l'activité : {lien}\n\n"
            "Pour toute question : {telephone_cabinet}\n\n"
            "Cordialement,\nL'équipe CEDES Africa",
        ),
        INSCRIPTION_CONFIRMEE: (
            "Votre place est confirmée : {activite}",
            "Bonjour {prenom},\n\n"
            "Nous avons le plaisir de vous confirmer votre place pour « {activite} ».\n\n"
            "Dates : {dates}\nHoraire : {horaire}\nModalité : {modalite}\n\n"
            "Les informations de connexion ou d'accès vous seront communiquées avant le début de la session.\n\n"
            "Référence : {reference}\n\n"
            "Cordialement,\nL'équipe CEDES Africa",
        ),
        ATTESTATION: (
            "Votre attestation de participation : {activite}",
            "Bonjour {prenom},\n\n"
            "Merci pour votre participation à « {activite} » ({dates}).\n\n"
            "Vous trouverez ci-joint votre attestation de participation au format PDF.\n"
            "Son authenticité peut être vérifiée à tout moment à l'adresse suivante :\n{lien_attestation}\n\n"
            "Nous restons à votre disposition pour vos prochaines formations.\n\n"
            "Cordialement,\nL'équipe CEDES Africa",
        ),
    }

    code = models.CharField(max_length=40, choices=CODES, unique=True)
    actif = models.BooleanField("Envoi automatique activé", default=True)
    sujet = models.CharField("Objet de l'e-mail", max_length=200)
    corps = models.TextField("Texte du message", help_text=VARIABLES_AIDE)

    class Meta:
        verbose_name = "modèle de message"

    def __str__(self):
        return self.get_code_display()

    @classmethod
    def obtenir(cls, code):
        sujet, corps = cls.DEFAUTS[code]
        obj, _ = cls.objects.get_or_create(code=code, defaults={"sujet": sujet, "corps": corps})
        return obj


class Contact(models.Model):
    class Source(models.TextChoices):
        INSCRIPTION = "inscription", "Inscription en ligne"
        IMPORT = "import", "Import de fichier"
        MANUEL = "manuel", "Saisie manuelle"

    prenom = models.CharField("Prénom", max_length=80, blank=True)
    nom = models.CharField(max_length=80, blank=True)
    email = models.EmailField("E-mail", blank=True)
    telephone = models.CharField("Téléphone / WhatsApp", max_length=40, blank=True)
    organisation = models.CharField("Structure", max_length=150, blank=True)
    accepte_email = models.BooleanField("Accepte les e-mails", default=True)
    accepte_whatsapp = models.BooleanField("Accepte WhatsApp", default=True)
    desabonne = models.BooleanField("Désabonné", default=False)
    source = models.CharField(max_length=20, choices=Source.choices, default=Source.MANUEL)
    jeton = models.UUIDField(default=uuid.uuid4, unique=True, editable=False)
    cree_le = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["nom", "prenom"]

    def __str__(self):
        return self.nom_complet or self.email or self.telephone

    @property
    def nom_complet(self):
        return f"{self.prenom} {self.nom.upper()}".strip()


class Campagne(models.Model):
    class Canal(models.TextChoices):
        EMAIL = "email", "E-mail"
        WHATSAPP = "whatsapp", "WhatsApp"

    class Cible(models.TextChoices):
        CONTACTS = "contacts", "Tous les contacts abonnés"
        INSCRITS = "inscrits", "Inscrits d'une activité (hors annulés)"
        CONFIRMES = "confirmes", "Inscrits confirmés d'une activité"

    class Statut(models.TextChoices):
        BROUILLON = "brouillon", "Brouillon"
        PRETE = "prete", "Destinataires préparés"
        EN_COURS = "en_cours", "Envoi en cours"
        TERMINEE = "terminee", "Terminée"

    titre = models.CharField("Nom interne de la campagne", max_length=150)
    canal = models.CharField(max_length=20, choices=Canal.choices, default=Canal.EMAIL)
    cible = models.CharField("Destinataires", max_length=20, choices=Cible.choices, default=Cible.CONTACTS)
    activite = models.ForeignKey(Activite, on_delete=models.SET_NULL, null=True, blank=True,
                                 related_name="campagnes", verbose_name="Activité concernée",
                                 help_text="Obligatoire pour cibler des inscrits. Sinon, sert à ajouter le lien de l'activité.")
    sujet = models.CharField("Objet de l'e-mail", max_length=200, blank=True)
    message = models.TextField(help_text="Variables : {prenom}, {nom}, {activite}, {dates}, {lien}.")
    joindre_affiche = models.BooleanField("Joindre le visuel de l'activité (e-mail)", default=True)
    statut = models.CharField(max_length=20, choices=Statut.choices, default=Statut.BROUILLON)
    cree_le = models.DateTimeField(auto_now_add=True)
    envoyee_le = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ["-cree_le"]

    def __str__(self):
        return self.titre

    def compte(self):
        c = {s: 0 for s in Envoi.Statut.values}
        for row in self.envois.values("statut").annotate(n=models.Count("id")):
            c[row["statut"]] = row["n"]
        c["total"] = sum(c.values())
        return c


class Envoi(models.Model):
    class Statut(models.TextChoices):
        EN_ATTENTE = "en_attente", "En attente"
        ENVOYE = "envoye", "Envoyé"
        ECHEC = "echec", "Échec"
        IGNORE = "ignore", "Ignoré"

    campagne = models.ForeignKey(Campagne, on_delete=models.CASCADE, related_name="envois")
    contact = models.ForeignKey(Contact, on_delete=models.SET_NULL, null=True, blank=True)
    prenom = models.CharField(max_length=80, blank=True)
    nom = models.CharField(max_length=80, blank=True)
    email = models.EmailField(blank=True)
    telephone = models.CharField(max_length=40, blank=True)
    statut = models.CharField(max_length=20, choices=Statut.choices, default=Statut.EN_ATTENTE)
    erreur = models.CharField(max_length=255, blank=True)
    envoye_le = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ["nom", "prenom"]
