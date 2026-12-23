# Chapitre 5 — Modèle de données conceptuel et logique

Le DDL exécutable est [`sql/schema.sql`](../sql/schema.sql) (version 2.1, **20 tables** : les 18 tables du socle plus `creneau_horaire` et `seance_edt` pour l'éditeur manuel d'emploi du temps), avec [`sql/seed_parametrage.sql`](../sql/seed_parametrage.sql).

La version 1.0 du modèle (87 tables, colonnes de synchronisation partout, RBAC atomique, tenues, SMS) a été **simplifiée** : un poste unique, un rôle par utilisateur, tuteur porté sur la fiche élève, moyennes calculées à la volée, journal de caisse toujours immuable. Le texte ci-dessous décrit encore la logique métier ; en cas d'écart, le fichier SQL fait foi.

---

## 5.1 Principes de conception du modèle

### 5.1.1 Les dix décisions structurantes

| Réf | Décision | Justification |
|---|---|---|
| MD-01 | **Double identifiant** : clé primaire technique `id` de type ULID/UUIDv7 (texte de 26 à 36 caractères, monotone dans le temps) + identifiant métier lisible (`matricule`, `numero_recu`) | La clé technique permet la création sur plusieurs nœuds sans collision et sans aller-retour réseau ; l'identifiant métier reste court, lisible et prononçable au guichet |
| MD-02 | **Séparation Élève / Inscription** : l'élève est intemporel, l'inscription est annuelle | Un élève qui redouble, part et revient conserve un dossier unique et un matricule immuable (RG-100) |
| MD-03 | **Les notes appartiennent à l'élève et à la matière, pas à la classe** | Une mutation de classe en cours d'année ne fait perdre aucune note (RG-121) |
| MD-04 | **Journal financier en ajout seul** : `ecriture_caisse` est immuable, protégée par triggers ; la correction est une écriture liée de sens inverse | Aucune fuite de recette possible, piste d'audit incontestable (RG-213, RG-214) |
| MD-05 | **Montants en entiers de FCFA**, notes en **entiers de centièmes** | Élimination totale des erreurs de flottants ; les totaux bouclent toujours à l'unité près (RT-05, RT-06) |
| MD-06 | **Données calculées systématiquement reconstructibles** : les tables de moyennes et de rangs sont des caches matérialisés, jamais la source de vérité | Un recalcul complet est toujours possible après correction d'une note (RT-07) |
| MD-07 | **Paramétrage versionné avec date d'effet** : coefficients, grilles de frais, rubriques de paie | Un bulletin ou une fiche de paie réédité des années plus tard est identique à l'original (RG-007) |
| MD-08 | **Colonnes de synchronisation sur toute table réplicable** : `site_origine`, `version_ligne`, `maj_le`, `maj_par`, `supprime_le` | Synchronisation différentielle, détection de conflit et suppression logique uniformes |
| MD-09 | **Aucune suppression physique** de donnée métier : suppression logique par `supprime_le` ou changement de statut | Préservation de l'historique et de la piste d'audit (RG-108, RG-405) |
| MD-10 | **Cloisonnement par année scolaire** sur toutes les tables transactionnelles | Isolation stricte des exercices, possibilité de travailler sur N et N+1 simultanément (RG-002) |

### 5.1.2 Colonnes techniques communes

Toute table réplicable porte les colonnes suivantes :

| Colonne | Type | Rôle |
|---|---|---|
| `id` | TEXT (ULID) | Clé primaire technique, générée localement, triable chronologiquement |
| `site_origine` | TEXT | Code du nœud créateur (`A` = poste principal, `B` = poste de secours) — garantit l'unicité multi-nœuds |
| `cree_le` / `cree_par` | TEXT / TEXT | Horodatage UTC ISO-8601 et identifiant de l'utilisateur créateur |
| `maj_le` / `maj_par` | TEXT / TEXT | Dernière modification : base de la synchronisation différentielle |
| `version_ligne` | INTEGER | Compteur incrémenté à chaque modification : détection de conflit par comparaison de versions |
| `supprime_le` / `supprime_par` | TEXT / TEXT | Suppression logique (NULL = actif) |
| `sync_etat` | TEXT | `LOCAL`, `EN_ATTENTE`, `SYNCHRONISE`, `CONFLIT` |

---

## 5.2 Modèle conceptuel de données (MCD)

### 5.2.1 Vue d'ensemble par domaine

Le modèle est organisé en **9 domaines** faiblement couplés. Les dépendances entre domaines sont volontairement orientées vers le socle, ce qui autorise un développement par lots (chapitre 7).

```
 ┌──────────────────────────────────────────────────────────────────────────┐
 │ D0 · SOCLE            etablissement · site · annee_scolaire · sequence   │
 │                       niveau · classe · domaine_apc · matiere            │
 │                       matiere_niveau · parametre · compteur_serie        │
 └────────────┬──────────────────────────────────────────────┬──────────────┘
              │                                              │
 ┌────────────▼───────────────┐              ┌───────────────▼──────────────┐
 │ D1 · SCOLARITÉ             │              │ D5 · RESSOURCES HUMAINES     │
 │ eleve · tuteur             │              │ agent · contrat              │
 │ eleve_tuteur · inscription │              │ affectation · creneau        │
 │ inscription_piece          │              │ seance · emargement          │
 │ mutation_classe            │              │ absence_agent · conge        │
 │ campagne_dotation          │              └───────────┬──────────────────┘
 │ dotation · stock_uniforme  │                          │
 └──────┬──────────────┬──────┘              ┌───────────▼──────────────────┐
        │              │                     │ D6 · PAIE                    │
 ┌──────▼──────────────▼─────┐               │ rubrique_paie · cycle_paie   │
 │ D2 · FINANCE              │               │ bulletin_paie · ligne_paie   │
 │ poste_frais · regime_tarif│               │ avance_pret · echeance_pret  │
 │ grille_frais · facture    │               └──────────────────────────────┘
 │ ligne_facture · echeancier│
 │ remise · session_caisse   │               ┌──────────────────────────────┐
 │ ecriture_caisse (immuable)│               │ D7 · SÉCURITÉ ET AUDIT       │
 │ imputation · avoir        │               │ utilisateur · role           │
 │ sortie_caisse · arrete    │               │ permission · role_permission │
 └──────┬────────────────────┘               │ utilisateur_role · session   │
        │                                    │ journal_audit (chaîné)       │
 ┌──────▼────────────────────┐               └──────────────────────────────┘
 │ D3 · ÉVALUATION           │
 │ type_evaluation           │               ┌──────────────────────────────┐
 │ fiche_notes · evaluation  │               │ D8 · SYNCHRONISATION         │
 │ note · note_historique    │               │ evenement_sortie (outbox)    │
 │ moyenne_matiere           │               │ session_sync · conflit_sync  │
 │ moyenne_generale          │               │ lot_echange (Mode A)         │
 │ bulletin_edition          │               │ notification · gabarit_notif │
 │ conseil_classe · decision │               │ file_impression              │
 └──────┬────────────────────┘               └──────────────────────────────┘
        │
 ┌──────▼────────────────────┐               ┌──────────────────────────────┐
 │ D4 · VIE SCOLAIRE         │               │ D9 · ANALYTIQUE              │
 │ absence · retard          │               │ score_impaye · alerte_eleve  │
 │ incident · sanction       │               │ anomalie_note · sceau_jour   │
 │ fait_positif              │               │ indicateur_journalier        │
 └───────────────────────────┘               └──────────────────────────────┘
```

### 5.2.2 Entités principales et cardinalités

**Domaine D0 — Socle**

| Entité | Description | Relations |
|---|---|---|
| `etablissement` | Identité de l'établissement, en-têtes officiels, signataires, logo, cachet | 1 — N `annee_scolaire` |
| `site` | Nœud d'exécution (poste principal, poste de secours) ; porte le préfixe de numérotation | 1 — N sur toutes tables via `site_origine` |
| `annee_scolaire` | Exercice annuel, statut, dates | 1 — N `sequence`, `classe`, `inscription`, … |
| `sequence` | 6 séquences, rattachées à un trimestre (1 à 3), dates et statut | 1 — N `fiche_notes` |
| `niveau` | 6ᵉ … 3ᵉ / Form 1 … 5, ordre, cycle, sous-système | 1 — N `classe`, 1 — N `matiere_niveau` |
| `classe` | Division d'un niveau, capacité **indicative**, professeur titulaire | 1 — N `inscription`, 1 — N `creneau` |
| `domaine_apc` | Domaine de compétences APC, ordre d'affichage sur le bulletin | 1 — N `matiere` |
| `matiere` | Discipline, barème, libellés bilingues | 1 — N `matiere_niveau`, 1 — N `affectation` |
| `matiere_niveau` | **Coefficient et barème par niveau, avec date d'effet** | N — 1 `matiere`, N — 1 `niveau` |
| `parametre` | Paramètre clé/valeur typé, avec date d'effet et portée | — |
| `compteur_serie` | Compteurs séquentiels verrouillés (matricules, reçus, numéros de pièces) par série et par site | — |

**Domaine D1 — Scolarité**

| Entité | Description | Relations |
|---|---|---|
| `eleve` | Personne physique, matricule immuable, identité, photo | 1 — N `inscription`, N — N `tuteur` |
| `tuteur` | Parent ou tuteur légal, **mutualisé entre fratries** | N — N `eleve` via `eleve_tuteur` |
| `eleve_tuteur` | Lien avec rôle, lien de parenté, indicateur de contact principal | — |
| `inscription` | Élève × année × niveau × classe × régime tarifaire, type et statut | 1 — N `echeancier_ligne`, 1 — N `inscription_piece` |
| `inscription_piece` | Pièce du dossier : requise, fournie, dispensée, date | N — 1 `inscription` |
| `mutation_classe` | Historique des changements de classe, daté et motivé | N — 1 `inscription` |
| `campagne_dotation` | Campagne d'uniformes : quota paramétrable, critère, période | 1 — N `dotation` |
| `dotation` | Bénéficiaire avec **rang d'éligibilité atomique**, statut, remise physique | N — 1 `campagne_dotation`, N — 1 `eleve` |
| `stock_uniforme` / `mouvement_stock` | Stock par taille, entrées et sorties | — |

**Domaine D2 — Finance**

| Entité | Description | Relations |
|---|---|---|
| `poste_frais` | Nature de frais, priorité d'imputation, caractère obligatoire | 1 — N `grille_frais` |
| `regime_tarifaire` | Normal, redoublant, fratrie, cas social… | 1 — N `grille_frais` |
| `grille_frais` | Montant par poste × niveau × section × régime, **avec date d'effet** | — |
| `echeancier_ligne` | **Ce que doit l'élève** : poste, tranche, montant dû, échéance, montant réglé | N — 1 `inscription` |
| `remise` | Réduction validée avec motif ; jamais un encaissement | N — 1 `inscription` |
| `session_caisse` | Session d'un caissier : fonds initial, arrêté, écart justifié | 1 — N `ecriture_caisse` |
| `ecriture_caisse` | **Écriture immuable et chaînée** : encaissement, contre-passation, remboursement, sortie | 1 — N `imputation` |
| `imputation` | Ventilation d'une écriture sur les lignes d'échéancier | N — 1 `ecriture_caisse`, N — 1 `echeancier_ligne` |
| `avoir` | Trop-perçu au crédit de l'élève, imputable ultérieurement | N — 1 `eleve` |
| `arrete_caisse` | Arrêté quotidien signé, avec sceau d'intégrité | N — 1 `session_caisse` |

**Domaine D3 — Évaluation**

| Entité | Description | Relations |
|---|---|---|
| `type_evaluation` | Interrogation, devoir, travail pratique, évaluation séquentielle, avec poids | 1 — N `evaluation` |
| `fiche_notes` | Classe × matière × séquence, statut du cycle de vie, enseignant responsable | 1 — N `evaluation` |
| `evaluation` | Épreuve datée au sein d'une fiche, barème et poids effectifs | 1 — N `note` |
| `note` | Valeur en centièmes ou valeur spéciale (`ABS`, `ABJ`, `DISP`, `NN`), canal de saisie | N — 1 `evaluation`, N — 1 `eleve` |
| `note_historique` | Toutes les valeurs antérieures d'une note, avec auteur et motif | N — 1 `note` |
| `moyenne_matiere` | **Cache** : moyenne, rang matière, appréciation, par élève × matière × période | reconstructible |
| `moyenne_generale` | **Cache** : moyenne générale, total de points, rang, mention, par élève × période | reconstructible |
| `bulletin_edition` | Édition archivée : numéro d'édition, PDF, empreinte, signature, statut de publication | N — 1 `inscription` |
| `conseil_classe` / `decision_eleve` | Conseil, appréciations, distinctions, décision de fin d'année | — |

**Domaines D4 à D9** : voir le dictionnaire de données complet dans [`sql/schema.sql`](../sql/schema.sql), chaque table étant commentée à sa création.

L'éditeur manuel d'emploi du temps (RG-411) ajoute deux tables livrées : `creneau_horaire` (plages de la semaine, y compris les pauses) et `seance_edt` (un cours par classe, jour et créneau, lié à une `affectation`). Unicité `(classe_id, jour, creneau_id)`. Le conflit enseignant (même agent, même jour, même créneau, autre classe) est contrôlé par le service, pas par une contrainte SQL.

---

## 5.3 Modèle logique de données (MLD) — tables critiques

Cette section détaille les six tables dont la moindre erreur de conception serait coûteuse à corriger en production.

### 5.3.1 `eleve` — le référentiel intemporel

| Colonne | Type | Contraintes | Commentaire |
|---|---|---|---|
| `id` | TEXT | PK | ULID |
| `matricule` | TEXT | UNIQUE NOT NULL | `CPBN-AA-NNNN`, **immuable** (RG-101) |
| `nom` | TEXT | NOT NULL | Majuscules normalisées |
| `prenoms` | TEXT | NOT NULL | |
| `sexe` | TEXT | CHECK IN ('M','F') | |
| `date_naissance` | TEXT | NOT NULL, format ISO | |
| `lieu_naissance` | TEXT | NOT NULL | |
| `numero_acte_naissance` | TEXT | | Non bloquant (RG-104) |
| `nationalite` | TEXT | DEFAULT 'Camerounaise' | |
| `section_linguistique` | TEXT | CHECK IN ('FR','EN') | Section francophone / anglophone |
| `cle_phonetique` | TEXT | INDEX | Clé de recherche tolérante aux fautes (RG-107, RG-600) |
| `photo_chemin` | TEXT | | Chemin local, jamais un blob en base |
| `statut` | TEXT | CHECK (8 valeurs) | RG-108 |
| `annee_premiere_inscription` | TEXT | | Trace l'origine du matricule |
| *colonnes techniques* | | | MD-08 |

> **Index requis** : `matricule` (unique), `(nom, prenoms)`, `cle_phonetique`, `date_naissance`, `statut`.

### 5.3.2 `echeancier_ligne` — la vérité du « combien doit cet élève »

| Colonne | Type | Contraintes | Commentaire |
|---|---|---|---|
| `id` | TEXT | PK | |
| `inscription_id` | TEXT | FK NOT NULL | |
| `poste_frais_id` | TEXT | FK NOT NULL | |
| `numero_tranche` | INTEGER | NOT NULL DEFAULT 1 | 1..n pour la pension |
| `montant_du` | INTEGER | NOT NULL CHECK ≥ 0 | **Entier FCFA** (MD-05) |
| `montant_remise` | INTEGER | NOT NULL DEFAULT 0 | Cumul des remises validées |
| `montant_regle` | INTEGER | NOT NULL DEFAULT 0 | **Cache** : somme des imputations |
| `date_echeance` | TEXT | NOT NULL | |
| `statut` | TEXT | CHECK ('A_REGLER','PARTIEL','REGLE','ANNULE','REPORTE') | Dérivé, recalculé |
| *colonnes techniques* | | | |

Contraintes de cohérence vérifiées par le contrôleur d'intégrité (IN-05) :
- `montant_regle = SUM(imputation.montant)` pour la ligne ;
- `montant_regle + montant_remise ≤ montant_du` sauf avoir explicite ;
- `statut` cohérent avec les montants.

> **Index requis** : `(inscription_id, poste_frais_id, numero_tranche)` unique, `date_echeance`, `statut`.

### 5.3.3 `ecriture_caisse` — le journal immuable et chaîné

| Colonne | Type | Contraintes | Commentaire |
|---|---|---|---|
| `id` | TEXT | PK | |
| `numero_piece` | TEXT | UNIQUE NOT NULL | `AA-SSS-NNNNNN`, **sans trou** (RG-212) |
| `numero_ordre` | INTEGER | NOT NULL | Rang dans la série, contrôle de continuité |
| `serie` | TEXT | NOT NULL | Série de numérotation (site + année + type) |
| `type_ecriture` | TEXT | CHECK ('ENCAISSEMENT','CONTRE_PASSATION','REMBOURSEMENT','SORTIE','TRANSFERT') | |
| `sens` | INTEGER | CHECK IN (1,-1) | +1 entrée, −1 sortie |
| `montant` | INTEGER | NOT NULL CHECK > 0 | Toujours positif ; le sens porte le signe |
| `eleve_id` | TEXT | FK NULL | NULL pour une sortie de caisse générale |
| `session_caisse_id` | TEXT | FK NOT NULL | |
| `mode_reglement` | TEXT | CHECK (6 valeurs) | |
| `reference_externe` | TEXT | | Référence Mobile Money, numéro de chèque |
| `nom_payeur` / `lien_payeur` | TEXT | | Qui a payé physiquement |
| `date_operation` | TEXT | NOT NULL | Heure locale de l'opération |
| `ecriture_liee_id` | TEXT | FK NULL | Écriture d'origine en cas de contre-passation |
| `motif` | TEXT | | **Obligatoire** si contre-passation ou remboursement |
| `demandeur_id` / `validateur_id` | TEXT | FK | Rôles distincts imposés (RG-SOD-01) |
| `empreinte_precedente` | TEXT | NOT NULL | Chaînage (RG-216) |
| `empreinte` | TEXT | NOT NULL UNIQUE | `SHA-256` du contenu canonique + empreinte précédente |
| `statut` | TEXT | CHECK ('VALIDE','CONTRE_PASSEE') | Jamais 'SUPPRIME' |
| `impression_etat` | TEXT | CHECK ('NON_IMPRIME','IMPRIME','EN_FILE','ECHEC') | Découplage impression / enregistrement (EN-PRN-05) |

**Protections de base de données** (implémentées en triggers, voir `sql/schema.sql`) :
1. `BEFORE UPDATE` → rejet, sauf sur les colonnes explicitement mutables `statut`, `impression_etat`, `sync_etat`, `maj_le` ;
2. `BEFORE DELETE` → rejet inconditionnel ;
3. `BEFORE INSERT` → contrôle que `empreinte_precedente` correspond bien à l'empreinte de la dernière écriture de la série.

> **Index requis** : `numero_piece` (unique), `(serie, numero_ordre)` unique, `date_operation`, `eleve_id`, `session_caisse_id`, `empreinte` (unique).

### 5.3.4 `note` — la donnée pédagogique élémentaire

| Colonne | Type | Contraintes | Commentaire |
|---|---|---|---|
| `id` | TEXT | PK | |
| `evaluation_id` | TEXT | FK NOT NULL | Porte classe, matière, séquence, type et poids |
| `eleve_id` | TEXT | FK NOT NULL | La note suit l'élève, pas la classe (MD-03) |
| `valeur_centiemes` | INTEGER | CHECK (0 ≤ v ≤ bareme×100) NULL | **Entier de centièmes** : 1425 = 14,25 (MD-05) |
| `valeur_speciale` | TEXT | CHECK ('ABS','ABJ','DISP','NN') NULL | Exclusif de `valeur_centiemes` |
| `canal_saisie` | TEXT | CHECK ('MODE_A','MODE_B','MODE_C','ADMIN') | Traçabilité du canal (§2.3.1) |
| `saisi_par` | TEXT | FK NOT NULL | |
| `saisi_le` | TEXT | NOT NULL | |
| `verrouille` | INTEGER | DEFAULT 0 | Miroir du verrouillage de fiche, pour contrôle rapide |
| `lot_echange_id` | TEXT | FK NULL | Lot Mode A d'origine, le cas échéant |

Contrainte d'exclusivité : `(valeur_centiemes IS NULL) <> (valeur_speciale IS NULL)` — une note est soit chiffrée, soit spéciale, jamais les deux ni aucune.

> **Index requis** : `(evaluation_id, eleve_id)` unique, `eleve_id`, `saisi_le`.

### 5.3.5 `evenement_sortie` — le journal de synchronisation (outbox)

| Colonne | Type | Commentaire |
|---|---|---|
| `id` | TEXT PK | |
| `numero_sequence` | INTEGER NOT NULL | **Monotone par site**, base de la reprise au point d'arrêt (EN-SYN-04) |
| `type_evenement` | TEXT NOT NULL | `ELEVE_CREE`, `ENCAISSEMENT_ENREGISTRE`, `NOTE_SAISIE`, `BULLETIN_PUBLIE`, … |
| `entite` / `entite_id` | TEXT NOT NULL | Cible de l'événement |
| `charge_utile` | TEXT NOT NULL | JSON canonique de l'état à propager |
| `priorite` | INTEGER NOT NULL | 1 (validations, critique) → 5 (pièces jointes) — EN-SYN-07 |
| `cree_le` | TEXT NOT NULL | |
| `etat` | TEXT | `EN_ATTENTE`, `ENVOYE`, `ACQUITTE`, `ECHEC` |
| `tentatives` | INTEGER DEFAULT 0 | Temporisation exponentielle |
| `acquitte_le` | TEXT NULL | |
| `taille_octets` | INTEGER | Alimente le compteur de budget de données (RT-15) |

> L'insertion dans cette table se fait **obligatoirement dans la même transaction** que l'écriture métier (RT-03).

### 5.3.6 `journal_audit` — la piste d'audit chaînée

| Colonne | Type | Commentaire |
|---|---|---|
| `id` | TEXT PK | |
| `numero_ordre` | INTEGER NOT NULL | Continuité vérifiable |
| `horodatage` | TEXT NOT NULL | UTC |
| `utilisateur_id` / `role_actif` | TEXT | Qui, avec quel rôle |
| `canal` | TEXT | `DESKTOP`, `MODE_B`, `MODE_C`, `PWA`, `SYSTEME`, `MAINTENANCE` |
| `action` | TEXT NOT NULL | `CREATION`, `MODIFICATION`, `VALIDATION`, `IMPRESSION`, `EXPORT`, `CONNEXION`, `ECHEC_CONNEXION`, `DEVERROUILLAGE`, `CONTRE_PASSATION`, … |
| `entite` / `entite_id` | TEXT | |
| `valeur_avant` / `valeur_apres` | TEXT | JSON des champs modifiés uniquement |
| `motif` | TEXT | Obligatoire pour les actions sensibles |
| `adresse_poste` | TEXT | IP ou nom de machine (utile en Mode B) |
| `empreinte_precedente` / `empreinte` | TEXT NOT NULL | Chaînage inaltérable (IN-05) |

Table en **ajout seul**, protégée par triggers interdisant `UPDATE` et `DELETE`.

---

## 5.4 Adaptation du modèle au fonctionnement hors ligne

### 5.4.1 Stratégie d'identifiants

| Type d'identifiant | Génération | Unicité garantie par |
|---|---|---|
| Clé technique `id` | ULID généré localement (48 bits d'horodatage + 80 bits d'aléa) | Probabilité de collision négligeable ; aucune coordination réseau requise |
| `matricule` élève | Compteur transactionnel `compteur_serie` | Verrou de ligne dans la transaction d'inscription (RG-102, RT-14) |
| `numero_piece` caisse | Compteur transactionnel **préfixé du code site** | Continuité vérifiable par série ; aucune collision entre nœuds (RT-02) |
| `numero_sequence` outbox | Compteur monotone par site | Ordonnancement et reprise de synchronisation |

L'algorithme d'allocation d'un numéro séquentiel est strictement le suivant, et jamais un `MAX(numero)+1` :

```sql
BEGIN IMMEDIATE;
  UPDATE compteur_serie
     SET valeur_courante = valeur_courante + 1
   WHERE serie = :serie AND site = :site;
  SELECT valeur_courante FROM compteur_serie
   WHERE serie = :serie AND site = :site;
  -- ... insertion de l'écriture avec ce numéro, dans la même transaction
COMMIT;
```

### 5.4.2 Matrice d'autorité et de résolution de conflits

| Entité | Autorité | Stratégie de conflit |
|---|---|---|
`ecriture_caisse`, `imputation`, `arrete_caisse` | **Nœud Maître exclusivement** | Aucun conflit possible : le Cloud n'a pas le droit d'écrire |
| `note`, `fiche_notes`, `bulletin_edition` | **Nœud Maître exclusivement** | Idem |
| `eleve`, `inscription`, `echeancier_ligne` | **Nœud Maître exclusivement** | Idem |
| `absence`, `retard`, `incident`, `sanction` | **Nœud Maître exclusivement** | Idem |
| `bulletin_paie`, `cycle_paie` | Nœud pour le calcul, **Cloud pour le champ de validation uniquement** | Fusion par champ : seul `statut_validation`, `validateur_id`, `valide_le` remontent du Cloud |
| `demande_validation` (contre-passation, remise, paie) | Créée par le Nœud, **décidée par le Cloud** | Fusion par champ, la décision du Cloud est retenue |
| `message_parent`, `demande_rendez_vous` | **Créés par le Cloud**, consommés par le Nœud | Aucun conflit : sens unique descendant |
| `parametre` (paramétrage) | Nœud prioritaire, Cloud possible pour certains paramètres | Horloge logique + `version_ligne` ; conflit tracé et présenté au Principal (EN-SYN-08) |
| `notification` | Créée par le Nœud, **statut de livraison mis à jour par le Cloud** | Fusion par champ (`etat_livraison`, `livre_le`, `cout`) |

Ce tableau est la garantie par conception qu'**aucune donnée financière ou pédagogique ne peut entrer en conflit**. Les seuls conflits possibles portent sur des champs de décision ou de statut, dont la fusion est déterministe.

### 5.4.3 Gestion des données dérivées

| Table dérivée | Source de vérité | Déclencheur de recalcul |
|---|---|---|
| `echeancier_ligne.montant_regle` | `imputation` | Encaissement, contre-passation, remise |
| `moyenne_matiere`, `moyenne_generale` | `note` + `matiere_niveau` + `type_evaluation` | Saisie/modification de note, verrouillage, changement de coefficient |
| `moyenne_generale.rang` | `moyenne_generale` de la classe | Tout changement de moyenne dans la classe (**recalcul de toute la classe**, jamais d'un seul élève) |
| Compteurs d'absence sur bulletin | `absence`, `retard` | Saisie, justification, changement de statut |
| `score_impaye`, `alerte_eleve` | Données transactionnelles | Tâche nocturne + à la demande |

Une commande de maintenance « **Recalculer tout** » est fournie : elle reconstruit intégralement l'ensemble des données dérivées depuis les sources, et son exécution sur une année complète doit tenir en **moins de 5 minutes** (critère de recette). C'est le filet de sécurité ultime contre toute corruption de cache.

### 5.4.4 Volumétrie prévisionnelle

Hypothèses : 500 élèves, 30 agents, 12 matières, 6 séquences, 2 évaluations par séquence et par matière.

| Table | Lignes / an | Lignes à 10 ans | Poids approximatif |
|---|---|---|---|
| `eleve` | +200 (nouveaux) | ~2 000 | 1 Mo |
| `inscription` | 500 | 5 000 | 2 Mo |
| `echeancier_ligne` | 500 × 8 = 4 000 | 40 000 | 6 Mo |
| `ecriture_caisse` | ~3 500 | 35 000 | 12 Mo |
| `imputation` | ~7 000 | 70 000 | 8 Mo |
| `note` | 500 × 12 × 6 × 2 = 72 000 | 720 000 | 60 Mo |
| `absence` | ~8 000 | 80 000 | 10 Mo |
| `seance` / `emargement` | ~12 000 | 120 000 | 20 Mo |
| `journal_audit` | ~150 000 | 1 500 000 | 180 Mo (purge des détails > 24 mois) |
| `evenement_sortie` | ~200 000 | purgé après acquittement | 20 Mo glissants |
| **Total base** | | | **≈ 320 Mo à 10 ans** |
| PDF archivés (bulletins, reçus, paies) | ~400 Mo/an | 4 Go | Stockés hors base, sur disque et sauvegarde |

Conclusion : SQLite est très largement dimensionné pour ce besoin (EN-PERF-08). L'attention doit porter sur la **rotation du journal d'audit** et sur l'archivage des PDF, non sur la base transactionnelle.

---

## 5.5 Règles d'intégrité référentielle et contraintes actives

| Réf | Contrainte | Mise en œuvre |
|---|---|---|
| CI-01 | Un élève ne peut avoir deux inscriptions actives sur la même année scolaire | Index unique partiel `(eleve_id, annee_id)` où `supprime_le IS NULL` et statut actif |
| CI-02 | Une note ne peut exister pour un élève non inscrit dans la classe de la fiche à la date de l'évaluation | Contrôle applicatif + vue de contrôle d'intégrité (les mutations rendent la règle temporelle) |
| CI-03 | `SUM(imputation.montant) = ecriture_caisse.montant` pour toute écriture d'encaissement | Contrôle transactionnel + vue `v_controle_imputation` |
| CI-04 | Une contre-passation doit référencer une écriture existante, de sens opposé et de montant ≤ montant d'origine restant | Contrôle applicatif + `CHECK` partiel |
| CI-05 | Une écriture de caisse ne peut appartenir qu'à une session ouverte au moment de sa création | Contrôle transactionnel |
| CI-06 | Une fiche de notes verrouillée n'accepte aucune insertion ni modification de note | Trigger sur `note` vérifiant le statut de la fiche |
| CI-07 | Le rang d'éligibilité à la dotation est unique au sein d'une campagne | Index unique `(campagne_id, rang_eligibilite)` |
| CI-08 | Un agent ne peut avoir deux séances chevauchantes le même jour | Contrôle applicatif + vue `v_conflit_seance` (RG-414) |
| CI-09 | La somme des pourcentages des tranches de pension d'un niveau vaut exactement 100 % | Contrôle au paramétrage |
| CI-10 | Un cycle de paie validé n'accepte plus aucune modification de ligne | Trigger sur `ligne_paie` vérifiant le statut du cycle |
| CI-11 | `empreinte_precedente` d'une écriture doit égaler l'`empreinte` de la dernière écriture de la série | Trigger `BEFORE INSERT` |
| CI-12 | Aucune donnée d'une année `CLOTUREE` ne peut être modifiée | Triggers de garde sur les tables transactionnelles |

---

## 5.6 Vues de contrôle et de reporting livrées

| Vue | Usage |
|---|---|
| `v_solde_eleve` | Dû, remises, réglé, solde par élève et par poste — base de la caisse, de la PWA Parents et des impayés |
| `v_solde_famille` | Consolidation par tuteur (RG-106, US-106) |
| `v_impayes` | État de recouvrement avec ancienneté et coordonnées |
| `v_caisse_jour` | Bilan de caisse quotidien par poste et par mode de règlement (RG-233) |
| `v_controle_imputation` | Écritures dont la ventilation ne boucle pas (CI-03) |
| `v_controle_continuite_piece` | Trous détectés dans une série de numérotation |
| `v_completude_notes` | Grille classes × matières × séquence avec taux de saisie (RG-323) |
| `v_anomalie_note` | Résultat des détecteurs IN-03 |
| `v_bulletin_donnees` | Jeu de données complet et prêt à rendre d'un bulletin (évite 20 requêtes à l'impression) |
| `v_heures_agent_mois` | Heures planifiées, déclarées, visées, payables par agent et par mois |
| `v_conflit_seance` | Chevauchements d'emploi du temps et d'émargement |
| `v_assiduite_eleve` | Compteurs d'absences et de retards par période |
| `v_indicateurs_promoteur` | Jeu d'indicateurs unique alimentant la PWA Promoteur |
| `v_alerte_decrochage` | Élèves en vigilance, alerte et alerte grave (IN-04) |

---

**Suite** → [Chapitre 6 : Spécifications techniques, sécurité et sauvegardes](06-technique-securite-audit.md)
