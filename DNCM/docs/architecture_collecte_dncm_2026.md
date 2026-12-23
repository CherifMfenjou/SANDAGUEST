# Architecture de Collecte Terrain 2026 — DNCM (MINFI Cameroun)

> **Objectif** : Industrialiser la collecte des données de la Direction de la Normalisation et de la Comptabilité-Matières (DNCM) afin d'**éliminer définitivement le découpage manuel** des postes multi-lignes et de connecter directement les **missions d'inventaire physique des biens et matériels 2026** (`mission_invetaire_2026`) au modèle décisionnel Power BI.

---

## 1. Diagnostic des limites actuelles de la collecte

L'analyse des deux sources historiques (`BD_BCOGM` et `Collecte d_information.xlsx`) met en évidence trois causes racines de perte de qualité et de charge manuelle :

1. **Saisie libre multi-postes dans une seule cellule** : dans l'ancien Google Forms, les comptables-matières saisissent tous leurs postes dans un champ texte multiligne (`1- Lycée... \n 2- Délégation...`), obligeant à un éclatement manuel ou par expressions régulières sujet aux césures de mots (`DEPART\nEMENTALE`).
2. **Absence de listes déroulantes fermées** : variantes orthographiques sur les régions (`EXTREME-NORD` vs `EXTRÊME-NORD`), les types de structures (`Service central` vs `Service Déconcentré` vs `CTD`), les noms complets de ministères au lieu des sigles officiels (`MINESEC`, `MINSANTE`, `MINFI`), et bruit de saisie (`RAS`, `/`, `//`, `T'as`, `Néant`).
3. **Absence de clé unique d'identification agent** : sans matricule solde ou téléphone normalisé obligatoire, 141 agents de la base Brigade avaient un cumul statique erroné à cause de simples variations d'espaces ou de casse.

---

## 2. Comparatif des solutions pour éliminer le découpage manuel des multi-postes

| Critère opérationnel DNCM | **KoboToolbox / ODK** *(Recommandé terrain)* | **JotForm** *(Déjà adopté pour 2026)* | **Google Forms** *(Existant historique)* |
| :--- | :--- | :--- | :--- |
| **Gestion native des multi-postes** | **Native (Repeat Groups)** : le formulaire génère automatiquement **2 onglets relationnels** (`Agent` et `Postes` liés par `_index` / `_parent_index`). Zéro éclatement manuel. | **Widget `Configurable List`** ou sous-formulaire répétable. Export dans 1 cellule structurée (séparateur `,` ou `\n`), facilement éclatée par Power Query M. | **Aucune** gestion native des groupes répétables. Oblige soit à soumettre 1 formulaire par poste, soit à utiliser un script Apps Script / Power Query M. |
| **Mode hors-ligne (zones enclavées / 10 régions)** | **Excellent** (application Android *KoboCollect / ODK Collect*, synchronisation différée dès retour réseau). | **Bon** (application *JotForm Mobile Forms* avec mode hors-ligne). | **Non supporté** (connexion internet obligatoire en continu). |
| **Listes en cascade (Région → Département → Arrondissement)** | **Natif** via fichier XLSForm (`choice_filter`). | **Possible** via widget *Dynamic Dropdowns* ou logique conditionnelle. | **Limité** (sections lourdes à maintenir pour 58 départements et 360 arrondissements). |
| **Pièces jointes (Actes, PV, Photos des biens)** | Photos compressées + PDF + géolocalisation GPS native. | Upload PDF/images + stockage Cloud / Google Drive intégré. | Upload Google Drive (nécessite un compte Google connecté). |
| **Coût & Souveraineté** | Gratuit (serveur humanitaire/ONG) ou **auto-hébergeable sur serveur MINFI / CENADI** (souveraineté totale). | Freemium (limites de soumissions/stockage ; forfait payant requis pour forte volumétrie nationale). | Gratuit (limites Google Workspace ; données hébergées chez Google). |
| **Connexion Power BI** | API REST directe (JSON/CSV) ou export Excel relationnel prêt à l'emploi. | Intégration native **JotForm → Google Sheets → Power BI** (quasi temps réel). | Intégration native **Google Forms → Google Sheets → Power BI**. |

### Recommandation stratégique DNCM
* **Pour le recensement national et les contrôles de la Brigade (`BD_BCOGM`)** : déployer **KoboToolbox (XLSForm)** avec *Repeat Group* pour les postes occupés et listes en cascade des 10 régions / 58 départements / 360 arrondissements.
* **Pour la campagne d'inventaire 2026 déjà amorcée sur JotForm (`mission_invetaire_2026`)** : conserver JotForm en le structurant proprement avec `Configurable List` (ou soumission par lot de biens) et un connecteur automatisé **JotForm → Google Sheets → Power BI**.
* **Si Google Forms est maintenu en transition** : adopter la règle stricte **« 1 soumission = 1 poste »** ou brancher directement le script Power Query M fourni dans `powerbi/power_query_m/02_eclatement_google_forms_direct.pq`.

---

## 3. Schéma de formulaire normalisé (Listes déroulantes fermées)

Pour supprimer les anomalies à la source, tous les formulaires DNCM (KoboToolbox, JotForm ou Google Forms) doivent imposer les règles de validation suivantes :

### Bloc A — Identification de l'Agent (Comptable-Matières)
| Champ | Type | Obligatoire | Règle de validation / Liste fermée |
| :--- | :--- | :---: | :--- |
| `Matricule_Solde_CM` | Texte | Non *(si contractuel)* | Regex `^[0-9]{6}-[A-Z]$` ou `^[A-Z0-9]{6,10}$` |
| `Nom_Prenoms_CM` | Texte | Oui | Majuscules forcées, minimum 5 caractères, sans chiffres |
| `Telephone_CM` | Téléphone | Oui | Regex camerounaise stricte : `^6[256789][0-9]{7}$` (9 chiffres) |
| `Sexe` | Liste fermée | Oui | `Masculin` \| `Féminin` |
| `Langue_Expression` | Liste fermée | Oui | `Français` \| `Anglais` |
| `Position_RH` | Liste fermée | Oui | `Actif` \| `Retraité` \| `En détachement` \| `Suspendu` |
| `Diplome_Obtenu` | Liste fermée | Oui | `CFCM` \| `ENAM` \| `Autre` \| `Aucun` |
| `Ecole_Formation` | Liste fermée *(conditionnelle)* | Si Diplôme ≠ `Aucun` | `CFCM` \| `ENAM` \| `Autre établissement (préciser)` |
| `Anciennete_Annees` | Entier | Oui | Min `0`, Max `45` (fini les saisies « 02 ans », « RAS ») |

### Bloc B — Groupe Répétable « Postes Occupés » *(1 bloc par poste)*
| Champ | Type | Obligatoire | Règle de validation / Liste fermée |
| :--- | :--- | :---: | :--- |
| `Region` | Liste fermée | Oui | `ADAMAOUA`, `CENTRE`, `EST`, `EXTRÊME-NORD`, `LITTORAL`, `NORD`, `NORD-OUEST`, `OUEST`, `SUD`, `SUD-OUEST` |
| `Departement` | Liste en cascade | Oui | Filtré automatiquement selon `Region` (58 départements officiels) |
| `Arrondissement` | Liste en cascade | Oui | Filtré automatiquement selon `Departement` (360 arrondissements) |
| `Type_Structure` | Liste fermée | Oui | `Service Central` \| `Service Déconcentré` \| `Établissement Public` \| `Collectivité Territoriale Décentralisée` \| `Projet / Programme` |
| `Sigle_Structure` | Liste fermée | Oui | Référentiel officiel MINFI (`MINFI`, `MINESEC`, `MINEDUB`, `MINSANTE`, `MINDDEVEL`, `MINESUP`, `MINTP`, `MINMAP`, `MINAT`, `MINJUSTICE`, `MINADER`, `MINEPIA`, `MINFOF`, `MINEE`, `MINHDU`, `MINPMEESA`, `MINPROFF`, `MINAS`, `MINJEC`, `MINSEP`, `MINTOUR`, `MINAC`, `MINCOM`, `MINPOSTEL`, `MINT`, `MINTRANS`, `MINTSS`, `MINRESI`, `MINREX`, `MINDEF`, `DGSN`, `PRC`, `SPM`, `CTD`, `EP`, `AUTRE`) |
| `Categorie_Poste` | Liste fermée | Oui | `Délégation Régionale`, `Délégation Départementale`, `Lycée / CES / CETIC`, `Commune / Communauté Urbaine`, `Hôpital / CMA / CSI`, `Direction Centrale / Sous-Direction`, `Université / Faculté / Grande École`, `Prison / Établissement Pénitentiaire`, `Autre Poste` |
| `Intitule_Poste_Complet` | Texte | Oui | Intitulé officiel en toutes lettres |
| `Actes_Reglementaires` | Cases à cocher multiples | Oui | `[ ] Acte de nomination`, `[ ] Acte de désignation`, `[ ] Fiche d'accréditation`, `[ ] PV de passation technique`, `[ ] Aucun acte` *(exclusif)* |
| `Nom_Ordonnateur` | Texte | Oui | Majuscules forcées |
| `Matricule_Ordonnateur` | Texte | Oui | Format matricule MINFI |
| `Qualite_Ordonnateur` | Texte / Liste | Oui | Ex. `Délégué Départemental`, `Proviseur`, `Maire`, `Directeur d'Hôpital` |
| `Telephone_Ordonnateur` | Téléphone | Oui | Regex `^6[256789][0-9]{7}$` |

---

## 4. Industrialisation de la collecte `mission_invetaire_2026` (JotForm)

URL du formulaire projet : `https://form.jotform.com/ambiserge/mission_invetaire_2026`

### 4.1 Structure recommandée des champs d'inventaire (alignée sur `Fact_Inventaire_Biens_2026`)

Le formulaire JotForm doit être découpé en **3 sections normalisées** afin d'alimenter sans retraitement la table `Fact_Inventaire_Biens_2026` déjà prête dans le modèle Power BI :

1. **Section 1 — En-tête de mission & Identification du poste**
   * `Date_Inventaire` (Date, valeur par défaut : date du jour)
   * `Region`, `Departement`, `Arrondissement`, `Lieu` (listes fermées)
   * `Type_Structure` & `Sigle_Structure` (listes fermées identiques à `Dim_Structure`)
   * `Poste_Gestion_Complet`
   * `Nom_Ordonnateur`, `Matricule_Ordonnateur`
   * `Nom_CM`, `Telephone_CM` *(clé de jointure automatique vers `Dim_ComptableMatieres`)*
2. **Section 2 — Recensement des biens et matériels** *(via widget `Configurable List` ou soumission par article)*
   * `Categorie_Bien` *(liste fermée nomenclature comptabilité-matières)* :
     * `Matériel informatique et bureautique`
     * `Mobilier de bureau et d'hébergement`
     * `Matériel roulant (Véhicules / Motos)`
     * `Matériel technique et scientifique`
     * `Matériel médical et hospitalier`
     * `Équipement électrique / Groupe électrogène`
     * `Bâtiments et infrastructures`
     * `Autres biens durables`
   * `Designation_Bien` (libellé précis : marque, modèle, numéro de série)
   * `Code_Patrimoine` (numéro d'immatriculation / code-barres / QR code DNCM)
   * `Quantite` (entier ≥ 1)
   * `Etat_Bien` *(liste fermée)* : `Bon` | `Passable` | `Hors service` | `À réformer`
   * `Valeur_Estimee_FCFA` (nombre entier, en Francs CFA)
   * `Observations` (localisation précise dans le bâtiment, affectataire, motif de réforme)
3. **Section 3 — Validation & Preuves**
   * Photo du bien / de la plaque d'inventaire (upload image)
   * Signature électronique de l'Ordonnateur et du Comptable-Matières (widget *Signature* JotForm)
   * Coordonnées GPS automatiques (widget *GPS Location* JotForm)

### 4.2 Flux automatisé `JotForm → Google Sheets → Power BI`

```mermaid
flowchart LR
    A["Équipes Terrain 10 Régions\n(JotForm mission_invetaire_2026)"] -->|"Soumission en ligne\nou Mobile Offline"| B["Plateforme JotForm\n(Validation & Photos)"]
    B -->|"Intégration native\nen temps réel"| C["Google Sheets\n(Onglet Brut_Inventaire_2026)"]
    C -->|"Connecteur Web / Google Sheets\nPower BI"| D["Power Query M\n(Normalisation & Jointure clés)"]
    D -->|"Actualisation planifiée\n(Power BI Service)"| E["Modèle Étoile DNCM\n(Fact_Inventaire_Biens_2026)"]
    E --> F["Dashboard Page 6\nSuivi Inventaire 2026"]
```

### 4.3 Procédure de mise en œuvre en 4 étapes
1. **Dans JotForm** : ouvrir `mission_invetaire_2026` → *Paramètres* → *Intégrations* → activer **Google Sheets** → créer le classeur `DNCM_Inventaire_2026_Live`.
2. **Dans Google Sheets** : partager le fichier en lecture via un compte de service MINFI (ou lien CSV publié en interne si environnement restreint).
3. **Dans Power BI Desktop** : utiliser la requête Power Query M fournie (`powerbi/power_query_m/03_connecteur_inventaire_2026_jotform.pq`) pour remplacer la source locale vide `Fact_Inventaire_Biens_2026.csv` par le flux Google Sheets.
4. **Dans Power BI Service** : programmer une actualisation automatique quotidienne (ex. 06h00 et 18h00 WAT) pour suivre l'avancement des missions d'inventaire région par région sans intervention manuelle.

