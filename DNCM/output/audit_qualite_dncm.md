# Audit Automatisé de Qualité des Données — DNCM (MINFI Cameroun)

> Généré automatiquement par `src/etl_dncm.py` sur les sources brutes `BD_BCOGM` et `Collecte d_information.xlsx`.

---

## 1. Synthèse de Réconciliation & Intégrité

| Indicateur de contrôle | Valeur constatée | Statut |
| :--- | :---: | :---: |
| Lignes brutes Source A (`BD_BCOGM`) | **2,220** | ✅ 100 % conservées (2,220 lignes) |
| Lignes brutes Source B (`Collecte d_information`) | **829** | ✅ 100 % tracées (829 soumissions → 663 CM uniques) |
| Postes éclatés automatiquement (Source B) | **2,018** | ✅ Unnesting automatisé |
| Comptables-Matières uniques Source A (brut → normalisé) | **1,189 → 895** | ✅ **294 faux doublons** résolus |
| Comptables-Matières uniques Source B (brut → normalisé) | **730 → 662** | ✅ Dédoublonnage normalisé |
| Agents dont le cumul statique Excel était erroné | **154** | ✅ Recalculé dynamiquement |
| Rapprochements fiables inter-bases (Brigade ↔ Recensement) | **198** | ✅ Exportés dans `output/matching_cm_inter_bases.csv` |
| Postes vacants / sans CM désigné (`BD_BCOGM`) | **14** | ⚠️ Isolés via `Est_Poste_Vacant = True` |
| Postes sans acte dans `Comptable-matières` | **155** | ⚠️ Dont 85 avec mention d'acte dans `Autres (à préciser)` |
| Incohérences `Diplôme obtenu` vs `École de formation` | **96** | ⚠️ Signalées via `Alerte_Incoherence_Formation` |
| Agents en position `Retraité` (Source B) | **63 fiches (62 agents uniques)** | ⚠️ Alerte RH prioritaire |

---

## 2. Top 10 des Cumuls de Postes Recalculés (`BD_BCOGM`)

| Rang | Comptable-Matières (Normalisé) | Postes contrôlés | Régions | Départements | Diplôme | Niveau de risque |
| :---: | :--- | :---: | :---: | :---: | :---: | :--- |
| 1 | **AHMED MESSEME** | 28 | 1 | 1 | CFCM | Critique (>= 10 postes) |
| 2 | **SOFFO TCHOHO JONAS** | 26 | 1 | 1 | CFCM | Critique (>= 10 postes) |
| 3 | **BENA NICOLE** | 25 | 1 | 1 | CFCM | Critique (>= 10 postes) |
| 4 | **OLINGA NANA JEANNE MARIE** | 22 | 1 | 1 | CFCM | Critique (>= 10 postes) |
| 5 | **MAMOUDOU HAMADJODA** | 21 | 1 | 1 | CFCM | Critique (>= 10 postes) |
| 6 | **OMBOG NGOUMOU MARIEL** | 20 | 1 | 1 | CFCM | Critique (>= 10 postes) |
| 7 | **MEDJO ARYSTHIDE JOËL** | 19 | 1 | 1 | CFCM | Critique (>= 10 postes) |
| 8 | **DJIBRILLA MAHAMAT** | 19 | 1 | 1 | CFCM | Critique (>= 10 postes) |
| 9 | **MBAMA THERESE YVETTE** | 16 | 1 | 1 | CFCM | Critique (>= 10 postes) |
| 10 | **FESSAL BAOUHOU** | 15 | 1 | 1 | Aucun | Critique (>= 10 postes) |

---

## 3. Récapitulatif des Anomalies Détectées (`output/table_anomalies.csv`)

| Type d'anomalie | Nombre de cas |
| :--- | :---: |
| Poste sans acte réglementaire | 155 |
| Incohérence Diplôme vs École | 96 |
| Écart parsing multi-postes (> 1) | 66 |
| Agent en position Retraité recensé | 62 |
| Hyper-cumul critique (>= 10 postes) | 41 |
| Poste vacant / Sans CM désigné | 14 |

---

## 4. Intégrité Référentielle du Modèle en Étoile

| Relation (Clé étrangère → Clé primaire) | Statut | Clés orphelines |
| :--- | :---: | :---: |
| `Fact_Postes_Controles_Brigade.id_localisation -> Dim_Localisation.id_localisation` | **OK** | 0 |
| `Fact_Postes_Controles_Brigade.id_structure -> Dim_Structure.id_structure` | **OK** | 0 |
| `Fact_Postes_Controles_Brigade.id_cm -> Dim_ComptableMatieres.id_cm` | **OK** | 0 |
| `Fact_Postes_Controles_Brigade.id_ordonnateur -> Dim_Ordonnateur.id_ordonnateur` | **OK** | 0 |
| `Fact_Postes_Controles_Brigade.id_type_poste -> Dim_TypePoste.id_type_poste` | **OK** | 0 |
| `Fact_Recensement_Historique_CM.id_cm -> Dim_ComptableMatieres.id_cm` | **OK** | 0 |
| `Fact_Recensement_Historique_CM.id_localisation -> Dim_Localisation.id_localisation` | **OK** | 0 |
| `Fact_Recensement_Historique_CM.id_structure -> Dim_Structure.id_structure` | **OK** | 0 |
| `Fact_Postes_Recensement_Eclates.id_cm -> Dim_ComptableMatieres.id_cm` | **OK** | 0 |
| `Fact_Postes_Recensement_Eclates.id_localisation -> Dim_Localisation.id_localisation` | **OK** | 0 |
| `Fact_Postes_Recensement_Eclates.id_structure -> Dim_Structure.id_structure` | **OK** | 0 |

---

## 5. Taux de Complétude par Colonne — Source A (`BD_BCOGM`)

| Colonne source | Valeurs non nulles brutes | Valeurs utiles (hors bruit) | Taux de complétude utile |
| :--- | :---: | :---: | :---: |
| `Région` | 2220 / 2220 | 2220 / 2220 | 100.0 % |
| `Département` | 2216 / 2220 | 2216 / 2220 | 99.8 % |
| `Arrondissement` | 1816 / 2220 | 1816 / 2220 | 81.8 % |
| `Nom de la Structure` | 1886 / 2220 | 1885 / 2220 | 84.9 % |
| `Type de Structure` | 2220 / 2220 | 2220 / 2220 | 100.0 % |
| `Poste de gestion contrôlé (en toute lettre)` | 2199 / 2220 | 2198 / 2220 | 99.0 % |
| `Poste de comptabilité-matières` | 2199 / 2220 | 2198 / 2220 | 99.0 % |
| `Lieu` | 1675 / 2220 | 1675 / 2220 | 75.5 % |
| `Noms et Prénoms (ordonnateur)` | 2209 / 2220 | 2209 / 2220 | 99.5 % |
| `Matricule` | 1902 / 2220 | 1400 / 2220 | 63.1 % |
| `Qualité / Fonction` | 2110 / 2220 | 2071 / 2220 | 93.3 % |
| `Contact télephone` | 1646 / 2220 | 1331 / 2220 | 60.0 % |
| `Noms et Prénoms (comptable-matières)` | 2210 / 2220 | 2208 / 2220 | 99.5 % |
| `Nbre de poste occupés` | 2220 / 2220 | 2220 / 2220 | 100.0 % |
| `Intervalle de poste occupés` | 2220 / 2220 | 2220 / 2220 | 100.0 % |
| `Contact téléphonique` | 1930 / 2220 | 1772 / 2220 | 79.8 % |
| `Comptable-matières` | 2065 / 2220 | 2065 / 2220 | 93.0 % |
| `Autres (à préciser)` | 1161 / 2220 | 1053 / 2220 | 47.4 % |
| `Ecole/Institut de formation` | 1115 / 2220 | 1080 / 2220 | 48.6 % |
| `Diplôme obtenu` | 2220 / 2220 | 2220 / 2220 | 100.0 % |

---

## 6. Taux de Complétude par Colonne — Source B (`Collecte d_information`)

| Colonne source | Valeurs non nulles brutes | Valeurs utiles (hors bruit) | Taux de complétude utile |
| :--- | :---: | :---: | :---: |
| `REGION` | 829 / 829 | 829 / 829 | 100.0 % |
| `Types de sevirce` | 829 / 829 | 829 / 829 | 100.0 % |
| `Noms et Prénoms (Comptable-Matières)` | 829 / 829 | 827 / 829 | 99.8 % |
| `Administration d'origine` | 822 / 829 | 821 / 829 | 99.0 % |
| `Langue d'expression` | 829 / 829 | 829 / 829 | 100.0 % |
| `Sexe` | 829 / 829 | 829 / 829 | 100.0 % |
| `Téléphone/Adresse e-mail` | 796 / 829 | 786 / 829 | 94.8 % |
| `Bien vouloir lister les postes occupés suivant l'ordre des références` | 829 / 829 | 804 / 829 | 97.0 % |
| `Nombre de poste(s) occupé(s)` | 829 / 829 | 813 / 829 | 98.1 % |
| `Comptable-matières` | 829 / 829 | 829 / 829 | 100.0 % |
| `Ancienneté au poste` | 829 / 829 | 576 / 829 | 69.5 % |
| `Ecole/Institut de formation` | 829 / 829 | 829 / 829 | 100.0 % |
| `Position` | 829 / 829 | 829 / 829 | 100.0 % |
| `Bien vouloir joindre les photocopies des piéces solicitées` | 16 / 829 | 16 / 829 | 1.9 % |
