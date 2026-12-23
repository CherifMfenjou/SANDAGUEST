# Guide d'Atelier Module 9 : Analyse de Données Scientifiques avec Google Colab & Gemini

**Séminaire :** AI BOOST CAMP : SMART STUDENT 2.0 (AEFAS : Université de Yaoundé I, CUTI, 13 et 14 novembre 2026)  
**Fichier de données associé :** `donnees_exemple_module9.csv` (72 lignes, 6 villes camerounaises, 12 mois)

> **Note pédagogique :** Ce jeu de données synthétique mais calibré sur les ordres de grandeur agro-climatiques et énergétiques réels des 5 zones agro-écologiques du Cameroun est conçu pour démontrer comment un étudiant (même non informaticien !) peut analyser un fichier scientifique en quelques minutes grâce à **Google Colab** et **Google Gemini**.

***
## 1. Description des colonnes du fichier `donnees_exemple_module9.csv`

| Colonne | Type | Unité | Signification scientifique |
| : | : | : | : |
| `ville` | Texte | : | Ville camerounaise (`Yaoundé`, `Douala`, `Garoua`, `Bafoussam`, `Ngaoundéré`, `Maroua`) |
| `zone_agroecologique` | Texte | : | Grande zone agro-écologique du Cameroun |
| `mois_num` | Entier | 1 à 12 | Numéro du mois (1 = Janvier … 12 = Décembre) |
| `mois` | Texte | : | Nom du mois en français |
| `temperature_moy_c` | Décimal | °C | Température ambiante mensuelle moyenne |
| `pluviometrie_mm` | Entier | mm | Cumul mensuel des précipitations |
| `irradiation_solaire_kwh_m2_j` | Décimal | kWh/m²/j | Irradiation solaire globale horizontale journalière moyenne |
| `humidite_pct` | Entier | % | Humidité relative moyenne de l'air |
| `incidence_paludisme_p1000` | Décimal | ‰ | Incidence mensuelle simulée du paludisme (pour 1 000 habitants) |
| `rendement_pv_estime_pct` | Décimal | % | Rendement surfacique estimé d'un module photovoltaïque (tenant compte de la température et de l'harmattan) |

***
## 2. Pas-à-pas dans Google Colab (5 minutes)

1. Ouvrez **[colab.research.google.com](https://colab.research.google.com)** avec votre compte Google et cliquez sur **« Nouveau notebook »**.
2. Dans la barre latérale gauche, cliquez sur l'icône **Fichiers (📁)** puis sur **« Importer dans l'espace de stockage de la session »** et sélectionnez `donnees_exemple_module9.csv`.
3. Cliquez sur **« Générer avec l'IA »** (ou collez dans Gemini) les prompts structurés ci-dessous.

***
## 3. Prompts prêts à copier-coller pour la démonstration

### Prompt 1 : Chargement, contrôle qualité et bilan annuel par ville
```text
Agis comme un enseignant de Science des données en Python utilisant pandas dans Google Colab.
J'ai importé le fichier 'donnees_exemple_module9.csv' contenant les colonnes :
[ville, zone_agroecologique, mois_num, mois, temperature_moy_c, pluviometrie_mm, irradiation_solaire_kwh_m2_j, humidite_pct, incidence_paludisme_p1000, rendement_pv_estime_pct].

Écris un script Python propre et commenté qui :
1) Charge le CSV, vérifie qu'il y a bien 72 lignes et aucune valeur manquante ;
2) Construit un tableau récapitulatif annuel par ville attention aux règles physiques :
   - SOMME (sum) pour 'pluviometrie_mm' (cumul annuel en mm/an) et 'incidence_paludisme_p1000' ;
   - MOYENNE (mean) pour 'temperature_moy_c', 'irradiation_solaire_kwh_m2_j' et 'rendement_pv_estime_pct' ;
3) Trie le tableau par irradiation solaire décroissante et l'affiche proprement.
```

### Prompt 2 : Visualisation scientifique multi-panneaux (Qualité rapport/mémoire)
```text
À partir du DataFrame `df` déjà chargé depuis 'donnees_exemple_module9.csv', écris un script utilisant matplotlib et seaborn pour créer une figure à 2 graphiques côte à côte (figsize=(14, 5), dpi=150) :
- Graphique A (à gauche) : évolution mensuelle (mois_num de 1 à 12) de la pluviométrie (en mm) pour Yaoundé, Douala et Garoua (pour comparer le régime bimodal du Centre, monomodal côtier et soudano-sahélien) ;
- Graphique B (à droite) : nuage de points (scatterplot) de 'rendement_pv_estime_pct' en fonction de 'temperature_moy_c', coloré par 'ville', avec droite de tendance globale.
Ajoute des titres explicites en français, les unités sur les axes et une légende lisible.
```

### Prompt 3 : Analyse épidémiologique avec décalage temporel (Lag-1)
```text
En épidémiologie du paludisme, la pluie du mois m crée les gîtes larvaires qui augmentent l'incidence palustre au mois m+1.
Écris le code Python avec pandas et scipy.stats qui :
1) Trie les données par 'ville' et 'mois_num' ;
2) Crée une colonne 'pluie_mois_precedent' en utilisant `df.groupby('ville')['pluviometrie_mm'].shift(1)` (et explique pourquoi un simple shift sans groupby serait une erreur scientifique !) ;
3) Calcule et compare pour chaque ville le coefficient de corrélation de Pearson r (et sa p-value) entre l'incidence du paludisme et : (a) la pluie du même mois, (b) la pluie du mois précédent.
```

***
## 4. Points de vérification V.É.R.I.F. à souligner aux étudiants

1. **Somme vs Moyenne :** Si l'IA applique `.mean()` à toutes les colonnes numériques, elle affichera ~134 mm de pluie pour Yaoundé au lieu du cumul annuel réel de **1 615 mm/an**.
2. **Groupby avant Shift :** Sans `groupby('ville')`, la valeur décalée de janvier pour Douala prendrait la pluie de décembre de Yaoundé !
3. **Interprétation physique :** Bien que Garoua et Maroua reçoivent le plus de soleil, la chaleur (> 33 °C en mars-avril) et la poussière d'harmattan réduisent le rendement instantané des cellules en silicium par rapport au climat plus frais d'altitude à Ngaoundéré.
