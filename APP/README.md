# NSANDA-GEST — Progiciel de Gestion Intégrée Scolaire

**Cahier des Charges Fonctionnel et Technique (CdCFT)**

| Rubrique | Valeur |
|---|---|
| Client | Collège Polyvalent Bilingue NSANDAMOUN |
| Localisation | NJIKPARA / MAGBA, Département du Noun (Cameroun) |
| Devise | Excellence – Discipline – Réussite |
| Nom de code produit | **NSANDA-GEST** |
| Version du document | 1.0 — Baseline contractuelle |
| Nature | Document d'ingénierie prêt au développement (spécifications + DDL + gabarits) |
| Niveaux couverts | Premier cycle : 6ᵉ → 3ᵉ (section francophone) et Form 1 → Form 5 (section anglophone, activable) |
| Contrainte structurante | **Offline-First absolu** — aucun routeur, aucun Wi-Fi permanent, courant instable |

---

## 0. Développer le logiciel

Le **squelette** (invariants + calculs testés + SQLite) est dans [`src/`](src/README.md).  
Les **règles non négociables** : [`docs/invariants.md`](docs/invariants.md).  
Le **prompt à coller dans n’importe quelle IA** pour finir le produit : [`PROMPT-IMPLEMENTATION.md`](PROMPT-IMPLEMENTATION.md).

```bash
dotnet test src/NsandaGest.sln
dotnet run --project src/NsandaGest.App
```

## 1. Comment lire ce dossier

Le CdCFT est découpé en sept chapitres numérotés correspondant exactement au plan attendu, suivis d'annexes opérationnelles et d'artefacts directement exécutables (SQL, gabarits CSV).

| # | Fichier | Contenu | Lecteur cible |
|---|---|---|---|
| 1 | [`docs/01-contexte-objectifs-rbac.md`](docs/01-contexte-objectifs-rbac.md) | Contexte, enjeux, objectifs stratégiques, indicateurs de succès, périmètre, matrice des rôles et permissions (RBAC) | Promoteur, Direction, Chef de projet |
| 2 | [`docs/02-architecture-applicative.md`](docs/02-architecture-applicative.md) | Architecture Desktop Offline-First, collecte tri-mode sans routeur (USB / Hotspot / Poste dédié), PWA mobiles, moteur de synchronisation, impression matérielle | Architecte, Développeurs |
| 3 | [`docs/03-specifications-fonctionnelles.md`](docs/03-specifications-fonctionnelles.md) | Les 5 modules fondamentaux : règles métier numérotées (RG-xxx), User Stories avec critères d'acceptation, écrans, états imprimés | Développeurs, Recette, Utilisateurs clés |
| 4 | [`docs/04-innovations.md`](docs/04-innovations.md) | 18 modules et fonctionnalités à valeur ajoutée (relances prédictives, détection d'anomalies de notes, génération d'emploi du temps, alerte décrochage, etc.) | Promoteur, Architecte |
| 5 | [`docs/05-modele-de-donnees.md`](docs/05-modele-de-donnees.md) | MCD, MLD, dictionnaire de données, stratégie d'identifiants distribués, modèle de synchronisation et de résolution de conflits | Développeurs, DBA |
| 6 | [`docs/06-technique-securite-audit.md`](docs/06-technique-securite-audit.md) | Stack technique, exigences non fonctionnelles, sécurité, chaînage cryptographique, piste d'audit, sauvegardes 3-2-1, résilience électrique | Architecte, DSI, Auditeur |
| 7 | [`docs/07-roadmap-recette.md`](docs/07-roadmap-recette.md) | Découpage en lots, planning prévisionnel 10 mois, budget d'effort, stratégie de test, critères de recette et PV de réception | Chef de projet, Promoteur |
| A | [`docs/08-annexes.md`](docs/08-annexes.md) | Glossaire, formules de calcul normalisées, paramètres de paie camerounais, matrice de traçabilité exigences → tests, modèles de documents | Tous |

## 2. Artefacts exécutables livrés avec le CdCFT

| Chemin | Description |
|---|---|
| [`sql/schema.sql`](sql/schema.sql) | Schéma opérationnel (SQLite) : **18 tables**, journal de caisse sans suppression |
| [`sql/seed_parametrage.sql`](sql/seed_parametrage.sql) | Jeu de paramétrage initial : établissement, niveaux, matières, domaines APC, barèmes, grilles de frais, rôles et permissions |
| [`templates/import_notes_modele.csv`](templates/import_notes_modele.csv) | Gabarit Mode A — feuille de notes séquentielle pré-remplie et scellée |
| [`templates/import_emargement_modele.csv`](templates/import_emargement_modele.csv) | Gabarit Mode A — cahier de textes / émargement des heures dispensées |
| [`templates/import_eleves_modele.csv`](templates/import_eleves_modele.csv) | Gabarit d'import de masse des élèves (reprise de l'existant papier) |

## 3. Document de validation destiné à la direction

Le dossier `docs/` ci-dessus s'adresse à l'équipe de développement. Le document ci-dessous est sa **contrepartie institutionnelle** : même contenu métier, rédigé pour être lu, annoté et **signé** par le promoteur et le principal, sans prérequis informatique.

| Chemin | Description |
|---|---|
| [`livrables/CdCFT-NSANDAMOUN-Direction.pdf`](livrables/CdCFT-NSANDAMOUN-Direction.pdf) | **Version à imprimer et à faire signer** — 46 pages A4, page de garde, sommaire, en-têtes et pieds de page numérotés |
| [`livrables/CdCFT-NSANDAMOUN-Direction.docx`](livrables/CdCFT-NSANDAMOUN-Direction.docx) | Version Word, pour annotation en suivi de modifications |
| [`livrables/CdCFT-NSANDAMOUN-Direction.md`](livrables/CdCFT-NSANDAMOUN-Direction.md) | **Source unique de vérité** — c'est ce fichier que l'on modifie, jamais le `.docx` |
| [`tools/build_docx.py`](tools/build_docx.py) | Générateur Word : titres hiérarchisés, tableaux calibrés sur leur contenu, encadrés de règles de gestion, cases à cocher |

Le document comporte 12 chapitres et 2 annexes, dont une **grille de validation chapitre par chapitre**, un **récapitulatif des 10 décisions attendues** de la direction et un **procès-verbal d'approbation** avec mention manuscrite et signatures.

### Version 2.0 allégée (après validation)

[`livrables/CdCFT-NSANDAMOUN-v2.md`](livrables/CdCFT-NSANDAMOUN-v2.md) est la version de travail issue de la v1.0 validée : 9 chapitres sans annexe (contre 12 chapitres et 2 annexes), plus la section 5.6 sur l'éditeur manuel d'emploi du temps. Elle retire ce qui ne servait qu'à la procédure de validation et conserve les numéros `RG-xxx` de la v1.0, qui reste la référence contractuelle. Pour la générer :

```bash
build/venv/bin/python tools/build_docx.py \
    livrables/CdCFT-NSANDAMOUN-v2.md livrables/CdCFT-NSANDAMOUN-v2.docx \
    --version 2.1 --version-detail "2.1 - version de travail allégée, emploi du temps manuel" \
    --nature "Cahier des charges de référence, issu de la version 1.0 validée" \
    --statut "VALIDÉ PAR LA DIRECTION (version 1.0) - à jour V1" \
    --mention "Version allégée de la version 1.0 validée ; en cas de doute, la version 1.0 fait foi." \
    --sans-saut-par-chapitre --niveau-sommaire 1
soffice --headless --convert-to pdf --outdir livrables livrables/CdCFT-NSANDAMOUN-v2.docx
build/venv/bin/python tools/build_manuel_pdf.py
```

### Régénérer le Word et le PDF après modification du Markdown

```bash
python3 -m venv build/venv && build/venv/bin/pip install python-docx
build/venv/bin/python tools/build_docx.py \
    livrables/CdCFT-NSANDAMOUN-Direction.md \
    livrables/CdCFT-NSANDAMOUN-Direction.docx
soffice --headless --convert-to pdf --outdir livrables \
    livrables/CdCFT-NSANDAMOUN-Direction.docx
```

## 4. Principes directeurs non négociables

Ces cinq principes constituent la colonne vertébrale du projet. Toute décision de conception ultérieure doit s'y conformer ou faire l'objet d'une dérogation écrite.

1. **P1 — Offline-First, pas Offline-Fallback.** Le réseau est un luxe optionnel. 100 % des actes de gestion (inscrire, encaisser, imprimer, noter, calculer un bulletin, éditer une paie) s'exécutent sans Internet, sans dégradation de fonctionnalité et sans file d'attente visible par l'utilisateur.
2. **P2 — L'argent est un journal, jamais une valeur modifiable.** Toute écriture financière est immuable et chaînée cryptographiquement. La correction se fait exclusivement par contre-passation. Aucune route technique ne permet un `UPDATE` ou un `DELETE` sur une ligne de caisse.
3. **P3 — Zéro perte de données en coupure brutale.** Le système est conçu pour qu'une coupure de courant au milieu d'une opération ne produise jamais qu'un seul résultat : l'opération a eu lieu entièrement, ou pas du tout.
4. **P4 — La direction décide, le logiciel n'interdit pas.** Aucun plafond technique arbitraire sur les effectifs de classe, la répartition des élèves ou les dérogations de scolarité. Le système alerte, trace, mais n'entrave jamais une décision de la direction (`soft-limits` et non `hard-limits`).
5. **P5 — Ergonomie pour utilisateur non informaticien.** Cible de performance humaine : encaisser et imprimer un reçu en moins de 20 secondes au clavier seul ; saisir une colonne de 60 notes en moins de 4 minutes. Vocabulaire strictement métier camerounais (séquence, APEE, censeur, économe, surveillant général), zéro jargon technique dans l'interface.

## 5. Statut et gouvernance du document

- Ce document est la **baseline contractuelle** de la phase de développement. Toute évolution passe par une demande de changement (voir `docs/07` §7).
- Les paramètres à portée légale ou fiscale (taux CNPS, barème IRPP, CAC, CFC, structure du bulletin officiel MINESEC) sont **externalisés en paramétrage** et non codés en dur. Ils sont fournis à titre de valeur par défaut et **doivent être contresignés par le comptable de l'établissement avant mise en production** (voir `docs/08` §3).
- Les identifiants de règles (`RG-xxx`), d'exigences non fonctionnelles (`EN-xxx`), de User Stories (`US-xxx`) et de cas de test (`CT-xxx`) sont stables et référencés dans la matrice de traçabilité.
