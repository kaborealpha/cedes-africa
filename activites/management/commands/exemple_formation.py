from datetime import date

from django.core.management.base import BaseCommand

from activites.models import Activite

EXEMPLES = [
    dict(
        slug="formation-excel-avance",
        titre="Formation en Excel avancé",
        type=Activite.Type.FORMATION,
        resume="Maîtriser les formules avancées, les tableaux croisés dynamiques, Power Query et les tableaux de bord "
               "pour analyser et présenter des données de suivi.",
        description=(
            "Cette formation s'adresse aux professionnels qui utilisent Excel au quotidien et souhaitent gagner "
            "en fiabilité et en rapidité dans le traitement de leurs données.\n\n"
            "Chaque séance alterne démonstrations et exercices sur des fichiers proches de situations réelles : "
            "bases de données d'enquête, suivi d'indicateurs, budgets de projets. Les participants repartent "
            "avec les fichiers d'exercices et leurs corrigés."
        ),
        objectifs="Utiliser les fonctions de recherche et les formules conditionnelles avancées\n"
                  "Synthétiser des données avec les tableaux croisés dynamiques\n"
                  "Importer et nettoyer des données avec Power Query\n"
                  "Construire un tableau de bord de suivi lisible et actualisable",
        programme="Formules avancées : RECHERCHEX, INDEX-EQUIV, SOMME.SI.ENS, fonctions logiques imbriquées\n"
                  "Tableaux croisés dynamiques : regroupements, segments, chronologies et graphiques croisés\n"
                  "Power Query : import, nettoyage et fusion de fichiers sans ressaisie\n"
                  "Tableaux de bord : indicateurs, graphiques dynamiques, mise en forme conditionnelle\n"
                  "Automatisation : initiation aux macros et à VBA",
        public_cible="Chargés de suivi-évaluation\nStatisticiens et analystes de données\n"
                     "Comptables et gestionnaires financiers\nGestionnaires de projets\nÉtudiants et chercheurs",
        prerequis="Connaître les bases d'Excel (saisie, formules simples, mise en forme).",
        date_debut=date(2027, 1, 18), date_fin=date(2027, 1, 22),
        horaire="18h30 – 20h30 (GMT)", modalite=Activite.Modalite.EN_LIGNE, lieu="Google Meet",
        formateur="Alphonse KABORE",
        formateur_titre="Analyste-statisticien, spécialisé en informatique décisionnelle",
        places=40, statut=Activite.Statut.PUBLIE, mise_en_avant=True,
    ),
    dict(
        slug="formation-collecte-mobile-kobotoolbox",
        titre="Collecte mobile de données avec KoboToolbox",
        type=Activite.Type.FORMATION,
        resume="Concevoir des questionnaires numériques, organiser la collecte sur smartphone, même hors connexion, "
               "et exploiter les données d'enquête avec KoboToolbox.",
        description=(
            "KoboToolbox est un outil de collecte de données très répandu dans les organisations humanitaires, "
            "les projets de développement et les équipes de recherche. Accessible gratuitement pour la plupart des "
            "usages, il permet de collecter des données sur smartphone ou tablette, y compris dans les zones sans "
            "connexion Internet.\n\n"
            "Cette formation pratique couvre tout le cycle d'une enquête : conception du questionnaire, "
            "déploiement auprès des enquêteurs, suivi de la collecte en temps réel, contrôle qualité et export "
            "des données pour l'analyse. Chaque participant construit et déploie son propre formulaire pendant "
            "la formation."
        ),
        objectifs="Créer et paramétrer un projet de collecte dans KoboToolbox\n"
                  "Concevoir un questionnaire avec logique de saut, contraintes et calculs\n"
                  "Maîtriser XLSForm pour les questionnaires complexes\n"
                  "Organiser la collecte hors ligne avec KoboCollect et suivre les équipes\n"
                  "Contrôler la qualité, valider et exporter les données vers Excel, SPSS ou Stata",
        programme="Prise en main : compte, interface, création et paramétrage d'un projet\n"
                  "Conception de formulaires : types de questions, logique de saut, contraintes et calculs\n"
                  "XLSForm : questionnaires avancés sous Excel (choix en cascade, groupes, répétitions)\n"
                  "Collecte sur le terrain : KoboCollect sur Android, mode hors ligne, gestion des enquêteurs\n"
                  "Gestion des données : validation, contrôle qualité, exports et rapports automatiques",
        public_cible="Chargés de suivi-évaluation\nSuperviseurs et enquêteurs de terrain\n"
                     "Statisticiens et chargés d'études\nÉquipes de projets d'ONG et d'institutions\n"
                     "Étudiants et chercheurs",
        prerequis="Savoir utiliser un ordinateur et un smartphone Android. Une connaissance de base d'Excel est utile.",
        date_debut=date(2027, 2, 8), date_fin=date(2027, 2, 12),
        horaire="18h30 – 20h30 (GMT)", modalite=Activite.Modalite.EN_LIGNE, lieu="Google Meet",
        formateur="Alphonse KABORE",
        formateur_titre="Analyste-statisticien, spécialisé en informatique décisionnelle",
        places=40, statut=Activite.Statut.PUBLIE, mise_en_avant=False,
    ),
]


class Command(BaseCommand):
    help = "Crée les formations d'exemple (Excel avancé, KoboToolbox). Les dates sont à ajuster dans l'espace admin."

    def add_arguments(self, parser):
        parser.add_argument("--si-vide", action="store_true",
                            help="Ne rien faire si au moins une activité existe déjà (utilisé au déploiement).")

    def handle(self, *args, **opts):
        if opts["si_vide"] and Activite.objects.exists():
            self.stdout.write("Des activités existent déjà : exemples non ajoutés.")
            return
        for donnees in EXEMPLES:
            donnees = dict(donnees)
            slug = donnees.pop("slug")
            obj, cree = Activite.objects.get_or_create(slug=slug, defaults=donnees)
            self.stdout.write(self.style.SUCCESS(("Créée" if cree else "Déjà présente") + f" : {obj.titre}"))
