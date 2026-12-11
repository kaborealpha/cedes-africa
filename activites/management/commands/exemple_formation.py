from datetime import date

from django.core.management.base import BaseCommand

from activites.models import Activite


class Command(BaseCommand):
    help = "Crée la formation « Excel avancé » comme exemple (dates à ajuster dans l'espace admin)."

    def handle(self, *args, **opts):
        obj, cree = Activite.objects.get_or_create(
            slug="formation-excel-avance",
            defaults=dict(
                titre="Formation en Excel avancé",
                type=Activite.Type.FORMATION,
                resume="Maîtriser les formules avancées, les tableaux croisés dynamiques, Power Query et les tableaux de bord pour analyser et présenter des données de suivi.",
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
        )
        self.stdout.write(self.style.SUCCESS(("Créée" if cree else "Déjà présente") + f" : {obj.titre}"))
