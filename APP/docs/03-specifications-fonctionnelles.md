# Chapitre 3 — Spécifications fonctionnelles modulaires et règles métier

## Conventions de lecture

- `RG-xxx` : règle de gestion, opposable et testable. Toute règle est implémentée dans `NG.Core.Domain` et couverte par au moins un test unitaire.
- `US-xxx` : User Story, avec critères d'acceptation en forme *Étant donné / Quand / Alors*.
- Priorités : **P1** = indispensable au démarrage (bloquant) · **P2** = attendu sur la première année · **P3** = confort / version ultérieure.
- Les valeurs monétaires et coefficients donnés en exemple sont du **paramétrage**, jamais du code. Ils doivent être validés par la direction (PR-09).

---

# Module 0 — Socle de paramétrage (transversal, prérequis)

Ce module n'était pas listé dans l'expression de besoins mais il en conditionne l'ensemble : sans lui, les autres modules ne peuvent être ni configurés ni maintenus par l'établissement lui-même.

## 0.1 Règles de gestion

| Réf | Règle | Prio |
|---|---|---|
| RG-000 | L'établissement est décrit une fois : dénomination, devise, sigle, BP, téléphones, e-mail, autorisation d'ouverture, région, département, arrondissement, logo, tampon numérisé, noms et qualités des signataires. Ces données alimentent automatiquement tous les en-têtes de documents. | P1 |
| RG-001 | Une **année scolaire** est l'unité de cloisonnement de toutes les données (`code` au format `2026-2027`, date de début, date de fin, statut `PREPARATION` → `EN_COURS` → `CLOTUREE` → `ARCHIVEE`). Une seule année est `EN_COURS` à la fois. | P1 |
| RG-002 | Une année en préparation permet de saisir les inscriptions et la grille des frais sans polluer les états de l'année en cours : les deux années coexistent en lecture/écriture séparée. | P1 |
| RG-003 | Le calendrier de l'année est composé de **6 séquences** regroupées en **3 trimestres** (T1 = séq. 1+2, T2 = séq. 3+4, T3 = séq. 5+6), chacune avec date de début, date de fin, date limite de saisie des notes et statut (`PLANIFIEE`, `OUVERTE`, `SAISIE_CLOSE`, `VERROUILLEE`, `PUBLIEE`). | P1 |
| RG-004 | Les **niveaux** et les **classes** sont libres : un niveau (6ᵉ, 5ᵉ, 4ᵉ, 3ᵉ, ou Form 1..5) porte des classes (6ᵉ A, 6ᵉ B…) avec une **capacité indicative et non bloquante** (P4 du README) et un professeur titulaire. | P1 |
| RG-005 | Les **matières** sont paramétrables : code, libellé FR/EN, domaine APC de rattachement, barème (20 par défaut), coefficient **par niveau** (une matière peut avoir un coefficient différent en 6ᵉ et en 3ᵉ), caractère obligatoire/optionnel, prise en compte dans la moyenne générale. | P1 |
| RG-006 | Les **domaines de compétences APC** sont paramétrables (par défaut : *Langues et Littératures*, *Sciences et Technologies*, *Sciences Humaines*, *Développement Personnel*, *Cultures Nationales et Étrangères*) avec leur ordre d'apparition sur le bulletin. La maquette du bulletin s'adapte au paramétrage sans recompilation. | P1 |
| RG-007 | Toute modification d'un paramètre à effet métier (coefficient, barème, grille de frais, taux de paie) est **versionnée avec date d'effet** : les documents déjà émis conservent les valeurs qui étaient en vigueur au moment de leur émission. Un bulletin réimprimé 2 ans plus tard est identique à l'original. | P1 |
| RG-008 | La **clôture d'année** produit un paquet d'archive scellé (base, PDF officiels, journal d'audit, empreinte globale) et bascule l'année en lecture seule. Elle exige que toutes les séquences soient publiées et la caisse arrêtée. | P2 |
| RG-009 | L'**assistant de rentrée** guide la direction en 7 étapes : dupliquer le paramétrage de l'année précédente → ajuster la grille des frais → créer les classes → affecter les enseignants → réinscrire en masse les élèves passants → générer les échéanciers → ouvrir la séquence 1. | P2 |

## 0.2 User Stories

**US-001 — Préparer la nouvelle année sans interrompre l'année en cours** (P1)
> En tant que **Principal**, je veux préparer l'année 2027-2028 pendant que 2026-2027 est encore en cours, afin d'inscrire les nouveaux élèves dès le mois de juin.

- *Étant donné* une année `EN_COURS` et une année `PREPARATION`, *quand* je bascule le sélecteur d'année du bandeau, *alors* tous les écrans, listes et états ne montrent que les données de l'année sélectionnée, et un repère visuel permanent (couleur du bandeau) rappelle que je travaille sur une année en préparation.
- *Étant donné* que je duplique le paramétrage de l'année précédente, *alors* niveaux, classes, matières, coefficients, domaines et grille des frais sont recopiés, et un rapport liste ce qui a été copié et ce qui reste à ajuster.
- *Étant donné* une année en préparation, *quand* je tente de l'ouvrir alors que l'année précédente n'est pas clôturée, *alors* l'opération est possible mais une alerte récapitule les points à régler sur l'année précédente (P4 : alerter sans bloquer).

**US-002 — Modifier un coefficient sans altérer l'historique** (P1)
> En tant que **Censeur**, je veux corriger le coefficient de l'Informatique en 4ᵉ à partir de la séquence 3, sans que les bulletins des séquences 1 et 2 changent.

- *Étant donné* un coefficient modifié avec date d'effet au début de la séquence 3, *quand* je réimprime un bulletin de séquence 1, *alors* l'ancien coefficient est utilisé et le PDF est bit-à-bit identique à l'original archivé.
- *Étant donné* cette modification, *alors* le journal d'audit enregistre l'ancienne valeur, la nouvelle, la date d'effet, l'auteur et le motif (champ obligatoire).

---

# Module 1 — Inscriptions et Scolarité

## 1.1 Objectifs du module

Constituer le référentiel élève unique et fiable de l'établissement, gérer les inscriptions et réinscriptions, autoriser une répartition libre en classes, et piloter la dotation d'uniformes aux 50 premiers inscrits complets.

## 1.2 Règles de gestion

### 1.2.1 Identité et dossier élève

| Réf | Règle | Prio |
|---|---|---|
| RG-100 | Un **élève** est une personne physique unique dans l'établissement, indépendante de l'année scolaire. Sa scolarité est une suite d'**inscriptions** (une par année). Un élève qui part et revient 2 ans plus tard retrouve son dossier et son matricule. | P1 |
| RG-101 | Le **matricule** est unique, automatique, immuable, au format `CPBN-AA-NNNN` (ex. `CPBN-26-0147`) : sigle établissement, deux chiffres de l'année de première inscription, compteur séquentiel sur 4 chiffres. Il ne change jamais, même en cas de redoublement ou de changement de classe. | P1 |
| RG-102 | Le matricule est attribué **dans la transaction d'inscription**, via un compteur verrouillé. Aucune collision possible, aucun trou toléré sauf annulation, auquel cas le matricule reste réservé et marqué annulé (jamais réattribué). | P1 |
| RG-103 | Données obligatoires d'un élève : nom, prénom(s), sexe, date de naissance, lieu de naissance, nationalité, section linguistique (francophone / anglophone), au moins **un tuteur avec un numéro de téléphone valide** (format camerounais `6XXXXXXXX`, normalisé en `+2376XXXXXXXX`). | P1 |
| RG-104 | Données recommandées, non bloquantes : numéro d'acte de naissance, photo, établissement de provenance, résultats de l'année précédente, langue parlée à la maison, distance domicile-école, pathologie ou allergie signalée par la famille, situation particulière (orphelin, déplacé, boursier). | P2 |
| RG-105 | Un élève peut avoir **plusieurs tuteurs** (père, mère, tuteur légal) avec un rôle, un lien de parenté, une profession, un téléphone, et un indicateur « contact principal ». Le contact principal reçoit les notifications ; un contact secondaire peut être copié. | P1 |
| RG-106 | Un tuteur est une entité **mutualisée** : un même parent ayant 3 enfants au collège est une seule fiche, ce qui permet la vue consolidée famille, le regroupement des notifications et un compte PWA unique. | P1 |
| RG-107 | **Détection de doublon** à la création : alerte si un élève existant présente une forte similarité (nom + prénom phonétiquement proches via *Soundex* adapté au français, et date de naissance identique ou à ±1 an, ou même numéro de tuteur). L'agent peut fusionner, ignorer, ou créer quand même (avec motif). | P1 |
| RG-108 | Aucune suppression physique d'un élève. Statuts possibles : `PREINSCRIT`, `INSCRIT`, `INSCRIPTION_ANNULEE`, `TRANSFERE`, `ABANDON`, `EXCLU`, `DIPLOME`, `SORTI`. Tout changement de statut est daté, motivé et journalisé. | P1 |
| RG-109 | La **photo** de l'élève est capturée par webcam ou importée, recadrée automatiquement en 300×400 px, compressée (≤ 40 Ko) et stockée localement. Elle n'est synchronisée que sur connexion non limitée. | P2 |

### 1.2.2 Inscription et réinscription

| Réf | Règle | Prio |
|---|---|---|
| RG-110 | Une **inscription** lie un élève, une année scolaire, un niveau, une classe, une section linguistique et un régime tarifaire. Elle porte un type : `NOUVEAU`, `REINSCRIPTION`, `REDOUBLANT`, `TRANSFERT_ENTRANT`. | P1 |
| RG-111 | L'inscription passe par les étapes : **pré-inscription** (dossier ouvert, pièces en attente) → **inscription complète** (pièces requises fournies + frais d'inscription/APEE/1ʳᵉ tranche réglés selon le paramétrage) → **confirmée**. Le passage à « complète » est automatique dès satisfaction des conditions paramétrées. | P1 |
| RG-112 | Liste des pièces requises paramétrable par type d'inscription (ex. acte de naissance, photos, bulletin de l'année précédente, certificat de transfert, fiche de renseignements signée). Chaque pièce est cochée `fournie / en attente / dispensée` avec la date de réception. | P1 |
| RG-113 | Un dossier incomplet **n'empêche jamais** l'inscription ni la présence en classe (P4). Il génère une **relance** automatique au tuteur et figure dans l'état « Dossiers incomplets » du secrétariat. | P1 |
| RG-114 | La **réinscription en masse** permet de sélectionner tous les élèves admis d'une classe et de les inscrire dans la classe de niveau supérieur de l'année suivante en une opération, avec génération automatique des échéanciers. Les redoublants sont traités séparément. | P1 |
| RG-115 | À l'inscription, l'**échéancier de frais** est généré automatiquement depuis la grille des frais applicable (niveau × section × régime tarifaire), avec les dates d'échéance du calendrier de l'année (voir Module 2). | P1 |
| RG-116 | L'inscription imprime automatiquement : la **fiche d'inscription** (A4, à signer par le tuteur), le **reçu** des frais réglés (thermique), et la **carte scolaire** de l'élève si le paramétrage l'active. | P1 |
| RG-117 | L'**annulation d'inscription** est possible tant qu'aucune note n'a été enregistrée ; sinon, seul un changement de statut (`ABANDON`, `TRANSFERE`) est autorisé. Les sommes encaissées ne sont jamais effacées : elles font l'objet d'un remboursement ou d'un avoir explicites. | P1 |
| RG-118 | Un élève **transféré en cours d'année** conserve son historique de notes, lequel figure sur une **attestation de scolarité et de notes** imprimable, accompagnée du **certificat de transfert**. | P2 |

### 1.2.3 Répartition libre et dynamique dans les classes

| Réf | Règle | Prio |
|---|---|---|
| RG-120 | La capacité d'une classe est une **valeur indicative**. Le dépassement est autorisé : le système affiche un avertissement visuel (« 6ᵉ A : 72 élèves — capacité indicative 60 ») mais **n'oppose aucun refus** et n'exige aucune confirmation répétitive. | P1 |
| RG-121 | Un élève peut être **muté de classe à tout moment** de l'année. La mutation est datée, motivée, journalisée, et **conserve toutes les notes déjà obtenues** (les notes sont attachées à l'élève et à la matière, pas à la classe). | P1 |
| RG-122 | Le bulletin d'un élève muté en cours de séquence mentionne la classe d'appartenance à la date de clôture de la séquence, et son **rang est calculé dans sa classe d'arrivée**. Une note de bas de bulletin signale la mutation. | P1 |
| RG-123 | **Répartition assistée** (aide à la décision, jamais automatique sans validation) : proposition d'une ventilation équilibrée selon des critères pondérables — effectif, mixité filles/garçons, moyenne de l'année précédente, redoublants, section linguistique, fratries regroupées, distance domicile. La direction accepte, modifie par glisser-déposer, ou ignore. | P2 |
| RG-124 | **Mutation en masse** : sélection multiple d'élèves et déplacement vers une autre classe en une opération (cas de création d'une classe supplémentaire en octobre après afflux d'inscriptions). | P2 |
| RG-125 | Ouverture et fermeture de classes en cours d'année autorisées. À la fermeture, les élèves doivent être réaffectés ; le système propose une répartition et empêche seulement de laisser un élève sans classe. | P2 |

### 1.2.4 Dotation des uniformes — 50 premiers inscrits complets

| Réf | Règle | Prio |
|---|---|---|
| RG-130 | La campagne de dotation est **paramétrable** : libellé, année scolaire, **quota (50 par défaut)**, date d'ouverture, date de clôture éventuelle, critère d'éligibilité, nature de la dotation (tenue complète, tenue de sport, kit), et périmètre (tous niveaux, ou niveaux ciblés). Le quota est une donnée, pas une constante de code. | P1 |
| RG-131 | Le critère d'éligibilité par défaut est : **inscription complète** au sens de RG-111 (dossier requis satisfait **et** frais d'entrée paramétrés intégralement réglés). Le paramétrage permet d'exiger en plus un niveau de versement minimal. | P1 |
| RG-132 | Le **rang d'éligibilité** est attribué au moment exact où la condition est remplie, par un compteur atomique incrémenté dans la même transaction que l'encaissement ou la validation de dossier qui déclenche l'éligibilité. **Aucune possibilité de rang en double ni d'ordre contestable** : l'horodatage à la seconde et le rang sont figés et affichés. | P1 |
| RG-133 | Les élèves de rang 1 à 50 obtiennent le statut `BENEFICIAIRE`. Au-delà du quota, statut `LISTE_ATTENTE` avec rang de file. Si un bénéficiaire perd son éligibilité (annulation d'inscription, contre-passation ramenant le règlement sous le seuil), le premier de la liste d'attente est **promu automatiquement** et notifié. | P1 |
| RG-134 | La **remise physique** est un acte distinct de l'éligibilité : elle enregistre la date, la taille remise, la quantité, l'agent remettant, et imprime un **bon de dotation** signé par le tuteur. Un bénéficiaire peut être éligible sans avoir encore reçu sa tenue. | P1 |
| RG-135 | **Gestion de stock** des tenues par taille : entrées (livraisons fournisseur), sorties (remises), inventaire, seuil d'alerte par taille. Une remise impossible faute de stock est enregistrée comme `EN_ATTENTE_STOCK` et ne fait pas perdre le droit. | P2 |
| RG-136 | La dotation est **traçable et non répétable** : un même élève ne peut recevoir deux fois la même campagne. Toute remise exceptionnelle hors campagne exige une autorisation du Promoteur ou du Principal, avec motif. | P1 |
| RG-137 | Tableau de bord de campagne en temps réel : « 37 / 50 places attribuées · 29 tenues remises · 8 en attente de stock · 12 en liste d'attente », avec la liste ordonnée et exportable, affichée en salle de secrétariat. | P1 |
| RG-138 | Valorisation comptable : la dotation gratuite est enregistrée comme **charge promotionnelle** (coût unitaire × quantité) et non comme une recette, et apparaît dans le tableau de bord du promoteur comme investissement de campagne de recrutement. | P2 |

## 1.3 User Stories du Module 1

**US-101 — Inscrire un nouvel élève en moins de 5 minutes** (P1)
> En tant que **Secrétaire**, je veux inscrire un nouvel élève, encaisser ses frais d'entrée et lui remettre ses documents en une seule séance, afin de ne pas faire attendre les familles le jour de la rentrée.

- *Étant donné* le formulaire d'inscription, *quand* je saisis nom, prénom, sexe, date de naissance, niveau et un tuteur avec téléphone, *alors* je peux valider : ce sont les seuls champs bloquants.
- *Quand* je valide, *alors* le système attribue un matricule unique au format `CPBN-26-NNNN`, crée l'échéancier de frais, ouvre l'écran d'encaissement pré-rempli du montant d'entrée, et tout ceci dans une transaction unique.
- *Quand* je saisis un nom déjà proche d'un élève existant avec la même date de naissance, *alors* une alerte de doublon s'affiche avec la fiche candidate et trois actions : « c'est le même élève », « ce sont deux élèves différents », « annuler ».
- *Quand* l'inscription est validée et l'encaissement effectué, *alors* la fiche d'inscription A4 et le reçu thermique s'impriment **sans aucune boîte de dialogue**, et un SMS est mis en file pour le tuteur.
- *Étant donné* une coupure de courant juste après ma validation, *quand* l'application redémarre, *alors* l'élève est inscrit avec son reçu (opération complète) ou totalement absent (opération annulée) — jamais un état intermédiaire.

**US-102 — Ne jamais bloquer une décision d'effectif** (P1)
> En tant que **Principal**, je veux pouvoir placer un 73ᵉ élève dans une classe prévue pour 60, parce que c'est ma décision de gestion et que le logiciel n'a pas à s'y opposer.

- *Étant donné* une classe à 72 élèves pour une capacité indicative de 60, *quand* j'y affecte un élève supplémentaire, *alors* l'affectation est enregistrée sans confirmation supplémentaire, et un indicateur orange apparaît à côté de la classe.
- *Étant donné* ce dépassement, *alors* le tableau de bord signale la classe en surcharge et propose l'ouverture d'une classe parallèle, sans imposer d'action.

**US-103 — Réinscrire une classe entière en une opération** (P1)
> En tant que **Secrétaire**, je veux réinscrire les 58 admis de la 6ᵉ A en 5ᵉ A pour l'année suivante en une seule action, afin d'éviter 58 saisies identiques.

- *Étant donné* la classe 6ᵉ A de l'année clôturée avec ses décisions de fin d'année, *quand* je lance la réinscription en masse vers 5ᵉ A, *alors* le système présente la liste avec leur décision (admis / redouble / exclu), présélectionne les admis, et me laisse décocher.
- *Quand* je confirme, *alors* les inscriptions sont créées avec le type `REINSCRIPTION`, les matricules et dossiers élèves sont conservés, les échéanciers de l'année N+1 sont générés, et un rapport indique « 56 réinscrits, 2 ignorés ».
- *Étant donné* un redoublant, *quand* je le réinscris, *alors* son type est `REDOUBLANT`, son niveau reste identique, et le paramétrage tarifaire du redoublement (éventuelle majoration ou remise) s'applique.

**US-104 — Piloter la dotation des uniformes sans contestation** (P1)
> En tant que **Principal**, je veux que les 50 premières tenues offertes soient attribuées selon un ordre incontestable, afin de pouvoir répondre à un parent qui affirme avoir été le 48ᵉ.

- *Étant donné* une campagne ouverte avec un quota de 50, *quand* un élève remplit la condition d'inscription complète, *alors* il reçoit immédiatement un rang d'éligibilité avec un horodatage à la seconde, visible sur sa fiche et sur le tableau de campagne.
- *Étant donné* deux inscriptions complètes simultanées, *alors* les rangs sont distincts et ordonnés par l'horodatage de la transaction : le compteur est atomique et ne produit jamais d'ex æquo.
- *Étant donné* le 51ᵉ éligible, *alors* il est placé en liste d'attente avec la position 1, et un message clair l'indique au guichet pour être expliqué au parent.
- *Étant donné* un bénéficiaire de rang 12 dont l'inscription est annulée, *quand* l'annulation est enregistrée, *alors* le premier de la liste d'attente devient bénéficiaire, l'événement est journalisé, et une notification est mise en file.
- *Quand* je remets physiquement une tenue, *alors* je saisis la taille et la quantité, un bon de dotation s'imprime pour signature, et le stock de cette taille est décrémenté.

**US-105 — Retrouver un élève instantanément** (P1)
> En tant que **Économe**, je veux retrouver un élève par n'importe quelle information partielle, car les parents se présentent au guichet sans matricule.

- *Étant donné* le champ de recherche universelle, *quand* je saisis un fragment de nom, un matricule partiel, un numéro de téléphone de tuteur ou un numéro de reçu, *alors* les résultats apparaissent en moins de 300 ms avec photo, classe, statut de scolarité et solde.
- *Quand* je saisis un nom mal orthographié, *alors* la recherche phonétique et tolérante aux fautes retourne quand même le bon élève.

**US-106 — Consolider une fratrie** (P2)
> En tant que **Économe**, je veux voir le solde consolidé d'une famille, afin de discuter une seule fois avec un parent de trois enfants.

- *Étant donné* un tuteur avec 3 enfants inscrits, *quand* j'ouvre sa fiche famille, *alors* je vois le total facturé, le total versé et le solde par enfant et consolidés, et je peux encaisser un versement unique **réparti** entre les enfants selon une clé que je contrôle.
- *Quand* j'encaisse un versement réparti, *alors* un seul reçu est imprimé, détaillant la ventilation par enfant et par poste.

---

# Module 2 — Caisse et Facturation

## 2.1 Objectifs du module

Faire de chaque franc entrant une écriture traçable, numérotée, non falsifiable et non supprimable ; permettre à l'économe d'encaisser très vite ; donner à la direction un bilan de caisse quotidien fiable et un pilotage du recouvrement.

## 2.2 Règles de gestion

### 2.2.1 Structure de facturation

| Réf | Règle | Prio |
|---|---|---|
| RG-200 | Un **poste de frais** est paramétrable : code, libellé FR/EN, nature (`PENSION`, `APEE`, `INSCRIPTION`, `UNIFORME`, `EXAMEN`, `ASSURANCE`, `CARTE_SCOLAIRE`, `INFORMATIQUE`, `SPORT`, `AUTRE`), caractère obligatoire ou optionnel, remboursable ou non, affectation comptable, et priorité d'imputation. | P1 |
| RG-201 | La **grille des frais** croise poste × niveau × section × régime tarifaire et porte un montant, avec date d'effet (RG-007). Exemple de structure (montants à confirmer par la direction) : pension annuelle par niveau, APEE, frais d'inscription, tenue, carte scolaire, assurance, frais d'examen BEPC pour les 3ᵉ. | P1 |
| RG-202 | Le **régime tarifaire** permet des tarifs différenciés sans bricolage : `NORMAL`, `REDOUBLANT`, `FRATRIE` (remise à partir du 2ᵉ enfant), `ENFANT_PERSONNEL`, `BOURSIER`, `CAS_SOCIAL`, `TRANSFERT_TARDIF`. Le régime est attribué à l'inscription et modifiable avec validation hiérarchique. | P1 |
| RG-203 | La **pension est fractionnée en tranches** (3 par défaut), chaque tranche ayant un pourcentage ou un montant fixe et une date d'échéance paramétrable dans le calendrier de l'année (ex. T1 à la rentrée, T2 en décembre, T3 en mars). | P1 |
| RG-204 | À l'inscription, le système génère l'**échéancier individuel** : une ligne par poste et par tranche, avec montant dû, date d'échéance, montant réglé et solde. L'échéancier est l'unique référence du « combien doit cet élève ». | P1 |
| RG-205 | Un **échéancier individuel négocié** est possible (parent qui paie par petits montants hebdomadaires) : il remplace l'échéancier standard, exige une validation du Principal, et est imprimé en deux exemplaires signés (engagement de paiement). | P2 |
| RG-206 | **Remise / exonération** : montant ou pourcentage, sur un ou plusieurs postes, avec motif obligatoire choisi dans une liste (cas social, enfant du personnel, fratrie, mérite, geste commercial), validée par le Promoteur ou le Principal (RG-SOD-04). Elle réduit le montant dû, **n'est pas un encaissement**, et est isolée dans les états pour mesurer le coût des gestes commerciaux. | P1 |
| RG-207 | **Frais annexes ponctuels** : une facturation peut être ajoutée en cours d'année à un élève ou à un groupe d'élèves (sortie pédagogique, duplicata de carte, casse de matériel, frais de retard), avec échéance propre. | P1 |
| RG-208 | Toute facturation et toute remise sont des écritures **datées et immuables** : leur correction se fait par annulation traçable, jamais par modification. | P1 |

### 2.2.2 Encaissement et reçus

| Réf | Règle | Prio |
|---|---|---|
| RG-210 | Un **encaissement** enregistre : élève, date, montant total, mode de règlement (`ESPECES`, `MOBILE_MONEY_MTN`, `MOBILE_MONEY_ORANGE`, `CHEQUE`, `VIREMENT`, `AUTRE`), référence externe éventuelle, nom du payeur, lien de parenté, caissier, session de caisse, ventilation par poste, observations. | P1 |
| RG-211 | **Imputation automatique intelligente** : par défaut, le montant versé est imputé dans l'ordre de priorité paramétré (par exemple : frais d'inscription → APEE → tranche 1 de pension → tranche 2 → …), en réglant d'abord les postes échus les plus anciens. L'économe peut **surcharger manuellement** la ventilation avant validation. | P1 |
| RG-212 | Le **numéro de reçu** est séquentiel, **sans trou**, au format `AA-SSS-NNNNNN` (année courte, code site, compteur). Il est attribué dans la transaction d'encaissement par un compteur verrouillé. Un trou dans la séquence est impossible par construction, et un contrôle quotidien vérifie la continuité. | P1 |
| RG-213 | **Interdiction absolue de suppression ou de modification** d'un encaissement. Techniquement : aucune commande applicative de `DELETE`/`UPDATE` sur la table des écritures, et un trigger de base de données rejetant toute tentative (voir `sql/schema.sql`). La seule correction est la **contre-passation**. | P1 |
| RG-214 | La **contre-passation** crée une écriture **négative et liée** à l'écriture d'origine : elle porte son propre numéro de reçu (dans la même série, marqué `ANNULATION`), un motif obligatoire, l'identité du demandeur et celle du validateur (rôles distincts, RG-SOD-01), et l'horodatage. L'écriture d'origine reste visible, marquée `CONTRE-PASSEE`. | P1 |
| RG-215 | La contre-passation exige la **validation par le Principal ou le Promoteur** avec code PIN. Hors ligne, la validation locale du Principal suffit ; si seul le Promoteur est habilité et qu'il est absent, la demande est mise en attente et lui est poussée via la PWA. | P1 |
| RG-216 | **Chaînage cryptographique** : chaque écriture financière stocke `empreinte = SHA-256(numéro ‖ date ‖ montant ‖ élève ‖ ventilation ‖ empreinte_précédente)`. Toute altération directe de la base est détectable par vérification de la chaîne, exécutée à chaque démarrage et à chaque arrêté de caisse. | P1 |
| RG-217 | Impression du reçu : conforme à EN-PRN-01 à EN-PRN-08. Le reçu porte le montant **en chiffres et en lettres** (en français, et en anglais pour la section anglophone), le solde restant, la prochaine échéance et un QR Code de vérification. | P1 |
| RG-218 | **Réimpression** toujours possible, marquée `DUPLICATA n°k`, journalisée avec motif. Le montant et le numéro restent identiques à l'original : un duplicata n'est jamais un nouveau reçu. | P1 |
| RG-219 | **Encaissement multi-élèves** (fratrie) : un versement unique ventilé sur plusieurs élèves, un seul reçu détaillé, mais autant de lignes d'imputation que d'élèves et de postes concernés. | P2 |
| RG-220 | **Avance sur frais futurs** : un versement excédant le total dû est accepté et enregistré comme `AVOIR` au crédit de l'élève, automatiquement imputé sur la prochaine facturation. Jamais de rejet d'un parent qui veut payer davantage. | P2 |
| RG-221 | **Remboursement** : sortie de caisse liée à un avoir ou à une annulation d'inscription, avec validation hiérarchique, motif, pièce justificative et reçu de remboursement signé par le bénéficiaire. | P2 |

### 2.2.3 Session de caisse, arrêté et bilan quotidien

| Réf | Règle | Prio |
|---|---|---|
| RG-230 | Une **session de caisse** est ouverte par un caissier avec un **fonds de caisse initial déclaré**, et fermée par un **arrêté** : total encaissé par mode de règlement, total des sorties, solde théorique, **solde physique compté déclaré**, écart, justification obligatoire de l'écart s'il est non nul. | P1 |
| RG-231 | Un caissier ne peut avoir qu'une session ouverte à la fois. Une session non fermée en fin de journée déclenche une alerte au Principal et à la connexion suivante du caissier. | P1 |
| RG-232 | L'**arrêté de caisse** est imprimé (thermique et/ou A4), signé par le caissier et contresigné par le Principal ou le Promoteur. Il devient immuable après signature. | P1 |
| RG-233 | Le **bilan de caisse quotidien** présente : nombre de reçus émis (avec le premier et le dernier numéro, permettant le contrôle de continuité), total par poste de frais, total par mode de règlement, contre-passations du jour avec motifs, remises accordées, sorties de caisse, comparaison au même jour de l'année précédente. | P1 |
| RG-234 | **Sorties de caisse** (dépenses) : catégorie paramétrable (fournitures, transport, entretien, avance sur salaire, frais divers), bénéficiaire, motif, pièce justificative scannée ou numéro de pièce, validation requise au-delà d'un seuil paramétrable. | P1 |
| RG-235 | **Coffre et transferts** : mouvement de la caisse vers le coffre ou la banque, avec bordereau imprimé, pour ne pas laisser la caisse gonfler artificiellement. Suivi du solde de chaque emplacement de trésorerie. | P2 |
| RG-236 | Contrôles automatiques de cohérence exécutés à chaque arrêté : continuité des numéros de reçus, égalité `somme des imputations = montant de l'encaissement` pour chaque écriture, intégrité de la chaîne d'empreintes, égalité `total échéanciers réglés = total encaissé`. Toute anomalie déclenche un rapport d'alerte au Principal et au Promoteur. | P1 |

### 2.2.4 Recouvrement

| Réf | Règle | Prio |
|---|---|---|
| RG-240 | **État des impayés** filtrable par classe, niveau, poste, tranche, ancienneté de la créance, montant, et exportable. Colonnes : élève, classe, tuteur, téléphone, dû, versé, solde, jours de retard, date et canal de la dernière relance, engagement de paiement éventuel. | P1 |
| RG-241 | **Relances automatiques** : à J-5 de l'échéance (rappel courtois), à J+3 (relance), à J+15 (relance ferme), à J+30 (convocation du tuteur). Gabarits paramétrables, canal SMS/WhatsApp, journalisation de chaque relance. | P1 |
| RG-242 | **Convocation et engagement de paiement** : édition d'une convocation nominative, enregistrement de l'entretien et d'un engagement de paiement daté, suivi du respect de l'engagement. | P2 |
| RG-243 | Conséquences d'un impayé : paramétrables et **jamais automatiques** sur la scolarité de l'enfant. Le système peut signaler « bulletin sous réserve de règlement » ou « non autorisé à composer » **si et seulement si** la direction active l'option, laquelle reste surchargeable au cas par cas. Le principe P4 prévaut : la direction décide. | P1 |
| RG-244 | **Certificat de non-redevance** imprimable pour un élève à jour de ses frais (utile pour les transferts et les examens). | P2 |

## 2.3 User Stories du Module 2

**US-201 — Encaisser en moins de 20 secondes** (P1)
> En tant que **Économe**, le jour de la rentrée, je veux encaisser un versement et remettre le reçu en moins de 20 secondes, afin d'absorber une file de 40 parents.

- *Étant donné* l'écran de caisse ouvert, *quand* j'appuie sur `F2`, saisis un matricule ou un fragment de nom, choisis l'élève au clavier, saisis le montant et valide par `Ctrl+S`, *alors* l'imputation par défaut est proposée, l'écriture est enregistrée et le reçu sort de l'imprimante thermique en moins de 2 secondes, sans aucune fenêtre intermédiaire.
- *Étant donné* un versement de 30 000 FCFA pour un élève devant 15 000 d'inscription et 45 000 de pension, *alors* la ventilation proposée est 15 000 sur l'inscription puis 15 000 sur la tranche 1 de pension, conformément à l'ordre de priorité paramétré, et je peux la modifier avant validation.
- *Étant donné* l'imprimante thermique éteinte, *quand* je valide, *alors* l'encaissement est enregistré, un message discret indique « reçu en attente d'impression », et le reçu s'imprime dès que l'imprimante est rallumée, sans double saisie.

**US-202 — Corriger une erreur de caisse sans jamais effacer** (P1)
> En tant que **Économe**, je veux corriger un encaissement de 50 000 saisi par erreur à 500 000, sachant que je n'ai pas le droit de le supprimer.

- *Étant donné* un reçu erroné, *quand* j'ouvre l'écriture, *alors* aucun bouton « Supprimer » ni « Modifier » n'existe : seul « Demander une contre-passation » est proposé.
- *Quand* je saisis le motif et soumets, *alors* la demande est en attente de validation par le Principal ou le Promoteur, et l'écriture d'origine reste intacte et visible.
- *Quand* le Principal valide avec son code PIN, *alors* une écriture négative liée est créée avec son propre numéro de reçu, l'écriture d'origine est marquée `CONTRE-PASSEE`, l'échéancier de l'élève est recalculé, et un reçu d'annulation est imprimé.
- *Étant donné* une tentative de suppression directe en base de données par un tiers, *quand* le contrôle d'intégrité s'exécute au démarrage, *alors* la rupture de chaîne est détectée et un rapport d'alerte est produit pour le Promoteur.
- *Étant donné* que je suis à la fois l'auteur de l'encaissement, *alors* je ne peux pas valider ma propre contre-passation (RG-SOD-01).

**US-203 — Arrêter la caisse et prouver le compte** (P1)
> En tant que **Économe**, je veux clôturer ma journée en comptant mon numéraire et en justifiant tout écart, pour ne jamais être mis en cause.

- *Étant donné* ma session ouverte avec un fonds initial de 20 000 FCFA, *quand* je lance l'arrêté (`F8`), *alors* le système affiche le total théorique par mode de règlement et me demande le montant physiquement compté.
- *Quand* je déclare 342 000 FCFA alors que le théorique est 345 000, *alors* un écart de −3 000 est calculé et une justification est **obligatoire** avant clôture.
- *Quand* je clôture, *alors* l'arrêté est imprimé pour signature, les contrôles de cohérence (RG-236) sont exécutés, et le résultat est poussé au promoteur à la prochaine synchronisation.
- *Étant donné* un trou dans la numérotation des reçus détecté par le contrôle, *alors* la clôture est possible mais un rapport d'anomalie critique est généré et notifié au Promoteur.

**US-204 — Piloter le recouvrement sans y passer ses journées** (P1)
> En tant que **Principal**, je veux savoir chaque lundi qui n'a pas payé, de combien, depuis combien de temps, et lancer les relances en une action.

- *Étant donné* l'état des impayés, *quand* je filtre sur « retard > 15 jours » et « solde > 10 000 FCFA », *alors* j'obtiens la liste avec les coordonnées des tuteurs et je peux la trier par montant décroissant.
- *Quand* je sélectionne la liste et clique sur « Relancer », *alors* une prévisualisation du message m'est présentée avec le nombre de destinataires et le **coût estimé en FCFA**, et après confirmation les messages sont mis en file.
- *Étant donné* l'absence d'Internet, *alors* les relances restent en file et partent automatiquement à la prochaine fenêtre de synchronisation, sans action de ma part.
- *Étant donné* un tuteur de 3 enfants tous en retard, *alors* il reçoit **un seul** message consolidé (RG anti-doublon EN-NOT-04).

**US-205 — Accorder une remise sous contrôle** (P1)
> En tant que **Promoteur**, je veux accorder une remise de 50 % à un orphelin, en gardant la trace du coût de ma décision.

- *Étant donné* une demande de remise saisie par l'économe avec le motif « cas social », *quand* je la valide depuis ma PWA avec mon code PIN, *alors* l'échéancier de l'élève est réduit, la remise est enregistrée comme telle (et **non** comme un encaissement), et le secrétariat est notifié.
- *Étant donné* le rapport de fin de mois, *alors* le total des remises accordées apparaît en ligne distincte, ventilé par motif, avec le manque à gagner correspondant.

---

# Module 3 — Évaluation pédagogique et bulletins MINESEC

## 3.1 Objectifs du module

Produire des bulletins conformes à la présentation MINESEC en APC, exacts, rapides, verrouillés et vérifiables, en réduisant le travail du censeur de plusieurs semaines à quelques heures.

## 3.2 Règles de gestion

### 3.2.1 Structure de l'évaluation

| Réf | Règle | Prio |
|---|---|---|
| RG-300 | Le calendrier pédagogique comporte **6 séquences** et **3 trimestres** (RG-003). La note de séquence par matière est la moyenne **pondérée** des évaluations de la séquence. | P1 |
| RG-301 | Les **types d'évaluation** sont paramétrables avec un poids : par défaut `INTERROGATION` (poids 1), `DEVOIR` (poids 2), `TRAVAIL_PRATIQUE` (poids 1), `EVALUATION_SEQUENTIELLE` (poids 2). Le paramétrage par défaut peut être simplifié à une évaluation unique par séquence si la direction le souhaite. | P1 |
| RG-302 | Toute note est exprimée **sur le barème de la matière (20 par défaut)**, avec au plus 2 décimales. Bornage strict : `0 ≤ note ≤ barème`. Une note hors bornes est rejetée à la saisie, quel que soit le mode (A, B ou C). | P1 |
| RG-303 | Valeurs spéciales admises en lieu et place d'une note : `ABS` (absent non justifié, comptée 0 dans la moyenne, paramétrable), `ABJ` (absent justifié, **neutralisée** — exclue du calcul), `DISP` (dispensé, neutralisée), `NN` (non noté, neutralisée). Le traitement de `ABS` est un paramètre d'établissement. | P1 |
| RG-304 | La **moyenne de matière sur la séquence** = Σ(note × poids du type) / Σ(poids des évaluations prises en compte), arrondie à 2 décimales. Si toutes les évaluations sont neutralisées, la matière est `non évaluée` et exclue de la moyenne générale de l'élève (avec mention sur le bulletin). | P1 |
| RG-305 | La **moyenne générale de séquence** = Σ(moyenne de matière × coefficient) / Σ(coefficients des matières effectivement évaluées), arrondie à 2 décimales. Le total des points et le total des coefficients figurent sur le bulletin. | P1 |
| RG-306 | La **moyenne de trimestre** par matière = moyenne arithmétique des deux moyennes de séquence du trimestre (paramétrable en moyenne pondérée si la direction l'exige). La moyenne générale de trimestre est recalculée sur les moyennes trimestrielles de matière, **et non comme la moyenne des deux moyennes générales de séquence** (les deux méthodes divergent et la première est la méthode officielle). | P1 |
| RG-307 | La **moyenne annuelle** par matière = moyenne des 3 moyennes trimestrielles (pondérations paramétrables, égales par défaut). La moyenne générale annuelle en découle par la même formule coefficientée. | P1 |
| RG-308 | Les **moyennes par domaine APC** sont calculées comme moyennes coefficientées des matières du domaine et figurent sur le bulletin, avec l'appréciation du domaine. | P1 |
| RG-309 | Formules détaillées, cas limites et exemples chiffrés complets : voir Annexe `docs/08` §2. Chaque formule est couverte par un test unitaire nommé d'après sa règle. | P1 |

### 3.2.2 Rangs, mentions et statistiques

| Réf | Règle | Prio |
|---|---|---|
| RG-310 | Le **rang** est calculé par classe sur la moyenne générale, en ordre décroissant, avec gestion des ex æquo : deux élèves à 14,25 sont tous deux `3ᵉ ex`, et le suivant est `5ᵉ` (rang de type « compétition »). Affichage sous la forme `3ᵉ ex / 58`. | P1 |
| RG-311 | Le rang est également calculé **par matière** dans la classe, et **par niveau** (tous élèves d'un même niveau) — ce dernier étant optionnel sur la maquette du bulletin. | P1 |
| RG-312 | Le rang n'est calculé que pour les élèves ayant une moyenne générale ; les élèves sans aucune note évaluée sont listés hors classement avec la mention `NON CLASSE`. | P1 |
| RG-313 | Les **mentions/appréciations** sont paramétrables par plage de moyenne. Valeurs par défaut : `< 6` Très Faible · `6 – <8` Faible · `8 – <10` Insuffisant · `10 – <12` Passable · `12 – <14` Assez Bien · `14 – <16` Bien · `16 – <18` Très Bien · `≥ 18` Excellent. Chaque plage porte aussi un libellé anglais et un **niveau de maîtrise APC** (`Non Acquis`, `En cours d'acquisition`, `Acquis`, `Expert`). | P1 |
| RG-314 | Statistiques de classe imprimées sur le bulletin et dans le PV : moyenne de la classe, plus forte moyenne, plus faible moyenne, écart-type, taux de réussite (≥ 10), effectif évalué. Par matière : moyenne, min, max, nombre de moyennes ≥ 10. | P1 |
| RG-315 | Tableau de répartition des moyennes par tranche (0-5, 5-8, 8-10, 10-12, 12-14, 14-16, 16-20) par classe et par matière, pour les conseils d'enseignement et les rapports MINESEC. | P2 |
| RG-316 | Le **profil de classe** identifie automatiquement les matières en difficulté (moyenne de classe < 10) et les signale au censeur pour le conseil d'enseignement. | P2 |

### 3.2.3 Cycle de vie des notes et verrouillage

| Réf | Règle | Prio |
|---|---|---|
| RG-320 | Cycle de vie d'une **fiche de notes** (classe × matière × séquence) : `A_SAISIR` → `EN_COURS` → `SOUMISE` (par l'enseignant) → `VALIDEE` (par le censeur) → `VERROUILLEE`. Après verrouillage, plus aucune modification n'est possible sans déverrouillage explicite. | P1 |
| RG-321 | Le **verrouillage de séquence** est un acte du censeur, global ou par classe. Il conditionne la production des bulletins officiels : avant verrouillage, toute édition porte le filigrane `BROUILLON` (EN-PRN-14). | P1 |
| RG-322 | Le **déverrouillage** exige : porteur de `pedagogie.note.deverrouiller` distinct du saisisseur (RG-SOD-03), motif obligatoire, périmètre restreint (une fiche, voire une seule note), et journalisation complète. Tout déverrouillage déclenche un **recalcul en cascade** (moyennes, rangs, trimestres, annuel) et **invalide les bulletins déjà générés**, qui doivent être réédités et marqués `ÉDITION N°k — RECTIFICATIF`. | P1 |
| RG-323 | Le **suivi de complétude** affiche en permanence, pour la séquence ouverte, une grille classes × matières avec le taux de saisie et un code couleur, plus le nom de l'enseignant responsable et la date limite. C'est l'écran de pilotage principal du censeur en fin de séquence. | P1 |
| RG-324 | **Relance des enseignants retardataires** : à J-3 de la date limite puis à J+1, envoi automatique d'un SMS/WhatsApp nominatif listant les fiches manquantes. | P2 |
| RG-325 | Historique de valeur : toute modification d'une note conserve l'ancienne valeur, la nouvelle, l'auteur, l'horodatage, le canal et le motif. La suppression d'une note est impossible : on la remplace par `NN` avec traçabilité. | P1 |
| RG-326 | **Report automatique des notes** entre deux classes en cas de mutation d'élève (RG-121) : aucune ressaisie, la note suit l'élève. | P1 |

### 3.2.4 Conseil de classe et décisions

| Réf | Règle | Prio |
|---|---|---|
| RG-330 | Un **conseil de classe** est tenu par séquence ou par trimestre. Il enregistre : date, présents, appréciation générale du professeur titulaire par élève, appréciation du conseil, distinctions et sanctions de travail. | P2 |
| RG-331 | **Distinctions paramétrables** : `TABLEAU_HONNEUR` (moyenne ≥ 14 par défaut), `ENCOURAGEMENTS` (≥ 12 avec progression), `FELICITATIONS` (≥ 16), `AVERTISSEMENT_TRAVAIL` (< 8), `BLAME_TRAVAIL` (< 6 avec discipline défavorable). Le système **propose** selon les seuils ; le conseil **décide** et peut surcharger avec motif. | P2 |
| RG-332 | **Appréciations assistées** : proposition automatique d'un texte d'appréciation cohérent avec la moyenne, la progression par rapport à la séquence précédente, l'assiduité et la discipline, à partir d'une bibliothèque de formulations paramétrable. Le professeur titulaire modifie librement. Aucune appréciation n'est imprimée sans validation humaine. | P2 |
| RG-333 | **Décision de fin d'année** par élève : `ADMIS`, `ADMIS_SOUS_RESERVE`, `REDOUBLE`, `EXCLU`, `ORIENTE`, `NON_STATUE`, avec seuils proposés et surcharge par le conseil. Cette décision alimente la réinscription en masse (RG-114). | P1 |
| RG-334 | Édition du **procès-verbal de conseil de classe** : liste ordonnée par rang, moyennes par matière, décisions, distinctions, signatures du titulaire, du censeur et du principal. | P2 |

### 3.2.5 Bulletin officiel

| Réf | Règle | Prio |
|---|---|---|
| RG-340 | Le bulletin, sur **une seule page A4**, comporte : en-tête bilingue officiel (République, devise nationale, MINESEC, délégations régionale et départementale), identification de l'établissement avec sa devise « Excellence – Discipline – Réussite », photo de l'élève (optionnelle), identification de l'élève (nom, matricule, date et lieu de naissance, sexe, classe, effectif, redoublant O/N), période (séquence / trimestre / année). | P1 |
| RG-341 | Corps du bulletin : tableau des matières **groupées par domaine APC**, avec pour chaque matière — notes des évaluations, moyenne, coefficient, total de points, rang dans la matière, appréciation, nom de l'enseignant. Sous-totaux par domaine, puis total général des points et des coefficients. | P1 |
| RG-342 | Pied de bulletin : moyenne générale, rang / effectif, mention, moyennes comparatives (séquence précédente, moyenne de classe, plus forte et plus faible moyennes de la classe), **bilan d'assiduité et de discipline** (heures d'absence justifiées/non justifiées, retards, sanctions — voir Module 5), distinctions, appréciation du professeur titulaire, visa du principal, cachet, **QR Code de vérification**, date d'édition et numéro d'édition. | P1 |
| RG-343 | Le bulletin est **bilingue** dans ses intitulés (français / anglais) pour un établissement bilingue, et intégralement en anglais pour les élèves de la section anglophone. | P1 |
| RG-344 | La maquette est **pilotée par paramétrage** (blocs affichables, ordre des domaines, seuils, textes d'en-tête, logo, cachet) et non codée en dur, afin d'absorber une évolution de la présentation officielle MINESEC sans nouvelle version logicielle. | P1 |
| RG-345 | Types de bulletins produits : **séquentiel** (1 à 6), **trimestriel** (récapitulant les 2 séquences du trimestre), **annuel** (récapitulant les 3 trimestres, avec la décision de fin d'année). | P1 |
| RG-346 | **Publication** : acte explicite du censeur rendant les bulletins visibles dans la PWA Parents et déclenchant la notification aux familles. Une édition non publiée reste interne. | P1 |
| RG-347 | Tout bulletin édité est archivé en PDF avec son empreinte SHA-256 et son numéro d'édition. Une réédition à l'identique est toujours possible ; une réédition après correction est numérotée et marquée `RECTIFICATIF`, l'ancienne version restant archivée. | P1 |
| RG-348 | Documents pédagogiques complémentaires : **relevé de notes** (sur demande), **liste de classe avec moyennes**, **palmarès** par classe et par niveau, **tableau d'honneur** affichable, **fiche de suivi individuel** pluriannuelle (évolution des moyennes sur toute la scolarité). | P2 |

## 3.3 User Stories du Module 3

**US-301 — Saisir 58 notes en moins de 4 minutes** (P1)
> En tant qu'**Enseignant**, lors de la journée de saisie, je veux saisir les notes de ma classe depuis mon téléphone connecté au hotspot du collège, sans jamais perdre ma saisie.

- *Étant donné* que je me connecte au Wi-Fi `CPB-NSANDAMOUN` et scanne le QR Code affiché, *alors* la page de saisie s'ouvre et je m'authentifie par matricule + code à 6 caractères.
- *Étant donné* que j'enseigne les Mathématiques en 5ᵉ A et 5ᵉ B, *alors* je ne vois que ces deux fiches, pour la séquence ouverte uniquement.
- *Quand* je saisis une note et valide, *alors* elle est enregistrée immédiatement (pas de bouton d'enregistrement global), le focus passe à l'élève suivant, et le compteur « 12/58 saisies · moyenne provisoire 11,20 » se met à jour.
- *Quand* je saisis `24` sur un barème de 20, *alors* la valeur est refusée immédiatement avec le message « la note doit être comprise entre 0 et 20 », sans effacer ma ligne.
- *Étant donné* que le Wi-Fi décroche au milieu de ma saisie, *quand* je continue à saisir, *alors* les notes sont conservées localement dans mon navigateur et synchronisées automatiquement au retour du signal, avec un témoin d'état explicite.
- *Quand* j'appuie sur « Je clôture et je soumets », *alors* la fiche passe en `SOUMISE`, je ne peux plus la modifier, et le censeur voit sa complétude passer à 100 %.

**US-302 — Collecter les notes d'un enseignant sans smartphone** (P1)
> En tant que **Censeur**, je veux remettre une clé USB à un vacataire qui n'a ni téléphone adapté ni disponibilité, et récupérer ses notes sans risque d'erreur.

- *Quand* je génère les fiches, *alors* un classeur Excel par classe et matière est créé sur la clé, pré-rempli des matricules et noms triés, avec des cellules de notes bornées à 0–20, une feuille d'instructions et un bordereau de remise imprimé pour signature.
- *Étant donné* le classeur rapporté, *quand* je l'importe, *alors* un rapport pré-import m'affiche : 56 notes valides, 1 note hors bornes, 1 matricule inconnu, moyenne de classe 11,4 — **avant toute écriture en base**.
- *Quand* je valide l'import, *alors* seules les lignes valides sont écrites, les anomalies restent listées pour traitement, et le lot est marqué consommé.
- *Quand* je tente de réimporter le même classeur, *alors* l'opération est refusée avec le message « ces notes ont déjà été importées le 14/02/2027 à 11h32 par M. X » (anti-double saisie).
- *Étant donné* un classeur dont un tiers a modifié les matricules, *quand* je l'importe, *alors* le contrôle de sceau détecte l'altération et le fichier est rejeté intégralement.

**US-303 — Piloter la complétude de la saisie** (P1)
> En tant que **Censeur**, je veux voir d'un seul écran quelles notes manquent à 3 jours de la clôture, et relancer les retardataires sans les appeler un par un.

- *Étant donné* la grille classes × matières, *alors* chaque cellule affiche le taux de saisie avec un code couleur (rouge 0 %, orange partiel, vert 100 %, bleu soumise, gris verrouillée) et, au survol, le nom de l'enseignant et la date limite.
- *Quand* je clique sur « Relancer les retardataires », *alors* chaque enseignant concerné reçoit un message nominatif listant ses fiches manquantes, et l'action est journalisée.

**US-304 — Produire tous les bulletins d'une séquence en une matinée** (P1)
> En tant que **Censeur**, je veux verrouiller la séquence, calculer et imprimer les bulletins de tout le collège dans la même matinée, sans Internet.

- *Étant donné* toutes les fiches validées, *quand* je verrouille la séquence 2, *alors* les moyennes, rangs, mentions, statistiques de classe et distinctions proposées sont calculés pour toutes les classes, avec un compte rendu de cohérence (élèves non classés, matières non évaluées, notes suspectes).
- *Quand* je lance l'impression des bulletins de la 5ᵉ A (62 élèves), *alors* un unique travail d'impression est envoyé à l'imprimante A4, avec barre de progression, et sans aucune boîte de dialogue.
- *Étant donné* un bourrage papier à la page 41, *quand* je relance, *alors* je peux reprendre à la page 41 sans réimprimer les 40 premières.
- *Étant donné* le verrouillage effectué, *alors* les bulletins ne portent plus le filigrane `BROUILLON` et chaque PDF est archivé avec son empreinte.
- *Étant donné* le calcul de 62 bulletins, *alors* il s'achève en moins de 10 secondes et la génération PDF en moins de 60 secondes (EN-PERF-04/05).

**US-305 — Corriger une note après verrouillage, proprement** (P1)
> En tant que **Censeur**, je veux corriger une note erronée découverte après remise des bulletins, en gardant la trace complète de la rectification.

- *Étant donné* une séquence verrouillée, *quand* je demande le déverrouillage d'une seule note, *alors* un motif est obligatoire et l'opération est journalisée avec mon identité.
- *Quand* la note est corrigée et la séquence reverrouillée, *alors* les moyennes, **rangs de toute la classe**, moyennes trimestrielles et annuelles sont recalculés en cascade automatiquement.
- *Alors* les bulletins affectés sont marqués comme à rééditer, et la nouvelle édition porte `ÉDITION N°2 — RECTIFICATIF` avec la date, l'ancienne version restant archivée et consultable.
- *Étant donné* que c'est moi qui avais saisi la note, *alors* je ne peux pas la déverrouiller moi-même : un second habilité doit intervenir (RG-SOD-03).

**US-306 — Vérifier l'authenticité d'un bulletin** (P1)
> En tant que **Principal** d'un autre établissement recevant un élève transféré, je veux vérifier qu'un bulletin présenté est authentique.

- *Étant donné* un bulletin papier, *quand* je scanne son QR Code avec un téléphone, *alors* une page publique affiche « Document authentique », l'établissement émetteur, l'élève, la période, la moyenne générale et le rang, sans exposer d'autres données personnelles.
- *Étant donné* un bulletin falsifié (moyenne retouchée à la main), *alors* la page affiche « Les données ne correspondent pas au document enregistré ».
- *Étant donné* l'absence d'Internet au secrétariat, *quand* je saisis le code court du QR dans l'application Desktop, *alors* la vérification de signature se fait **localement** et rend le même verdict.

---

# Module 4 — Quotas horaires et Paie

## 4.1 Objectifs du module

Payer l'heure réellement dispensée et prouvée, distinguer titulaires et vacataires, automatiser le calcul du brut au net, et produire des fiches et un livre de paie opposables.

## 4.2 Règles de gestion

### 4.2.1 Personnel et contrats

| Réf | Règle | Prio |
|---|---|---|
| RG-400 | Un **agent** (personnel enseignant ou non enseignant) porte : matricule interne, identité complète, date de naissance, sexe, situation matrimoniale, nombre d'enfants à charge (base des allocations et abattements), CNI, numéro CNPS, NIU fiscal, diplômes, téléphone, adresse, contact d'urgence, coordonnées de paiement (espèces, Mobile Money, banque). | P1 |
| RG-401 | Un agent a un ou plusieurs **contrats** successifs : type (`TITULAIRE_PERMANENT`, `VACATAIRE_HORAIRE`, `CONTRACTUEL_MENSUEL`, `STAGIAIRE`, `PERSONNEL_APPUI`), date de début, date de fin, fonction, mode de rémunération, montants de référence, statut. | P1 |
| RG-402 | **Titulaire / contractuel mensuel** : salaire de base mensuel fixe + primes paramétrables (responsabilité, transport, logement, ancienneté). La rémunération est due indépendamment du volume horaire, mais le **quota horaire dû** est suivi (ex. 18 h/semaine) et les écarts sont mesurés. | P1 |
| RG-403 | **Vacataire horaire** : rémunération = heures **effectivement dispensées et validées** × taux horaire. Le taux horaire peut varier par agent, par matière et par niveau (paramétrable). | P1 |
| RG-404 | **Heures supplémentaires** des titulaires : au-delà du quota contractuel, majoration paramétrable (ex. taux horaire × coefficient), soumise à validation du censeur puis du principal. | P2 |
| RG-405 | Aucun agent n'est supprimé. Statuts : `ACTIF`, `SUSPENDU`, `CONGE`, `PARTI`, avec dates et motifs. L'historique de paie est conservé indéfiniment. | P1 |
| RG-406 | **Documents du personnel** : contrat de travail, attestation de travail, certificat de travail, bulletin de paie, attestation de virement — édités depuis les données de l'agent avec des gabarits paramétrables. | P2 |

### 4.2.2 Quotas horaires, emploi du temps et émargement

| Réf | Règle | Prio |
|---|---|---|
| RG-410 | Une **affectation** lie un agent, une matière, une classe et une année, avec le volume horaire hebdomadaire prévu. La somme des affectations d'un agent constitue son **quota planifié**. | P1 |
| RG-411 | L'**emploi du temps** décline les affectations en créneaux (jour, heure de début, heure de fin, salle). Il est la référence des heures planifiées, du calcul de la charge et de la génération des feuilles d'émargement. **Livré en V1** : éditeur manuel (grille lundi à vendredi, placement par affectation, conflit enseignant, PDF, lecture parent). Le solveur automatique (IN-06) reste hors V1. | P1 |
| RG-412 | Une **séance** est une occurrence de créneau à une date donnée, avec un statut : `PREVUE`, `FAITE`, `NON_FAITE_ENSEIGNANT`, `NON_FAITE_ETABLISSEMENT` (jour férié, grève, événement), `REMPLACEE` (avec agent remplaçant). Seules les séances `FAITE` (et `REMPLACEE` pour le remplaçant) génèrent des heures payables. | P1 |
| RG-413 | L'**émargement** enregistre par séance : agent, date, heure de début et de fin réelles, classe, matière, **contenu/leçon dispensée** (cahier de textes), effectif présent, signature. Canaux : Mode A (feuille hebdomadaire scellée), Mode B (validation sur téléphone), Mode C (poste dédié), ou saisie par le surveillant général. | P1 |
| RG-414 | **Contrôle de cohérence des heures** : toute heure déclarée est confrontée aux heures planifiées. Les écarts (heure déclarée sans créneau, chevauchement de deux séances d'un même agent, durée anormale, déclaration a posteriori de plus de N jours) sont signalés et **doivent être arbitrés par le censeur** avant d'entrer en paie. | P1 |
| RG-415 | **Double validation des heures** : déclaration par l'enseignant → visa du **censeur** (réalité pédagogique) → intégration dans le cycle de paie par l'**économe**. Le volume d'heures entrant en paie est figé au visa du censeur. | P1 |
| RG-416 | **Taux de couverture du programme** : rapport heures faites / heures planifiées, par matière, classe et enseignant, avec alerte en dessous d'un seuil paramétrable (ex. 85 %). Indicateur clé de qualité pédagogique remonté au promoteur. | P2 |
| RG-417 | **Remplacements** : enregistrement d'un remplaçant sur une séance, avec report automatique de l'heure payable sur le remplaçant et non sur le titulaire absent. | P2 |
| RG-418 | Récapitulatif mensuel individuel d'heures, imprimable et **signé par l'agent** avant paie : liste des séances retenues, séances écartées avec motif, total d'heures, montant correspondant. Supprime la quasi-totalité des litiges de paie (PB-04). | P1 |

### 4.2.3 Cycle de paie

| Réf | Règle | Prio |
|---|---|---|
| RG-420 | Un **cycle de paie** est mensuel, identifié par année-mois, avec statut : `OUVERT` → `CALCULE` → `VALIDE` → `PAYE` → `CLOTURE`. Un cycle clôturé est immuable. | P1 |
| RG-421 | Calcul du **brut** : (a) titulaires — salaire de base + primes + heures supplémentaires validées ; (b) vacataires — heures validées × taux horaire ; (c) éléments variables du mois — primes exceptionnelles, indemnités, rappels. | P1 |
| RG-422 | **Retenues** paramétrables, avec date d'effet, base de calcul, taux et plafond : cotisation sociale salariale (CNPS), impôt sur le revenu (IRPP) selon barème progressif, centimes additionnels communaux (CAC), contribution au Crédit Foncier (CFC), taxe de développement local (TDL), avances et prêts, retenues pour absence, autres retenues nommées. Valeurs par défaut et références : Annexe `docs/08` §3. | P1 |
| RG-423 | **Charges patronales** calculées et éditées séparément (elles ne réduisent pas le net de l'agent mais constituent le coût employeur) : part patronale de la cotisation sociale, prestations familiales, risques professionnels, contribution au Crédit Foncier employeur, contribution au Fonds National de l'Emploi. Le **coût total employeur** est affiché au promoteur. | P1 |
| RG-424 | **Aucun taux fiscal ou social n'est codé en dur.** Tous les paramètres sont des données versionnées avec date d'effet, modifiables par un habilité, journalisées, et **doivent être contresignés par le comptable avant la première paie en production** (PR-10). Une évolution réglementaire se traite par paramétrage, sans nouvelle version logicielle. | P1 |
| RG-425 | **Avances et prêts** : enregistrement d'une avance sur salaire ou d'un prêt avec échéancier de remboursement, retenue automatique sur les paies suivantes, suivi du capital restant dû, et plafond paramétrable (ex. l'avance ne peut excéder 40 % du net). | P2 |
| RG-426 | **Validation du cycle** : le calcul est effectué par l'économe, la validation est faite par le Promoteur ou le Principal (RG-SOD-02), y compris **à distance via la PWA** — c'est l'un des usages centraux du dashboard promoteur. Après validation, les montants sont figés. | P1 |
| RG-427 | **Paiement** : enregistrement du règlement par agent (espèces avec émargement, Mobile Money avec référence, virement avec bordereau), génération de l'état de paiement, et sortie de caisse correspondante dans le module 2 (les deux modules sont cohérents : une paie payée en espèces est une sortie de caisse). | P1 |
| RG-428 | Un cycle de paie validé **ne se modifie pas** : une erreur se corrige par un **rappel** ou une **retenue de régularisation** sur le cycle suivant, avec motif. Même philosophie d'immuabilité que la caisse. | P1 |
| RG-429 | **Fiche de paie** individuelle : identification de l'établissement et de l'agent (matricule, fonction, numéro CNPS, NIU), période, détail des éléments de brut (avec pour les vacataires le nombre d'heures et le taux), détail des retenues avec bases et taux, brut, total des retenues, **net à payer en chiffres et en lettres**, cumuls annuels, mode de paiement, zones de signature. | P1 |
| RG-430 | **Livre de paie** mensuel et annuel : un agent par ligne, toutes les rubriques en colonnes, totaux généraux ; export tableur pour le comptable et les déclarations sociales et fiscales. | P1 |
| RG-431 | États annexes : état des cotisations sociales par agent, état de l'impôt retenu à la source, état des heures payées par matière et par classe, évolution mensuelle de la masse salariale, ratio masse salariale / recettes encaissées. | P2 |
| RG-432 | **Confidentialité** : un agent n'accède qu'à ses propres bulletins et récapitulatifs d'heures. Les montants individuels sont invisibles des rôles non habilités, y compris du censeur. | P1 |

## 4.3 User Stories du Module 4

**US-401 — Payer l'heure réellement faite, sans contestation** (P1)
> En tant que **Économe**, je veux que la paie d'un vacataire découle mécaniquement des heures visées par le censeur, afin de mettre fin aux discussions de fin de mois.

- *Étant donné* un vacataire ayant déclaré 46 heures en mars, *quand* le censeur en vise 44 (2 séances non tenues), *alors* la paie retient exactement 44 heures et le récapitulatif signé par l'agent détaille les 2 séances écartées avec leur motif.
- *Quand* je calcule le cycle de mars, *alors* le brut de cet agent est 44 × taux horaire, les retenues sont appliquées selon les paramètres en vigueur en mars, et la fiche de paie affiche heures, taux et bases de retenue.
- *Étant donné* un agent déclarant deux séances qui se chevauchent le même jour à la même heure, *alors* l'anomalie est détectée et bloque l'entrée en paie de ces heures jusqu'à arbitrage du censeur.
- *Étant donné* une déclaration d'heure sans créneau correspondant à l'emploi du temps, *alors* l'heure est marquée « hors planning » et nécessite une justification du censeur pour être payée.

**US-402 — Valider la paie à distance** (P1)
> En tant que **Promoteur** en déplacement à Foumban, je veux valider la paie du mois depuis mon téléphone, en voyant le coût total avant de m'engager.

- *Étant donné* un cycle calculé, *quand* je l'ouvre dans ma PWA, *alors* je vois le nombre d'agents, le total brut, le total des retenues, le **total net à payer**, le total des charges patronales, le **coût total employeur**, et l'écart en pourcentage par rapport au mois précédent, avec explication des principaux écarts.
- *Quand* je descends dans le détail, *alors* je peux consulter chaque agent (heures, brut, net) et signaler une ligne contestée avec un commentaire, sans valider l'ensemble.
- *Quand* je valide avec mon code PIN, *alors* le cycle passe en `VALIDE`, les montants sont figés, l'économe est notifié, et l'information redescend au Nœud Maître à la synchronisation suivante.
- *Étant donné* que je n'ai pas de réseau, *alors* je vois le dernier état connu avec sa date de fraîcheur et je ne peux pas valider — la validation exige explicitement une connexion, et l'application le dit clairement.

**US-403 — Mesurer la couverture du programme** (P2)
> En tant que **Censeur**, je veux savoir quelles classes et quelles matières prennent du retard sur le programme, avant qu'il ne soit trop tard.

- *Étant donné* le récapitulatif de couverture, *alors* je vois par classe et par matière : heures planifiées, heures faites, taux de couverture, et un indicateur d'alerte sous le seuil paramétré.
- *Quand* je clique sur une cellule en alerte, *alors* j'obtiens la liste des séances non faites avec leur motif et l'enseignant concerné, ainsi qu'une proposition de séances de rattrapage sur les créneaux libres.

---

# Module 5 — Discipline et Assiduité

## 5.1 Objectifs du module

Enregistrer rapidement absences, retards et sanctions, informer la famille le jour même, et alimenter automatiquement le bulletin ainsi que la détection du décrochage.

## 5.2 Règles de gestion

### 5.2.1 Assiduité

| Réf | Règle | Prio |
|---|---|---|
| RG-500 | Deux granularités d'absence, combinables : **par demi-journée** (appel du surveillant général) et **par séance/heure de cours** (appel de l'enseignant). L'établissement choisit sa granularité par paramétrage ; les deux alimentent le même compteur d'heures. | P1 |
| RG-501 | Une absence porte : élève, date, période concernée (demi-journée ou séance), nombre d'heures, statut (`NON_JUSTIFIEE`, `JUSTIFIEE`, `EN_ATTENTE_JUSTIFICATIF`), motif, pièce justificative éventuelle, saisisseur, horodatage. | P1 |
| RG-502 | Un **retard** porte : élève, date, heure d'arrivée, minutes de retard, motif, traitement appliqué. Un cumul paramétrable de retards (ex. 3) peut **proposer** automatiquement une sanction — proposition, jamais application automatique. | P1 |
| RG-503 | **Justification** : un justificatif peut être enregistré a posteriori dans un délai paramétrable (ex. 72 h) ; au-delà, la justification exige la validation du surveillant général. Le changement de statut recalcule automatiquement les compteurs et le bilan du bulletin. | P1 |
| RG-504 | **Saisie rapide de l'appel** (`F6`) : sélection d'une classe, affichage de la liste avec photos, tous présents par défaut, clic pour marquer absent ou en retard, validation en une action. Cible : **une classe de 60 élèves pointée en moins de 60 secondes**. | P1 |
| RG-505 | **Notification du jour** : toute absence non justifiée déclenche une notification au tuteur, regroupée en un message unique par tuteur et par jour, expédiée à la fenêtre de synchronisation (EN-NOT-01/04). | P1 |
| RG-506 | Compteurs consolidés par élève : heures d'absence justifiées, non justifiées, nombre de retards, par séquence, trimestre et année. Ces compteurs sont la source du bilan porté sur le bulletin (RG-342). | P1 |
| RG-507 | **Assiduité du personnel** : absences et retards des agents enregistrés, avec impact sur les séances (RG-412) et donc sur la paie des vacataires. Suivi des congés et autorisations d'absence. | P2 |
| RG-508 | **Feuille de présence journalière** imprimable par classe (pour l'appel papier en cas d'indisponibilité du poste) avec réintégration ultérieure de la saisie. | P2 |

### 5.2.2 Discipline

| Réf | Règle | Prio |
|---|---|---|
| RG-510 | Un **incident disciplinaire** porte : élève(s), date, lieu, nature paramétrable (bavardage, insolence, violence, vol, tricherie, absence non justifiée répétée, tenue non conforme, dégradation, détention d'objet interdit…), gravité (1 à 5), description, témoins, agent déclarant. | P1 |
| RG-511 | Une **sanction** est liée à un incident (ou peut être autonome) : nature paramétrable (avertissement oral, avertissement écrit, travail supplémentaire, retenue/consigne, exclusion temporaire de cours, exclusion temporaire de l'établissement, conseil de discipline, exclusion définitive), durée, date d'effet, agent décideur, notification au tuteur, état d'exécution. | P1 |
| RG-512 | **Barème disciplinaire indicatif** : le système propose une sanction en fonction de la nature, de la gravité et des antécédents de l'élève. La décision reste humaine et peut s'écarter de la proposition avec motif (P4). | P2 |
| RG-513 | Les sanctions lourdes (exclusion temporaire ≥ 3 jours, exclusion définitive) exigent la validation du Principal, une convocation du tuteur, un procès-verbal et la mention du droit de réponse de la famille. | P1 |
| RG-514 | **Note de conduite** (optionnelle, paramétrable) : note sur 20 par séquence, initialisée à une valeur de départ (ex. 20) et diminuée selon un barème de points de démérite par sanction ; elle peut compter ou non dans la moyenne générale selon le paramétrage. | P2 |
| RG-515 | **Dossier disciplinaire** de l'élève : vue chronologique de tous les incidents, sanctions, convocations et engagements sur toute la scolarité, imprimable pour un conseil de discipline. | P1 |
| RG-516 | **Bilan disciplinaire sur le bulletin** : heures d'absence justifiées et non justifiées, nombre de retards, sanctions de la période, note de conduite si activée, et appréciation de conduite. Ce bilan est produit **automatiquement**, sans ressaisie (exigence explicite du besoin). | P1 |
| RG-517 | **Encouragements positifs** : enregistrement de faits positifs (service rendu, progrès, exemplarité) pour équilibrer le dossier et alimenter le tableau d'honneur et les appréciations. | P3 |
| RG-518 | **Statistiques de vie scolaire** : taux d'absentéisme par classe, par jour de la semaine et par mois ; classes et créneaux les plus touchés ; palmarès d'assiduité ; typologie des incidents. Outil de pilotage du surveillant général et du promoteur. | P2 |

## 5.3 User Stories du Module 5

**US-501 — Pointer une classe en une minute** (P1)
> En tant que **Surveillant général**, je veux faire l'appel de toutes les classes le matin en moins de 15 minutes au total.

- *Étant donné* l'écran de saisie rapide (`F6`), *quand* je choisis la 6ᵉ B, *alors* la liste s'affiche avec photos, tous les élèves présumés présents.
- *Quand* je clique sur 4 élèves pour les marquer absents et 2 pour les marquer en retard, puis valide, *alors* 6 enregistrements sont créés avec la date, la période, mon identité et l'horodatage, et 6 notifications sont mises en file (regroupées par tuteur).
- *Étant donné* un élève muté la veille dans une autre classe, *alors* il n'apparaît plus dans la liste de son ancienne classe.
- *Étant donné* le retour du tuteur avec un certificat médical le lendemain, *quand* je passe l'absence en `JUSTIFIEE` avec le motif « maladie » et le justificatif, *alors* les compteurs de l'élève et le bilan de son bulletin sont recalculés automatiquement.

**US-502 — Informer la famille le jour même** (P1)
> En tant que **Parent**, je veux être averti le jour même si mon enfant n'est pas en classe, pour réagir immédiatement.

- *Étant donné* une absence non justifiée enregistrée à 8 h, *quand* la synchronisation a lieu à 14 h, *alors* je reçois un SMS ou un message WhatsApp : « CPB NSANDAMOUN : votre enfant KAMGA Jean (5ᵉ A) est absent le 14/09/2026 (matinée). Merci de justifier. »
- *Étant donné* que mes deux enfants sont absents le même jour, *alors* je reçois **un seul** message mentionnant les deux.
- *Étant donné* qu'aucune connexion n'est disponible de la journée, *alors* le message est envoyé dès la prochaine fenêtre et jamais perdu ; la notification indique la date de l'absence, pas la date d'envoi.

**US-503 — Instruire un dossier disciplinaire** (P1)
> En tant que **Surveillant général**, je veux présenter au conseil de discipline l'historique complet d'un élève, pour une décision fondée.

- *Étant donné* un élève avec 7 incidents sur l'année, *quand j*'ouvre son dossier disciplinaire, *alors* je vois la chronologie complète (incidents, gravités, sanctions, exécutions, convocations, engagements) et je l'imprime en un document daté et signé.
- *Quand* j'enregistre une exclusion temporaire de 3 jours, *alors* la validation du Principal est requise, une convocation du tuteur est éditée, une notification est mise en file, et la sanction apparaît sur le bulletin de la séquence en cours.

---

# 6. Fonctions transversales

| Réf | Règle | Prio |
|---|---|---|
| RG-600 | **Recherche universelle** (`Ctrl+K`) sur élèves, tuteurs, agents, reçus, classes et actions applicatives, tolérante aux fautes et phonétique, avec résultats en moins de 300 ms. | P1 |
| RG-601 | **Piste d'audit universelle** : toute création, modification, validation, impression, export, connexion et échec de connexion est journalisé (qui, quoi, quand, depuis quel canal, ancienne et nouvelle valeur). Journal inaltérable et chaîné (voir `docs/06` §4). | P1 |
| RG-602 | **Centre d'impression** : file des documents à imprimer, réimpression, état des imprimantes, historique des éditions avec leur empreinte. | P1 |
| RG-603 | **Exports** : tout tableau de l'application est exportable en XLSX, CSV et PDF, avec en-tête officiel, date d'extraction, périmètre du filtre appliqué et identité de l'extracteur. Tout export est journalisé (donnée sensible sortant du système). | P1 |
| RG-604 | **Corbeille et réversibilité** : les entités non financières et non pédagogiques verrouillées peuvent être désactivées puis réactivées ; rien n'est détruit physiquement. | P2 |
| RG-605 | **Aide contextuelle** (`F1`) : fiche d'une page par écran, rédigée en français métier, avec captures et procédure pas à pas ; consultable hors ligne et imprimable comme mode opératoire pour le personnel. | P1 |
| RG-606 | **Mode formation** : base de démonstration isolée, alimentée de données fictives, avec bandeau rouge permanent « MODE FORMATION — AUCUNE DONNÉE RÉELLE », pour entraîner le personnel sans risque. | P2 |
| RG-607 | **Tableau de bord d'accueil** adapté au rôle : l'économe voit sa caisse du jour et ses impayés ; le censeur la complétude de saisie et les séquences ; le surveillant général les absences du jour ; le principal une synthèse ; le promoteur les KPI financiers. | P1 |
| RG-608 | **Calendrier et communiqués** : calendrier scolaire (séquences, compositions, congés, événements), communiqués de la direction diffusés vers la PWA Parents et par notification. | P2 |

---

**Suite** → [Chapitre 4 : Modules et fonctionnalités innovantes](04-innovations.md)
