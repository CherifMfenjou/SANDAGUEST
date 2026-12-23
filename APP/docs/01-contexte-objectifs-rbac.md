# Chapitre 1 — Contexte, objectifs stratégiques et matrice des rôles (RBAC)

## 1.1 Présentation de l'établissement

| Attribut | Valeur |
|---|---|
| Dénomination | Collège Polyvalent Bilingue NSANDAMOUN (CPB NSANDAMOUN) |
| Devise | Excellence – Discipline – Réussite |
| Implantation | NJIKPARA / MAGBA, Département du Noun, Région de l'Ouest, Cameroun |
| Tutelle pédagogique | MINESEC — Ministère des Enseignements Secondaires |
| Cycle | Premier cycle complet de l'enseignement secondaire général |
| Classes | 6ᵉ, 5ᵉ, 4ᵉ, 3ᵉ (section francophone) ; Form 1 → Form 5 (section anglophone, module activable) |
| Sections | Enseignement général + filière bilingue renforcée |
| Examen terminal de cycle | BEPC (+ GCE O/L si la section anglophone est ouverte) |
| Matières socles | Mathématiques, Français, Anglais, SVT(EEHB), Physique-Chimie-Technologie, Histoire-Géographie, Informatique / TIC, Éducation à la Citoyenneté et à la Morale, EPS, Éducation artistique, Travail manuel, Langues et cultures nationales |

## 1.2 Analyse du contexte opérationnel et des contraintes

### 1.2.1 Contraintes d'infrastructure (structurantes)

| Code | Contrainte | Conséquence architecturale imposée |
|---|---|---|
| C-01 | Aucun routeur, aucun point d'accès Wi-Fi permanent dans l'établissement | Le PC d'administration devient lui-même le point d'accès (Mode B) ; aucune dépendance à un équipement réseau tiers |
| C-02 | Internet non disponible en permanence (partage de connexion 4G occasionnel, clé/modem USB) | Synchronisation **asynchrone opportuniste** ; jamais de blocage d'écran en attente de réseau |
| C-03 | Courant électrique instable, coupures fréquentes et brutales | Transactions atomiques, journalisation WAL, sauvegarde automatique à chaque événement métier majeur, onduleur préconisé |
| C-04 | Bande passante mobile coûteuse et lente lorsqu'elle existe | Synchronisation différentielle compressée, budget de données mesuré et affiché, aucune synchronisation d'images non compressées |
| C-05 | Parc matériel limité : un poste d'administration principal, absence de serveur dédié | Architecture mono-nœud maître, embarquant son propre serveur web local ; second poste en réplique de secours |
| C-06 | Personnel administratif non informaticien, rotation possible | Interface en français métier, raccourcis clavier, assistance contextuelle, aucune opération technique exposée à l'utilisateur |
| C-07 | Enseignants majoritairement sans ordinateur portable ni smartphone récent | Trois canaux de collecte des notes alternatifs et équivalents (USB / Hotspot / Poste dédié) |

### 1.2.2 Problèmes métier constatés à résoudre

| Code | Problème actuel (gestion manuelle / tableurs) | Coût pour l'établissement |
|---|---|---|
| PB-01 | Reçus manuscrits en carnet à souche : numérotation non fiable, souches perdues, risque de reçu falsifié | Fuite de recettes non détectable, contentieux avec les parents |
| PB-02 | Recouvrement des pensions non piloté, impayés découverts tardivement | Trésorerie subie ; impossibilité de payer les vacataires à date |
| PB-03 | Bulletins calculés à la main ou sur Excel : erreurs de moyennes, de rangs, retards de plusieurs semaines | Crédibilité pédagogique, contestations de parents, surcharge du censeur |
| PB-04 | Heures des vacataires déclaratives, sans preuve d'exécution | Sur-paiement ou litiges de paie récurrents |
| PB-05 | Absences notées sur cahier, jamais consolidées, parents informés trop tard | Décrochage scolaire détecté trop tard |
| PB-06 | Le promoteur, souvent hors du site, n'a aucune visibilité en temps réel sur la caisse | Décisions financières prises sans données |
| PB-07 | Aucune archive exploitable d'une année sur l'autre (statistiques, réinscriptions, historique de scolarité) | Rapports MINESEC laborieux, perte de mémoire institutionnelle |

## 1.3 Objectifs stratégiques et indicateurs de succès

Chaque objectif est assorti d'un indicateur mesurable (`KPI`), d'une valeur cible et de la date d'évaluation (fin de la première année scolaire d'exploitation).

| Réf | Objectif stratégique | KPI | Situation de départ | Cible |
|---|---|---|---|---|
| OS-01 | **Fiabiliser et sécuriser la recette** : rendre toute entrée d'argent traçable, numérotée et non falsifiable | % d'encaissements adossés à un reçu numéroté et chaîné | ~0 % | **100 %** |
| OS-02 | **Piloter le recouvrement** : transformer le suivi des impayés en processus proactif | Taux de recouvrement de la pension au 31 décembre | à mesurer | **+15 points** vs année N-1 |
| OS-03 | **Industrialiser les bulletins** : produire des bulletins MINESEC conformes, exacts et vérifiables | Délai entre clôture de séquence et remise des bulletins | 2 à 4 semaines | **≤ 72 heures** |
| OS-04 | **Maîtriser la masse salariale** : payer l'heure réellement dispensée et prouvée | % d'heures payées justifiées par un émargement signé | non mesuré | **≥ 98 %** |
| OS-05 | **Assurer l'assiduité** : informer la famille le jour même | Délai de notification d'une absence non justifiée | plusieurs jours | **≤ 24 h (J+0 si réseau)** |
| OS-06 | **Donner au promoteur une vision permanente** : tableau de bord distant | Fraîcheur des données financières consultées à distance | — | **≤ 24 h, ≤ 1 h les jours de synchronisation** |
| OS-07 | **Garantir la continuité d'activité** : aucune perte de données malgré coupures | Perte de données maximale tolérée (RPO) / temps de reprise (RTO) | — | **RPO ≤ 15 min / RTO ≤ 2 h** |
| OS-08 | **Réduire la charge administrative** : libérer du temps au secrétariat et au censeur | Temps de production de l'ensemble des bulletins d'une séquence | ~40 h/homme | **≤ 4 h/homme** |
| OS-09 | **Capitaliser les données** : historiser la scolarité et alimenter les rapports de tutelle | Production automatisée des états statistiques MINESEC | manuelle | **1 clic, < 2 min** |

## 1.4 Périmètre du projet

### 1.4.1 Dans le périmètre (version 1)

- Inscriptions, réinscriptions, dossier élève, matricule unique, répartition libre en classes, dotation d'uniformes.
- Caisse, facturation, échéanciers, reçus thermiques, contre-passation, bilan de caisse quotidien, arrêté de caisse.
- Évaluation : 6 séquences / 3 trimestres, barèmes et domaines APC, moyennes, rangs, mentions, verrouillage, bulletins PDF avec QR Code, procès-verbaux de conseil de classe.
- Quotas horaires, émargement, paie titulaires et vacataires, fiches et livre de paie.
- Discipline et assiduité, report automatique sur bulletin.
- Collecte des notes en trois modes (USB, Hotspot, Poste dédié).
- PWA Promoteur et PWA Parents, notifications SMS / WhatsApp.
- Synchronisation asynchrone, sauvegardes, piste d'audit.
- Les modules innovants listés en priorité **P1** au chapitre 4.

### 1.4.2 Hors périmètre (version 1, candidats V2 / V3)

| Élément | Justification | Jalon envisagé |
|---|---|---|
| Comptabilité générale normalisée OHADA (grand livre, balance, bilan) | Le besoin immédiat est une **comptabilité de caisse** ; l'export vers un cabinet comptable suffit | V2 |
| Gestion de l'internat, cantine, transport scolaire | Non exprimé pour ce site | V2 si ouverture |
| Second cycle (2ⁿᵈᵉ → Terminale) | Établissement de premier cycle ; le modèle de données est toutefois conçu pour l'absorber sans refonte | V2 |
| Application mobile native (Play Store) | La PWA couvre le besoin sans coût de publication ni contrainte de mise à jour | V3 |
| Paiement en ligne / Mobile Money intégré (MTN MoMo, Orange Money) | Dépend d'un contrat marchand et d'une connectivité fiable ; l'encaissement reste physique en V1 | V2 (voir `docs/04` §4.14) |
| Reconnaissance optique (OCR) des fiches de notes manuscrites | Fonction à forte valeur mais risquée ; à traiter après stabilisation du socle | V3 (voir `docs/04` §4.9) |
| Gestion de bibliothèque et d'infirmerie | Modules satellites optionnels | V2 |

### 1.4.3 Hypothèses et prérequis à la charge du client

| Réf | Prérequis | Criticité |
|---|---|---|
| PR-01 | Un PC d'administration sous Windows 10/11 64 bits, 8 Go de RAM, SSD 256 Go minimum, carte Wi-Fi compatible point d'accès mobile | **Bloquant** |
| PR-02 | Un onduleur (ASI) de 650 VA minimum sur le PC d'administration et l'imprimante | **Bloquant** (protège l'intégrité de la base) |
| PR-03 | Une imprimante thermique 80 mm (jeu d'instructions ESC/POS, connexion USB) | **Bloquant** pour les reçus |
| PR-04 | Une imprimante de bureau A4 laser ou jet d'encre (bulletins, états) | **Bloquant** pour les bulletins |
| PR-05 | Deux clés USB dédiées (une pour la collecte de notes, une pour les sauvegardes) + un disque externe de sauvegarde | Fort |
| PR-06 | Un abonnement de données mobiles (forfait ou clé 4G) pour les fenêtres de synchronisation | Fort |
| PR-07 | Un compte auprès d'un agrégateur SMS camerounais et/ou WhatsApp Business Cloud API, avec provision de crédits | Moyen (module notifications) |
| PR-08 | Désignation d'un **référent applicatif interne** (probablement le secrétaire ou l'enseignant d'informatique) formé comme premier niveau de support | Fort |
| PR-09 | Fourniture des données de paramétrage : grille des frais officielle, liste du personnel et statuts, coefficients par matière et par niveau, maquette du bulletin en vigueur | **Bloquant** pour le démarrage |
| PR-10 | Validation écrite des paramètres légaux de paie par le comptable de l'établissement | **Bloquant** avant mise en production du module 4 |

## 1.5 Acteurs du système

| Réf | Acteur | Nombre estimé | Canal principal | Fréquence d'usage |
|---|---|---|---|---|
| A-01 | Promoteur / Fondateur | 1 | PWA mobile + Desktop | Quotidienne à distance |
| A-02 | Principal (chef d'établissement) | 1 | Desktop | Quotidienne |
| A-03 | Censeur (responsable pédagogique) | 1 | Desktop | Quotidienne |
| A-04 | Surveillant général (discipline, assiduité) | 1 à 2 | Desktop + Poste dédié | Plusieurs fois/jour |
| A-05 | Économe / Intendant (caisse) | 1 | Desktop | Continue en période de rentrée |
| A-06 | Secrétaire / Agent d'inscription | 1 à 2 | Desktop | Continue en période de rentrée |
| A-07 | Enseignant titulaire | ~10 | Mode A/B/C | Par séquence + hebdomadaire (émargement) |
| A-08 | Enseignant vacataire | ~10 à 15 | Mode A/B/C | Par séquence + hebdomadaire |
| A-09 | Professeur titulaire de classe (chargé du bulletin) | 1 par classe | Mode B/C | Fin de séquence |
| A-10 | Parent / Tuteur | ~400+ | PWA + SMS/WhatsApp | Mensuelle à ponctuelle |
| A-11 | Élève | ~400+ | Consultation via compte parent | Ponctuelle |
| A-12 | Comptable externe / Auditeur | 1 | Desktop en lecture + exports | Mensuelle / annuelle |
| A-13 | Administrateur technique (prestataire) | 1 | Desktop mode maintenance | À la demande |

## 1.6 Matrice des rôles et des permissions (RBAC)

### 1.6.1 Modèle de contrôle d'accès

Le modèle retenu est un **RBAC à permissions atomiques, avec portée (scope) et séparation des tâches**.

- **Permission atomique** : plus petite action contrôlable, nommée `domaine.objet.action` (ex. `caisse.encaissement.creer`).
- **Rôle** : ensemble nommé de permissions, attribuable à un ou plusieurs utilisateurs.
- **Portée (scope)** : restreint l'application d'une permission au périmètre de l'utilisateur.
  - `GLOBAL` — tout l'établissement ;
  - `NIVEAU` — un ou plusieurs niveaux ;
  - `CLASSE` — les classes dont l'utilisateur est titulaire ;
  - `AFFECTATION` — uniquement les couples (classe × matière) qui lui sont affectés ;
  - `PROPRE` — ses propres données uniquement (cas du parent : ses enfants).
- **Cumul de rôles** : autorisé, avec union des permissions, **sauf** violation d'une règle de séparation des tâches.
- **Délégation temporaire** : un rôle peut être prêté avec une date d'expiration obligatoire (ex. remplacement du censeur pendant un congé). Toute délégation est journalisée et notifiée au Principal.

### 1.6.2 Règles de séparation des tâches (Separation of Duties)

| Réf | Règle | Portée |
|---|---|---|
| RG-SOD-01 | Un même utilisateur ne peut pas cumuler `caisse.encaissement.creer` et `caisse.ecriture.contrepasser.valider` | Empêche l'auto-annulation frauduleuse d'un encaissement |
| RG-SOD-02 | Un même utilisateur ne peut pas cumuler `paie.bulletin.calculer` et `paie.cycle.valider` | Empêche l'auto-validation d'une paie |
| RG-SOD-03 | La modification d'une note **verrouillée** exige une autorisation d'un porteur de `pedagogie.note.deverrouiller` distinct du saisisseur | Intégrité pédagogique |
| RG-SOD-04 | La remise / exonération de frais exige la validation du Promoteur ou du Principal, jamais de l'économe seul | Contrôle des abandons de créance |
| RG-SOD-05 | Le rôle `Administrateur technique` n'a **aucune** permission de création d'écriture financière ni de note ; il ne peut qu'administrer, sauvegarder et lire des journaux | Le prestataire ne peut pas produire de données métier |
| RG-SOD-06 | Toute action réalisée en mode maintenance est horodatée, justifiée par un motif obligatoire et notifiée au Promoteur à la synchronisation suivante | Traçabilité du prestataire |

### 1.6.3 Matrice synthétique rôles × domaines

Légende : **C** = Créer · **L** = Lire · **M** = Modifier · **S** = Supprimer/Annuler (par contre-passation) · **V** = Valider/Approuver · **X** = Exporter/Imprimer · **—** = Aucun accès

| Domaine fonctionnel | Promoteur | Principal | Censeur | Surv. Général | Économe | Secrétaire | Ens. Titulaire | Ens. Vacataire | Prof. titulaire de classe | Parent | Admin. technique |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Paramétrage établissement / année scolaire | L V | C L M V | L | — | L | — | — | — | — | — | L M |
| Grille des frais et échéanciers | C L M V | L V | — | — | L | L | — | — | — | — | — |
| Élèves — dossier, inscription | L X | C L M X | L | L | L | **C L M X** | L (sa classe) | L (sa classe) | L (sa classe) | L (propre) | — |
| Élèves — répartition / mutation de classe | L V | C L M V | C L M | L | — | C L M | — | — | L | — | — |
| Dotation uniformes | L V X | C L M V X | — | L | C L M X | C L X | — | — | — | L (propre) | — |
| Caisse — encaissement, reçu | L X | L X | — | — | **C L X** | C L X | — | — | — | L (propre) | — |
| Caisse — contre-passation | **V** | **V** | — | — | C (demande) | — | — | — | — | — | — |
| Caisse — remise / exonération | **C V** | C V | — | — | C (demande) | — | — | — | — | — | — |
| Caisse — arrêté et bilan quotidien | L X | L V X | — | — | **C L X** | — | — | — | — | — | — |
| Notes — saisie | — | L | L M X | — | — | — | **C L M** (affectation) | **C L M** (affectation) | C L M (sa classe) | — | — |
| Notes — verrouillage / déverrouillage | L | V | **C V** | — | — | — | — | — | — | — | — |
| Bulletins — calcul et édition | L X | L V X | **C L X** | L | — | X | L (sa classe) | — | **C L X** (sa classe) | L X (propre) | — |
| Conseil de classe / PV | L X | C L V X | C L M X | L | — | X | L | — | C L M | — | — |
| Discipline et sanctions | L X | C L M V X | L | **C L M X** | — | L | C (signalement) | C (signalement) | C L | L (propre) | — |
| Absences et retards | L X | L X | L | **C L M X** | — | C L | **C** (son cours) | **C** (son cours) | C L | L (propre) | — |
| Emploi du temps | L X | C L M V X | **C L M X** | L | — | X | L (le sien) | L (le sien) | L | L (propre) | — |
| Quotas horaires / émargement | L V X | L V X | **C L M V X** | L | L | — | C L (le sien) | C L (le sien) | C L | — | — |
| Paie — calcul et fiches | L X | L X | — | — | **C L X** | — | L (la sienne) | L (la sienne) | L (la sienne) | — | — |
| Paie — validation du cycle | **V** | V | — | — | — | — | — | — | — | — | — |
| Personnel — dossiers et contrats | L X | **C L M X** | L | — | L | C L | L (propre) | L (propre) | L (propre) | — | — |
| Notifications SMS / WhatsApp | C L V X | C L V X | C L | C L | C L | C L | — | — | — | — | L |
| Tableau de bord décisionnel | **L X** | L X | L X | L | L X | — | — | — | — | — | — |
| Synchronisation (déclenchement) | C L | C L | — | — | C L | C L | — | — | — | — | **C L M** |
| Sauvegarde / restauration | L | C L V | — | — | C L | C L | — | — | — | — | **C L M V** |
| Piste d'audit | **L X** | L X | L | L | L (propre) | L (propre) | L (propre) | L (propre) | L (propre) | — | L X |
| Comptes utilisateurs et rôles | L V | **C L M V** | — | — | — | — | — | — | — | — | C L M (technique) |

### 1.6.4 Rôles prédéfinis livrés

| Code rôle | Libellé | Nb permissions | Particularités |
|---|---|---|---|
| `ROLE_PROMOTEUR` | Promoteur / Fondateur | ~85 | Lecture universelle + pouvoirs de validation financière ; **aucune** permission de saisie de caisse (SOD) |
| `ROLE_PRINCIPAL` | Principal | ~110 | Rôle le plus large en administration ; gère les comptes utilisateurs |
| `ROLE_CENSEUR` | Censeur | ~45 | Maître du domaine pédagogique : affectations, verrouillage, bulletins |
| `ROLE_SURVGEN` | Surveillant général | ~30 | Discipline et assiduité ; accès Poste dédié |
| `ROLE_ECONOME` | Économe / Intendant | ~40 | Caisse et paie (calcul) ; ne valide pas |
| `ROLE_SECRETAIRE` | Secrétaire | ~35 | Inscriptions, éditions, encaissement en appui |
| `ROLE_ENSEIGNANT` | Enseignant (titulaire ou vacataire) | ~15 | Scope `AFFECTATION` strict |
| `ROLE_PROF_TITULAIRE` | Professeur titulaire de classe | ~25 | Cumule `ROLE_ENSEIGNANT` + appréciations générales et suivi de sa classe |
| `ROLE_PARENT` | Parent / Tuteur | ~10 | Scope `PROPRE`, lecture seule, canal PWA uniquement |
| `ROLE_COMPTABLE_EXT` | Comptable / Auditeur externe | ~20 | Lecture + export uniquement, sans droit d'écriture |
| `ROLE_ADMIN_TECH` | Administrateur technique | ~25 | Exploitation pure, zéro donnée métier (RG-SOD-05) |

### 1.6.5 Règles générales d'authentification et de session

| Réf | Règle |
|---|---|
| RG-AUTH-01 | Authentification locale par identifiant + mot de passe, haché en **Argon2id** (paramètres : m=64 Mio, t=3, p=2). Aucun mot de passe en clair ni réversible en base. |
| RG-AUTH-02 | Les rôles à enjeu financier (`ECONOME`, `PRINCIPAL`, `PROMOTEUR`) exigent en complément un **code PIN à 6 chiffres** pour valider une contre-passation, une remise ou une validation de paie (double facteur local). |
| RG-AUTH-03 | Les enseignants se connectent en Mode B par **matricule + code d'accès à 6 caractères** à validité limitée à la fenêtre de collecte (renouvelé à chaque séquence). Aucune session persistante. |
| RG-AUTH-04 | Verrouillage progressif : 5 échecs → blocage 5 min ; 10 échecs → blocage jusqu'à déblocage par le Principal. Tout blocage est journalisé. |
| RG-AUTH-05 | Verrouillage automatique de l'écran après 10 minutes d'inactivité sur le poste d'administration ; 3 minutes sur le Poste dédié (Mode C). |
| RG-AUTH-06 | Les comptes Parents de la PWA sont créés avec un mot de passe à usage unique transmis par SMS, à changer à la première connexion. Identification par numéro de téléphone du tuteur légal déclaré. |
| RG-AUTH-07 | Réinitialisation de mot de passe possible hors ligne par le Principal, avec génération d'un code temporaire imprimé et journalisation du motif. |
| RG-AUTH-08 | Un compte désactivé conserve l'intégralité de son historique d'actions ; **aucun compte n'est jamais supprimé physiquement**. |

## 1.7 Exigences de conformité et d'usage local

| Réf | Exigence |
|---|---|
| EC-01 | Langue de l'interface : **français** par défaut, **anglais** disponible (obligatoire pour la crédibilité d'un établissement bilingue) ; commutation à chaud sans redémarrage. |
| EC-02 | Devise unique **FCFA (XAF)**, sans décimale (l'unité monétaire n'a pas de subdivision utilisée). Montants stockés en entiers. Séparateur de milliers par espace insécable. |
| EC-03 | Format de date `JJ/MM/AAAA` à l'affichage, `ISO 8601 UTC` en stockage. Fuseau de référence `Africa/Douala (UTC+1)`, sans heure d'été. |
| EC-04 | Nomenclature stricte MINESEC dans tous les documents officiels : en-têtes « RÉPUBLIQUE DU CAMEROUN / REPUBLIC OF CAMEROON », « Paix – Travail – Patrie », mention de la Délégation Régionale de l'Ouest et de la Délégation Départementale du Noun, devise de l'établissement. |
| EC-05 | Les documents remis aux familles (reçu, bulletin, certificat de scolarité) portent un identifiant vérifiable (numéro + QR Code) permettant un contrôle d'authenticité. |
| EC-06 | Protection des données des mineurs : minimisation des données collectées, aucune donnée de santé sensible en V1, consentement du tuteur pour les notifications, absence de tout transfert à un tiers non contractuel. |
| EC-07 | Le progiciel doit fonctionner sans licence tierce payante récurrente imposée à l'établissement pour son cœur de métier (hors SMS/WhatsApp et hébergement). |

---

**Suite** → [Chapitre 2 : Architecture applicative détaillée](02-architecture-applicative.md)
