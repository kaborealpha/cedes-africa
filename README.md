# Site web CEDES Africa

Site vitrine du cabinet, avec agenda des formations et événements, inscription en ligne
et espace d'administration pour planifier les activités et suivre les inscriptions.

Projet Django indépendant (Django 5.1, Python 3.12+).

## Lancer le site sur votre ordinateur

```powershell
cd "C:\Users\UPJV\OneDrive\Bureau\CEDES AFRICA\site-web"
pip install -r requirements.txt
python manage.py migrate
python manage.py runserver
```

Puis ouvrir :

- le site : http://127.0.0.1:8000/
- l'espace admin : http://127.0.0.1:8000/espace-admin/

Un compte `admin` a déjà été créé dans la base locale. Changez son mot de passe
dès la première connexion (lien « Mot de passe » en bas du menu).
Pour créer un autre compte : `python manage.py createsuperuser`.

## Ce que permet l'espace admin

| Rubrique | Usage |
|---|---|
| Tableau de bord | Activités à venir, inscriptions à traiter, derniers inscrits |
| Calendrier | Vue mensuelle ; cliquer sur un jour pour y planifier une activité |
| Activités | Créer, modifier, dupliquer, annuler ou supprimer une formation, un atelier, un webinaire… |
| Inscriptions | Rechercher, changer le statut (en attente / confirmée / annulée), ajouter un inscrit à la main |
| Export | Liste des inscrits d'une activité au format CSV (s'ouvre dans Excel) |
| Messages | Demandes reçues via la page Contact |
| Affiches | Génération d'affiches publicitaires (PNG) à partir d'une activité |
| Campagnes | Envoi en masse par e-mail ou WhatsApp |
| Contacts | Liste de diffusion, import CSV, désabonnements |
| Réponses automatiques | Textes des e-mails envoyés après inscription et à la confirmation |
| Coordonnées du site | Téléphones, WhatsApp, e-mail, adresse, réseaux sociaux, adresse publique, réglages WhatsApp |

Une activité en **Brouillon** n'est pas visible sur le site. Les inscriptions se ferment
automatiquement à la date limite, quand les places sont épuisées ou quand l'activité a commencé.

## Communication

### Affiches
Espace admin › **Affiches** (ou bouton « Créer l'affiche » sur la fiche d'une activité).
L'affiche est remplie automatiquement avec les informations de l'activité : titre, dates, horaire,
lieu, formateur, programme, numéros d'inscription et QR code vers la page d'inscription.
Trois formats (carré, portrait, story), trois thèmes de couleurs, textes modifiables.
« Télécharger en PNG » produit l'image à publier ; « Utiliser comme visuel de l'activité »
l'affiche sur la page publique et permet de la joindre aux e-mails.
Le QR code utilise l'« Adresse publique du site » (Coordonnées du site) : à renseigner après la mise en ligne.

### Contacts
Les inscrits qui cochent « Je souhaite recevoir les annonces » sont ajoutés automatiquement.
On peut aussi importer un fichier CSV (prenom ; nom ; email ; telephone ; organisation) ou saisir
des contacts à la main. Chaque e-mail de campagne contient un lien de désabonnement.

### Campagnes (envoi en masse)
1. Créer la campagne (bouton « Annoncer » sur une activité pour un message pré-rempli).
2. Choisir le canal (e-mail ou WhatsApp) et les destinataires : tous les contacts abonnés,
   ou les inscrits d'une activité (par exemple pour envoyer le lien de connexion).
3. « Préparer la liste des destinataires », vérifier l'aperçu, envoyer un test.
4. Lancer l'envoi. Les e-mails partent en arrière-plan ; la page affiche la progression.

**WhatsApp** fonctionne de deux façons :
- *Envoi assisté* (par défaut, sans configuration) : pour chaque destinataire, le bouton
  « Ouvrir WhatsApp » ouvre la conversation avec le message personnalisé déjà écrit ;
  il suffit d'appuyer sur Envoyer. Restez sur quelques dizaines de messages par session
  et uniquement vers des personnes qui vous connaissent, pour ne pas faire bloquer le numéro.
- *Envoi automatique* : nécessite l'API officielle WhatsApp Business Cloud (Meta).
  1. Créer un compte Meta Business et une application sur developers.facebook.com, ajouter le produit WhatsApp.
  2. Enregistrer un numéro dédié (il ne peut plus être utilisé dans l'application WhatsApp classique).
  3. Créer et faire approuver des modèles de messages (catégorie Marketing pour les annonces,
     Utilitaire pour la confirmation d'inscription), en français :
     - campagnes : corps avec {{1}} = prénom et {{2}} = message ;
     - confirmation : {{1}} prénom, {{2}} activité, {{3}} dates, {{4}} référence.
  4. Renseigner `WHATSAPP_TOKEN` et `WHATSAPP_PHONE_ID` dans les variables d'environnement,
     puis le nom des modèles dans « Coordonnées du site ».
  Meta facture les conversations marketing selon le pays du destinataire.

### Réponses automatiques
- Accusé de réception : envoyé dès l'inscription sur le site (plus notification au cabinet).
- Confirmation de place : envoyée quand une inscription passe au statut « Confirmée ».
- Textes modifiables dans Espace admin › **Réponses automatiques**, avec bouton de test.
- Avec l'API WhatsApp configurée, un message WhatsApp de confirmation part aussi après l'inscription.

## E-mails

Chaque inscription envoie un récapitulatif au participant et une notification à l'adresse
renseignée dans « Coordonnées du site ». Tant qu'aucun serveur SMTP n'est configuré,
les e-mails s'affichent seulement dans la console. Voir `.env.example` pour la configuration.

## Mise en ligne (exemple : Render)

1. Déposer le dossier `site-web` dans un dépôt Git (GitHub).
2. Créer un service Web : commande de build `./build.sh`, commande de démarrage
   `gunicorn cedes.wsgi`.
3. Créer une base PostgreSQL et renseigner les variables d'environnement :
   `SECRET_KEY`, `DEBUG=False`, `ALLOWED_HOSTS`, `CSRF_TRUSTED_ORIGINS`, `DATABASE_URL`
   et, pour les e-mails, `EMAIL_HOST`, `EMAIL_HOST_USER`, `EMAIL_HOST_PASSWORD`, `DEFAULT_FROM_EMAIL`.
4. Une fois déployé, créer le compte administrateur depuis le shell Render :
   `python manage.py createsuperuser`.

**Attention aux visuels téléversés** : sur l'offre gratuite de Render, le disque est effacé
à chaque redéploiement. Pour conserver les affiches des activités, ajouter un disque persistant
(et définir `MEDIA_ROOT` sur ce disque) ou utiliser un service de stockage d'images.

## Organisation du code

```
cedes/            configuration (settings, urls)
activites/        modèles, formulaires, vues publiques et vues de l'espace admin
templates/public  pages du site
templates/espace  pages de l'espace admin
templates/emails  textes des e-mails
static/           CSS, logo
```

La commande `python manage.py exemple_formation` recrée la formation « Excel avancé » d'exemple.
