"""Contenu des pages d'expertise (une page par domaine, pour le référencement)."""

EXPERTISES = [
    {
        "slug": "statistiques-et-enquetes",
        "icone": "bar-chart",
        "titre": "Statistiques et enquêtes",
        "titre_seo": "Enquêtes statistiques, échantillonnage et analyse de données",
        "meta": "CEDES Africa conçoit et réalise vos enquêtes : plan de sondage, questionnaires, collecte mobile "
                "(KoboToolbox, ODK, CSPro), apurement, pondération et analyse statistique.",
        "court": "Conception d'enquêtes, échantillonnage, collecte et analyse de données quantitatives et qualitatives.",
        "intro": [
            "Une enquête n'est utile que si ses résultats sont fiables. La qualité se joue dès la conception : "
            "définition de la population, choix de la méthode d'échantillonnage, formulation des questions, "
            "organisation de la collecte et contrôle des données.",
            "CEDES Africa accompagne les institutions, les projets et les organisations sur l'ensemble de la chaîne "
            "statistique, de l'enquête ménage à l'étude qualitative, en passant par les recensements ciblés et "
            "les enquêtes de satisfaction.",
        ],
        "points": ["Plans de sondage et calcul de taille d'échantillon",
                   "Conception et test des questionnaires",
                   "Collecte numérique sur smartphone (KoboToolbox, ODK, CSPro)",
                   "Formation et supervision des enquêteurs",
                   "Apurement, pondération et analyse statistique",
                   "Études qualitatives : entretiens, groupes de discussion, analyse thématique"],
        "livrables": ["Note méthodologique et plan de sondage", "Questionnaires et formulaires numériques",
                      "Base de données apurée et documentée", "Rapport d'analyse et tableaux de résultats"],
        "public": ["Ministères et services statistiques", "Projets et programmes de développement",
                   "ONG et organisations internationales", "Entreprises et organisations professionnelles"],
        "outils": "SPSS, Stata, R, Python, Excel, KoboToolbox, ODK, CSPro",
        "mots_cles": ["enquête", "kobo", "collecte", "statisti", "spss", "stata", "odk", "cspro", "échantillon"],
    },
    {
        "slug": "suivi-evaluation",
        "icone": "clipboard-check",
        "titre": "Suivi-évaluation",
        "titre_seo": "Suivi-évaluation de projets et programmes",
        "meta": "Cadres de résultats, indicateurs, études de référence, évaluations à mi-parcours et finales, "
                "systèmes de suivi : CEDES Africa accompagne vos projets en suivi-évaluation.",
        "court": "Dispositifs de suivi, cadres de résultats et évaluations de projets et programmes.",
        "intro": [
            "Le suivi-évaluation permet de savoir si un projet avance comme prévu, s'il produit les effets attendus "
            "et comment l'améliorer. Il repose sur des indicateurs bien définis, des données collectées "
            "régulièrement et des analyses partagées avec les équipes.",
            "Nous concevons des dispositifs de suivi adaptés à la taille et aux moyens de chaque projet, et nous "
            "réalisons des évaluations externes aux principales étapes d'une intervention : démarrage, "
            "mi-parcours et fin.",
        ],
        "points": ["Cadres logiques, théories du changement et cadres de mesure des résultats",
                   "Choix et documentation des indicateurs (fiches indicateurs)",
                   "Études de référence (baseline) et situations finales",
                   "Évaluations à mi-parcours et finales, analyse des effets",
                   "Mise en place de systèmes de suivi des indicateurs",
                   "Capitalisation et apprentissage"],
        "livrables": ["Cadre de résultats et plan de suivi-évaluation", "Fiches indicateurs",
                      "Rapports d'évaluation avec recommandations", "Tableaux de bord de suivi"],
        "public": ["Projets et programmes financés par les partenaires techniques et financiers",
                   "ONG nationales et internationales", "Administrations publiques", "Fondations"],
        "outils": "Excel, Power BI, KoboToolbox, SPSS, Stata, outils de gestion axée sur les résultats",
        "mots_cles": ["suivi", "évaluation", "indicateur", "excel", "tableau de bord", "kobo"],
    },
    {
        "slug": "evaluation-politiques-publiques",
        "icone": "landmark",
        "titre": "Évaluation des politiques publiques",
        "titre_seo": "Évaluation des politiques publiques et aide à la décision",
        "meta": "Évaluations ex ante et ex post, analyses coûts-efficacité et notes d'aide à la décision pour les "
                "administrations, les collectivités et les partenaires au développement.",
        "court": "Analyse de la pertinence, de l'efficacité et des effets des politiques et réformes.",
        "intro": [
            "Évaluer une politique publique, c'est répondre à des questions simples et exigeantes : la politique "
            "répond-elle au problème posé, atteint-elle ses objectifs, à quel coût et avec quels effets sur les "
            "populations concernées ?",
            "CEDES Africa mobilise des méthodes quantitatives et qualitatives pour produire des analyses "
            "rigoureuses et des recommandations utilisables par les décideurs.",
        ],
        "points": ["Évaluations ex ante (avant la mise en œuvre) et ex post",
                   "Analyse de la pertinence, de la cohérence, de l'efficacité et de l'efficience",
                   "Analyses coûts-efficacité et coûts-bénéfices",
                   "Analyse de la performance des programmes",
                   "Évaluation des effets sur les bénéficiaires",
                   "Notes de synthèse et d'aide à la décision"],
        "livrables": ["Rapport d'évaluation", "Note de synthèse pour les décideurs",
                      "Présentation des résultats aux parties prenantes", "Recommandations opérationnelles"],
        "public": ["Ministères et institutions publiques", "Collectivités territoriales",
                   "Partenaires techniques et financiers", "Organisations de la société civile"],
        "outils": "Méthodes mixtes, analyses statistiques et économétriques, entretiens et études de cas",
        "mots_cles": ["politique", "évaluation", "décision"],
    },
    {
        "slug": "data-science-intelligence-artificielle",
        "icone": "cpu",
        "titre": "Data science et intelligence artificielle",
        "titre_seo": "Data science, intelligence artificielle et tableaux de bord",
        "meta": "Modèles prédictifs, analyse de textes, tableaux de bord Power BI et Excel, automatisation avec R "
                "et Python : CEDES Africa valorise vos données.",
        "court": "Valorisation des données par la modélisation, l'apprentissage automatique et la visualisation.",
        "intro": [
            "Les organisations accumulent des données (enquêtes, registres, transactions, rapports) sans toujours "
            "en tirer parti. La data science permet d'en extraire des tendances, d'anticiper des évolutions et "
            "d'automatiser des traitements répétitifs.",
            "Nous privilégions des solutions compréhensibles et maintenables par vos équipes : un modèle utile est "
            "un modèle que l'on peut expliquer, vérifier et mettre à jour.",
        ],
        "points": ["Modèles prédictifs et de classification",
                   "Analyse de textes et de réponses ouvertes d'enquêtes",
                   "Tableaux de bord décisionnels (Power BI, Excel)",
                   "Automatisation de traitements avec R et Python",
                   "Nettoyage, intégration et structuration de données",
                   "Conseil sur l'usage responsable de l'intelligence artificielle"],
        "livrables": ["Modèles documentés et reproductibles", "Tableaux de bord interactifs",
                      "Scripts d'automatisation", "Formation des équipes à l'utilisation"],
        "public": ["Institutions publiques et services statistiques", "Projets et ONG",
                   "Entreprises", "Équipes de recherche"],
        "outils": "Python, R, Power BI, Excel, Power Query, SQL",
        "mots_cles": ["data", "excel", "power bi", "python", " r ", "tableau de bord", "intelligence"],
    },
    {
        "slug": "systemes-information",
        "icone": "database",
        "titre": "Systèmes d'information",
        "titre_seo": "Systèmes d'information, bases de données et plateformes de suivi",
        "meta": "Conception de bases de données, applications web et plateformes de collecte et de suivi en ligne, "
                "avec accompagnement à la prise en main.",
        "court": "Conception et déploiement de bases de données et d'outils numériques de gestion.",
        "intro": [
            "Un bon système d'information évite les fichiers dispersés, les doubles saisies et les chiffres "
            "contradictoires. Il centralise les données, les rend accessibles aux bonnes personnes et facilite "
            "la production des rapports.",
            "CEDES Africa conçoit des outils sur mesure, de la base de données simple à la plateforme web de "
            "suivi, en partant de vos processus réels et de vos contraintes (connexion, matériel, compétences).",
        ],
        "points": ["Analyse des besoins et des processus",
                   "Architecture et modélisation des données",
                   "Bases de données et applications web",
                   "Plateformes de collecte et de suivi en ligne",
                   "Intégration avec les outils existants (Excel, KoboToolbox)",
                   "Formation des utilisateurs et documentation"],
        "livrables": ["Cahier des charges", "Application ou base de données opérationnelle",
                      "Guide d'utilisation", "Formation et assistance au démarrage"],
        "public": ["Projets et programmes", "Administrations", "ONG et associations", "PME"],
        "outils": "Python, Django, PostgreSQL, Excel, KoboToolbox, Power BI",
        "mots_cles": ["système", "base de données", "plateforme", "kobo"],
    },
    {
        "slug": "formation-renforcement-capacites",
        "icone": "graduation",
        "titre": "Formation et renforcement de capacités",
        "titre_seo": "Formations Excel, KoboToolbox, Power BI, SPSS, Stata et suivi-évaluation",
        "meta": "Formations pratiques en Excel avancé, KoboToolbox, Power BI, SPSS, Stata, R, Python et "
                "suivi-évaluation, en ligne ou en présentiel, ouvertes ou sur mesure.",
        "court": "Formations pratiques pour les équipes techniques, en présentiel ou à distance.",
        "intro": [
            "Nos formations sont conçues par des praticiens pour des praticiens. Chaque session alterne courtes "
            "démonstrations et exercices sur des données proches de celles que les participants manipulent au "
            "quotidien.",
            "Nous proposons des sessions ouvertes à tous, en ligne ou en présentiel, ainsi que des programmes "
            "sur mesure pour les équipes d'une même organisation.",
        ],
        "points": ["Excel avancé : formules, tableaux croisés dynamiques, Power Query, tableaux de bord",
                   "Collecte mobile de données avec KoboToolbox et ODK",
                   "Power BI et visualisation de données",
                   "SPSS, Stata, R et Python pour l'analyse statistique",
                   "Suivi-évaluation axé sur les résultats",
                   "Programmes sur mesure pour les organisations"],
        "livrables": ["Supports de formation et fichiers d'exercices", "Exercices corrigés",
                      "Évaluation des acquis", "Attestation de participation"],
        "public": ["Chargés de suivi-évaluation", "Statisticiens et analystes", "Gestionnaires de projets",
                   "Étudiants et chercheurs"],
        "outils": "Excel, KoboToolbox, Power BI, SPSS, Stata, R, Python",
        "mots_cles": [],  # toutes les formations
    },
]

PAR_SLUG = {e["slug"]: e for e in EXPERTISES}
