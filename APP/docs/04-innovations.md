# Chapitre 4 — Modules et fonctionnalités innovantes (propositions à valeur ajoutée)

## 4.0 Méthode de sélection et avertissement d'architecte

Les propositions ci-dessous ne sont pas un catalogue décoratif. Chacune est justifiée par un problème constaté au chapitre 1 (`PB-xx`) ou par une contrainte du contexte, et évaluée sur quatre axes :

- **Valeur** : impact opérationnel ou financier attendu.
- **Effort** : charge de développement estimée en jours-homme (j·h).
- **Risque** : probabilité que la fonction déçoive ou se révèle contre-productive.
- **Priorité** : **P1** (dans la V1), **P2** (première année d'exploitation), **P3** (V2/V3).

> **Avertissement d'architecte, à lire par le promoteur.** La tentation naturelle face à une liste de 18 innovations est de tout demander. Ce serait une erreur de conduite de projet. Un progiciel de gestion échoue rarement par manque de fonctions ; il échoue par surcharge, par données de mauvaise qualité et par abandon des utilisateurs. La recommandation est donc de **livrer d'abord les 5 propositions P1 qui exploitent des données déjà saisies par le processus métier** (donc à coût marginal quasi nul et à fiabilité immédiate), puis d'ajouter les autres au vu de l'usage réel. Toute fonction « intelligente » alimentée par des données incomplètes produit des conclusions fausses, et une seule conclusion fausse détruit la confiance dans l'ensemble du système.

### Tableau de synthèse

| Réf | Proposition | Problème adressé | Valeur | Effort | Risque | Prio |
|---|---|---|---|---|---|---|
| IN-01 | Score de risque d'impayé et relances prédictives | PB-02 | Très élevée | 8 j·h | Faible | **P1** |
| IN-02 | Projection de trésorerie et simulateur budgétaire | PB-02/PB-06 | Élevée | 10 j·h | Faible | **P1** |
| IN-03 | Détection automatique des anomalies de notes | PB-03 | Très élevée | 6 j·h | Très faible | **P1** |
| IN-04 | Alerte précoce de décrochage scolaire | PB-05 | Très élevée | 7 j·h | Moyen | **P1** |
| IN-05 | Contrôleur d'intégrité et « boîte noire » | Confiance | Critique | 8 j·h | Très faible | **P1** |
| IN-06 | Générateur d'emploi du temps sous contraintes | Charge censeur | Élevée | 25 j·h | Élevé | P2 |
| IN-07 | Assistant de conseil de classe et appréciations | PB-03 | Élevée | 9 j·h | Moyen | P2 |
| IN-08 | Badge élève et enseignant à QR Code | Fiabilité pointage | Moyenne | 10 j·h | Faible | P2 |
| IN-09 | Numérisation assistée des fiches de notes (OCR) | Mode A | Moyenne | 30 j·h | Très élevé | P3 |
| IN-10 | Réplique chaude et poste de secours | Continuité | Élevée | 12 j·h | Faible | **P1** |
| IN-11 | Centre de synchronisation et transport par clé USB | C-02 | Élevée | 10 j·h | Faible | P2 |
| IN-12 | Assistant de rentrée et de clôture d'année | Charge direction | Élevée | 12 j·h | Faible | P2 |
| IN-13 | Générateur d'états statistiques MINESEC | PB-07 | Élevée | 8 j·h | Faible | P2 |
| IN-14 | Encaissement Mobile Money avec rapprochement | Sécurité du numéraire | Élevée | 18 j·h | Élevé | P3 |
| IN-15 | Console vocale et messages audio en langue locale | Alphabétisation | Moyenne | 14 j·h | Élevé | P3 |
| IN-16 | Gestion des manuels, du matériel et des immobilisations | Perte de biens | Moyenne | 12 j·h | Faible | P3 |
| IN-17 | Préparation et suivi des examens officiels (BEPC) | Charge secrétariat | Élevée | 10 j·h | Faible | P2 |
| IN-18 | Tableau d'affichage numérique et bornes | Communication | Faible | 6 j·h | Faible | P3 |

---

## 4.1 IN-01 — Score de risque d'impayé et relances prédictives (P1)

### Problème

Aujourd'hui, l'établissement découvre un impayé **après** l'échéance, quand la trésorerie est déjà tendue. Toutes les familles sont relancées de la même manière, ce qui coûte en SMS et fatigue les bons payeurs.

### Fonctionnement proposé

Un score de 0 à 100 est calculé chaque nuit par élève, à partir de variables **déjà présentes** dans le système :

| Variable | Poids indicatif | Justification |
|---|---|---|
| Retard moyen de paiement l'année précédente (jours) | 25 | Meilleur prédicteur : le comportement passé |
| Taux de règlement à date par rapport à l'échéancier | 25 | Situation actuelle |
| Nombre de relances nécessaires par tranche l'an passé | 15 | Sensibilité à la relance |
| Fractionnement des versements (nombre de petits versements) | 10 | Signal de fragilité de trésorerie familiale |
| Régime tarifaire (cas social, boursier) | 10 | Contexte socio-économique connu |
| Nombre d'enfants de la fratrie dans l'établissement | 5 | Charge familiale cumulée |
| Absentéisme de l'élève (corrélé aux difficultés de paiement) | 10 | Signal indirect fréquemment observé |

Le score classe les familles en quatre segments avec une stratégie différenciée :

| Segment | Score | Stratégie de recouvrement |
|---|---|---|
| **Sûr** | 0–24 | Aucune relance avant échéance ; un seul rappel courtois à J-3 |
| **À surveiller** | 25–49 | Rappel à J-7 et J-2 ; suivi hebdomadaire |
| **À risque** | 50–74 | Contact téléphonique proactif **avant** l'échéance, proposition d'échéancier négocié (RG-205) |
| **Critique** | 75–100 | Convocation du tuteur en début de trimestre, engagement de paiement écrit, suivi nominatif par le principal |

### Points d'attention méthodologiques

- **Modèle transparent, pas de boîte noire.** Régression logistique ou score additif pondéré, dont chaque contribution est **affichée** (« score 68 : +25 retard historique, +20 taux de règlement, +15 relances, +8 fractionnement »). La direction doit pouvoir expliquer le score à un parent. Un réseau de neurones serait inexplicable, donc inutilisable dans un contexte de relation humaine.
- **Pondérations paramétrables** et recalibrables annuellement sur les données réelles de l'établissement.
- La première année, le modèle fonctionne en mode dégradé (pas d'historique) : seules les variables de l'année courante sont utilisées, et le score est présenté comme indicatif.
- **Aucune conséquence automatique sur l'élève.** Le score pilote la relance commerciale, jamais l'accès aux cours ni la remise du bulletin (principe P4).
- Mesure de la performance : courbe de calibration en fin d'année (parmi les élèves scorés « critique », quelle proportion a effectivement fini l'année en impayé ?). Si la précision est inférieure à 60 %, le modèle est recalibré ou retiré.

### Valeur attendue

Concentration de l'effort de recouvrement sur 15 à 20 % des familles, réduction du volume de SMS de 40 à 50 %, et anticipation permettant la négociation avant que la dette ne soit installée. Contribue directement à OS-02.

---

## 4.2 IN-02 — Projection de trésorerie et simulateur budgétaire (P1)

### Problème

Le promoteur décide (recrutement d'un vacataire, achat de matériel, avance de salaire) sans visibilité sur la trésorerie à 30, 60 et 90 jours.

### Fonctionnement proposé

- **Projection d'encaissements** : à partir des échéanciers restants, pondérés par le score de risque IN-01 et par le profil de recouvrement historique (« en novembre, l'établissement encaisse en moyenne 62 % du dû »). Trois scénarios : pessimiste, réaliste, optimiste.
- **Projection de décaissements** : masse salariale prévisionnelle issue des contrats et de l'emploi du temps (donc connue à l'avance pour les vacataires), charges récurrentes paramétrées, échéances d'engagements.
- **Courbe de solde projeté** avec identification des **semaines de tension** et alerte quand le solde projeté descend sous un seuil de sécurité paramétré.
- **Simulateur « et si ? »** : « et si je recrute un vacataire à 1 200 FCFA/h pour 8 h/semaine ? », « et si je décale la tranche 2 de 15 jours ? », « et si j'accorde 20 remises de cas social ? ». Chaque simulation est comparée au scénario de référence, sauvegardable et partageable en PDF, **sans jamais écrire dans les données réelles**.
- **Ratios de gestion** : masse salariale / recettes encaissées (indicateur de soutenabilité), coût de revient par élève, recette moyenne par élève, taux de remise, coût des campagnes promotionnelles (dont la dotation d'uniformes, RG-138).

### Valeur attendue

Transformation d'une gestion de trésorerie subie en gestion anticipée. C'est la fonction qui « parle » le plus directement au promoteur et qui justifie à elle seule sa PWA.

---

## 4.3 IN-03 — Détection automatique des anomalies de notes (P1)

### Problème

Une note saisie à 51 au lieu de 5,1 ; une colonne recopiée d'une classe à l'autre ; une matière où toute la classe a 12/20 ; un enseignant qui note tout le monde à l'identique. Ces erreurs, invisibles à l'œil nu sur 2 000 notes, détruisent la crédibilité d'un bulletin.

### Fonctionnement proposé

Un **contrôleur qualité** s'exécute automatiquement à la soumission d'une fiche, à l'import Mode A et avant tout verrouillage de séquence. Il produit un rapport de contrôle que le censeur doit viser avant verrouillage.

| Détecteur | Règle de détection | Sévérité |
|---|---|---|
| Hors bornes | note < 0 ou > barème | **Bloquant** (rejeté à la saisie) |
| Décalage de virgule probable | note comprise entre 0 et 2 alors que la moyenne de l'élève dans les autres matières est > 10, ou note ≥ 20 en valeur exacte répétée | Avertissement fort |
| Colonne constante | écart-type de la fiche = 0, ou > 40 % de notes strictement identiques | Avertissement fort |
| Fiche dupliquée | corrélation > 0,97 entre deux fiches de classes différentes (copier-coller entre classes) | Avertissement fort |
| Moyenne de classe aberrante | moyenne de fiche < 4 ou > 18 | Avertissement |
| Distribution suspecte | absence de toute note < 10 sur une classe de plus de 30 élèves, ou absence de toute note ≥ 10 | Avertissement |
| Élève atypique | note s'écartant de plus de 3 écarts-types de la moyenne de l'élève dans les autres matières (`z-score`) | Information (à vérifier) |
| Rupture de progression | chute ou hausse de plus de 8 points par rapport à la même matière à la séquence précédente | Information |
| Complétude | taux de saisie inférieur à 100 % avec date limite dépassée | Avertissement |
| Incohérence assiduité | élève noté alors qu'il est enregistré absent sur toute la séquence, ou inversement `ABS` alors qu'aucune absence n'est enregistrée | Information |

### Points d'attention

- **Aucun détecteur ne modifie ni ne rejette une note** (hors bornes exclu) : ils signalent. C'est l'enseignant ou le censeur qui tranche. Une note atypique est parfois simplement… un élève atypique.
- Chaque signalement peut être marqué « vérifié et confirmé », avec commentaire, et n'est plus rappelé.
- Le rapport de contrôle est **archivé** : il constitue la preuve que la direction a exercé son contrôle pédagogique avant publication.

### Valeur attendue

Coût de développement très faible (statistiques élémentaires sur des données déjà en base) pour un gain de crédibilité majeur. C'est le meilleur rapport valeur/effort de tout le chapitre.

---

## 4.4 IN-04 — Alerte précoce de décrochage scolaire (P1)

### Problème

Le décrochage est constaté quand l'élève ne revient plus. Or il est précédé de signaux faibles que personne ne consolide : absences croissantes, chute de moyenne, impayés, incidents disciplinaires.

### Fonctionnement proposé

Un **indice de vigilance** par élève, mis à jour à chaque séquence et à chaque saisie d'absence, combinant quatre dimensions déjà collectées :

| Dimension | Signal de vigilance |
|---|---|
| Assiduité | plus de 10 % d'heures d'absence non justifiées sur la séquence, ou 3 absences dans les 10 derniers jours ouvrés, ou tendance croissante sur 3 semaines |
| Résultats | moyenne générale < 8, ou baisse de plus de 3 points entre deux séquences, ou plus de 4 matières sous 8 |
| Situation financière | solde impayé de plus de 45 jours (facteur reconnu de retrait de l'élève par la famille) |
| Comportement | 2 sanctions ou plus sur la séquence, ou une sanction de gravité ≥ 4 |

Trois niveaux d'alerte, avec un **protocole d'action obligatoire** attaché — c'est le protocole, et non le calcul, qui produit la valeur :

| Niveau | Déclenchement | Action attendue | Responsable |
|---|---|---|---|
| **Vigilance** | 1 dimension en signal | Observation du professeur titulaire, entretien informel avec l'élève | Prof. titulaire |
| **Alerte** | 2 dimensions | Convocation du tuteur, fiche de suivi ouverte avec objectifs et échéance | Surveillant général |
| **Alerte grave** | 3 dimensions ou plus | Entretien direction + famille, plan d'accompagnement écrit, suivi hebdomadaire | Principal |

Chaque alerte ouvre une **fiche de suivi** avec les actions menées, leurs dates et leur résultat. Un **tableau de suivi de cohorte** mesure en fin d'année l'efficacité du dispositif : parmi les élèves passés en alerte, combien ont terminé l'année ?

### Points d'attention

- Risque de **stigmatisation** : l'indice est visible des seuls rôles Principal, Censeur, Surveillant général et professeur titulaire. Il **n'apparaît jamais** sur le bulletin, ni dans la PWA Parents, ni dans les exports remis à des tiers.
- Risque de **fatigue d'alerte** : les seuils sont paramétrables et doivent être calibrés pour produire au maximum 10 à 15 % d'élèves en alerte. Une alerte sur 60 % des élèves n'est plus une alerte.
- Aucune conséquence automatique : l'indice déclenche une **attention humaine**, rien d'autre.

### Valeur attendue

Impact social et pédagogique le plus fort du projet, et impact financier direct : un élève retenu est une année de pension préservée. Contribue à OS-05.

---

## 4.5 IN-05 — Contrôleur d'intégrité permanent et « boîte noire » (P1)

### Problème

Dans un système où la caisse et les bulletins font foi, la question n'est pas « les données sont-elles justes ? » mais « **puis-je prouver qu'elles n'ont pas été altérées ?** ». Sans cette preuve, une contestation de parent ou un soupçon interne est indéfendable.

### Fonctionnement proposé

- **Chaînage cryptographique** des écritures financières (RG-216) et du journal d'audit : chaque enregistrement contient l'empreinte du précédent, formant une chaîne dont toute rupture est détectable.
- **Contrôle automatique** au démarrage, à chaque arrêté de caisse et chaque nuit : vérification de la chaîne, continuité des numéros de reçus, équilibre des imputations, cohérence échéanciers/encaissements, cohérence notes/moyennes/rangs publiés, intégrité physique de la base SQLite.
- **Sceau quotidien** : à chaque arrêté, production d'un « sceau du jour » = empreinte de l'état global (nombre d'écritures, totaux, dernière empreinte de chaîne), imprimé sur l'arrêté et transmis au Cloud. Un sceau publié ne peut plus être contesté : il rend toute réécriture du passé détectable même par un administrateur.
- **Boîte noire** : journal technique et métier inaltérable, en ajout seul, conservant 24 mois d'événements, exportable pour un audit externe.
- **Rapport de santé** hebdomadaire automatique au promoteur : intégrité OK/KO, sauvegardes réussies, dernière synchronisation, espace disque, anomalies détectées, actions correctives recommandées.

### Valeur attendue

C'est la fonction qui rend le système **opposable**. Elle ne s'aperçoit jamais quand tout va bien et sauve l'établissement le jour d'un litige. Classée P1 sans discussion.

---

## 4.6 IN-06 — Générateur d'emploi du temps sous contraintes (P2)

### Problème

La construction de l'emploi du temps mobilise le censeur pendant une à deux semaines en début d'année, et chaque ajustement (départ d'un vacataire, ouverture d'une classe) provoque une reprise manuelle complète.

### Fonctionnement proposé

Résolution par **programmation par contraintes** (solveur de type CP-SAT, exécuté localement, sans réseau), avec deux catégories de contraintes.

**Contraintes dures** (une solution qui les viole est rejetée) :
- Un enseignant ne peut pas être dans deux classes simultanément.
- Une classe ne peut pas avoir deux cours simultanés.
- Une salle ne peut pas accueillir deux cours simultanés (salle d'informatique notamment).
- Le volume horaire hebdomadaire de chaque matière par classe doit être exactement atteint.
- Les indisponibilités déclarées des enseignants (notamment les vacataires qui enseignent dans un autre établissement) doivent être respectées.
- Aucun cours en dehors des plages d'ouverture de l'établissement.

**Contraintes souples** (pondérées, à optimiser) :
- Matières exigeantes (Mathématiques, Physique-Chimie) placées le matin.
- Éviter plus de 2 heures consécutives d'une même matière.
- Minimiser les heures de permanence pour les élèves (trous dans la journée).
- Regrouper les heures d'un vacataire sur le minimum de journées (réduction de ses frais de déplacement — enjeu réel en zone rurale).
- Équilibrer la charge journalière des classes.
- Placer l'EPS en début ou fin de demi-journée.

Le générateur propose 3 solutions classées par score de qualité ; le censeur choisit, puis **ajuste manuellement par glisser-déposer** avec détection en temps réel des conflits. Détection automatique de conflit à chaque modification ultérieure d'affectation.

### Points d'attention

- **Risque élevé assumé** : c'est la fonction la plus coûteuse du chapitre et celle dont l'adoption est la plus incertaine, car un censeur a des contraintes tacites qu'il n'exprimera jamais complètement dans un formulaire.
- Mitigation : livrer d'abord l'**éditeur manuel avec détection de conflits** (5 j·h, valeur immédiate et certaine), et n'ajouter le solveur automatique qu'en V2, après une année d'observation des contraintes réelles.
- L'emploi du temps est de toute façon nécessaire au Module 4 (heures planifiées, séances, émargement) : la partie « éditeur et modèle de données » est donc en réalité **P1**, seule l'optimisation automatique est P2.

---

## 4.7 IN-07 — Assistant de conseil de classe et d'appréciations (P2)

### Problème

Rédiger 400 appréciations individuelles à la main, trois fois par an, est une charge écrasante qui aboutit à des « Bon travail » recopiés, sans valeur pour la famille.

### Fonctionnement proposé

- **Dossier de conseil** pré-généré par classe : liste ordonnée par rang, moyennes par matière et par domaine, progression par rapport à la séquence précédente (flèches), assiduité, discipline, situation de dossier, distinctions proposées selon les seuils (RG-331), et signalement des cas nécessitant une discussion (élèves en alerte IN-04, élèves aux résultats en rupture).
- **Générateur d'appréciations** : à partir d'une bibliothèque de formulations paramétrable, composition d'un texte cohérent combinant niveau de résultat, progression, assiduité et comportement. Exemple : « Résultats satisfaisants (12,45) en progression de 1,8 point. Assiduité irréprochable. Doit consolider les Mathématiques (8,50). Encouragements du conseil. »
- Le texte est **toujours modifiable** et n'est jamais imprimé sans validation explicite du professeur titulaire, qui reste l'auteur de l'appréciation.
- **Bibliothèque bilingue**, alimentée par les formulations effectivement retenues par les enseignants au fil du temps.
- **Mode conseil en direct** : écran projetable élève par élève pendant la séance du conseil, saisie des décisions en temps réel, puis édition immédiate du procès-verbal signé à la fin de la séance — le conseil ne génère plus de travail administratif différé.

### Points d'attention

- Ne pas franchir la ligne : le système **assemble des formulations validées par l'établissement**, il ne « rédige » pas. Aucune dépendance à un service d'intelligence artificielle en ligne (incompatible avec le contexte hors ligne, et inacceptable pour des données d'élèves mineurs).
- Risque d'uniformisation des appréciations : mitigé par une bibliothèque riche, une variation aléatoire des formulations et un indicateur signalant au titulaire les appréciations non personnalisées.

---

## 4.8 IN-08 — Badge élève et enseignant à QR Code (P2)

### Fonctionnement proposé

- Impression de la **carte scolaire** avec photo et QR Code contenant le matricule signé, et d'un **badge enseignant** équivalent.
- **Pointage par scan** : une webcam ou un lecteur de codes-barres (15 000 à 25 000 FCFA) branché sur le poste dédié permet le pointage d'entrée des enseignants et la validation d'émargement par présentation du badge — supprimant la déclaration purement verbale.
- **Identification au guichet de caisse** : le parent présente la carte de son enfant, l'élève est identifié en une seconde, sans erreur d'homonymie.
- **Contrôle des sorties** et vérification d'identité lors des compositions.

### Points d'attention

Le coût des consommables (cartes PVC ou papier plastifié) et le taux de perte des cartes par des collégiens doivent être anticipés : prévoir un duplicata payant (poste de frais dédié, RG-207) et un mode de repli par saisie manuelle du matricule.

---

## 4.9 IN-09 — Numérisation assistée des fiches de notes manuscrites (P3, à instruire avec prudence)

### Fonctionnement proposé

Photographier avec un téléphone la fiche de notes manuscrite remplie par l'enseignant, puis reconnaître les chiffres écrits à la main en s'appuyant sur des repères imprimés (marques d'alignement et cases pré-tracées sur la fiche générée par le système), avec **validation humaine obligatoire case par case** des valeurs à faible confiance.

### Avis d'architecte : à ne pas développer en V1

La reconnaissance de chiffres manuscrits dans des cases n'est techniquement pas hors de portée, mais dans ce contexte : fiches froissées, photos mal éclairées, chiffres barrés et corrigés, virgules ambiguës (`8,5` vs `85`). Une erreur de lecture sur une note est **plus grave** qu'une saisie manuelle, car elle est invisible. Le temps de vérification annulerait le gain.

**Recommandation** : rester en Mode A/B/C pour la V1. Réévaluer en V3 uniquement si le volume de fiches papier reste significatif après deux années d'exploitation, et alors avec une fiche à cases pré-imprimées et un seuil de confiance très élevé.

---

## 4.10 IN-10 — Réplique chaude et poste de secours (P1)

### Problème

Toute l'architecture repose sur un PC unique. Un vol, une panne de disque ou une surtension immobiliserait la scolarité entière : plus de reçus, plus de bulletins, plus de paie.

### Fonctionnement proposé

- Un **second poste** (même un ordinateur portable modeste) tient une **réplique en lecture seule**, synchronisée depuis le Nœud Maître par le réseau du hotspot local à chaque session, ou par clé USB chiffrée selon une procédure hebdomadaire.
- En cas de sinistre, ce poste est **promu Nœud Maître** par une procédure documentée et testée (checklist imprimée, conservée hors de l'application), avec attribution d'un nouveau `code_site` pour les séries de numérotation afin de garantir l'absence de collision de numéros de reçus.
- La réplique sert en fonctionnement normal de **poste de consultation** (le principal consulte sans perturber la caisse) et de **poste dédié Mode C**.
- **Exercice de reprise semestriel obligatoire**, avec procès-verbal : une sauvegarde qui n'a jamais été restaurée n'est pas une sauvegarde.

### Valeur attendue

Le coût est faible (un poste souvent déjà présent) ; le risque évité est existentiel. Classée P1 pour cette seule raison.

---

## 4.11 IN-11 — Centre de synchronisation et transport par clé USB (P2)

### Fonctionnement proposé

- **Fenêtres de synchronisation programmées** : l'application demande au référent de brancher la clé 4G à des créneaux définis (ex. mardi et vendredi à 16 h), avec rappel visuel et sonore, afin d'installer une routine plutôt que de dépendre du hasard.
- **Synchronisation par sneakernet** : lorsque le site n'a réellement aucune connectivité, export d'un paquet chiffré d'événements sur clé USB ; le paquet est porté dans une localité connectée (Magba, Foumban) et téléversé depuis n'importe quel navigateur via une page dédiée. Le paquet de retour (validations, messages parents) suit le chemin inverse. Le volume d'une semaine d'activité tient dans quelques centaines de kilooctets.
- **Tableau de bord de connectivité** : historique des fenêtres, volume échangé, coût estimé des données, latence moyenne de diffusion vers les parents. Permet de mesurer objectivement si l'investissement dans une connexion permanente se justifie.
- **Compression agressive et différentiel** : seuls les champs modifiés sont transmis ; les PDF ne partent que sur connexion déclarée non limitée.

---

## 4.12 IN-12 — Assistant de rentrée et de clôture d'année (P2)

### Fonctionnement proposé

Deux **procédures guidées pas à pas**, avec case à cocher, contrôle de complétude et rapport final imprimable.

**Assistant de rentrée** (7 étapes, RG-009) : dupliquer le paramétrage → ajuster la grille des frais → créer les classes → affecter les enseignants et construire l'emploi du temps → réinscrire les passants en masse → générer les échéanciers → ouvrir la séquence 1. À chaque étape, contrôle de cohérence (« 3 classes sans professeur titulaire », « la matière Informatique n'a pas de coefficient en 4ᵉ »).

**Assistant de clôture** : vérifier que les 6 séquences sont publiées → arrêter la caisse → statuer les décisions de fin d'année → éditer les bulletins annuels, palmarès et statistiques → produire les états comptables et le livre de paie annuel → générer le **paquet d'archive scellé** → basculer l'année en lecture seule.

### Valeur attendue

Ces deux moments concentrent l'essentiel du risque d'erreur et du stress de la direction. Un assistant réduit une semaine de tâtonnement à une demi-journée et garantit qu'aucune étape n'est oubliée. Il sert aussi de **support de formation implicite** en cas de rotation du personnel.

---

## 4.13 IN-13 — Générateur d'états statistiques et rapports de tutelle (P2)

### Fonctionnement proposé

Production en un clic des états attendus par la tutelle et par la direction :

- Effectifs par niveau, classe, sexe, section linguistique, statut (nouveau/redoublant), âge.
- Rapport de rentrée et fiche de carte scolaire.
- Résultats par séquence, trimestre et année : taux de réussite par classe et par matière, moyennes, distributions.
- Statistiques du personnel : effectif par statut, qualification, volume horaire, ratio élèves/enseignant.
- Taux d'absentéisme des élèves et des enseignants.
- Évolution pluriannuelle des effectifs et des résultats (dès la deuxième année).
- États financiers de synthèse pour le cabinet comptable.

Chaque état est paramétré par gabarit (titre, colonnes, filtres, périmètre), exportable en PDF/XLSX, avec en-tête officiel et date d'extraction. Les gabarits sont modifiables par l'établissement : si la tutelle change son formulaire, l'établissement adapte l'état sans intervention du prestataire.

---

## 4.14 IN-14 — Encaissement Mobile Money avec rapprochement automatique (P3)

### Fonctionnement proposé

Le parent paie par MTN MoMo ou Orange Money sur un compte marchand de l'établissement, en indiquant le matricule en référence. Le système rapproche automatiquement les transactions du relevé marchand avec les élèves, génère les écritures et les reçus, et notifie le parent.

### Points d'attention

- **Bénéfice majeur** : réduction drastique du numéraire en caisse (risque de vol et d'erreur), possibilité de payer sans se déplacer depuis les villages environnants, encaissement possible hors des heures d'ouverture.
- **Conditions préalables** : contrat marchand avec l'opérateur, frais de transaction à arbitrer (qui les supporte : l'établissement ou la famille ?), et surtout **connectivité pour la réconciliation** — ce qui explique le classement en P3.
- **Prérequis fonctionnel** : prévoir dès la V1 le mode de règlement `MOBILE_MONEY_*` avec champ de référence externe et un **écran de rapprochement manuel par import de relevé CSV**. Cette version manuelle apporte déjà 80 % de la valeur pour 15 % du coût, et prépare l'automatisation.

---

## 4.15 IN-15 — Console vocale et messages audio en langue locale (P3)

### Fonctionnement proposé

Certains tuteurs lisent difficilement le français écrit. Proposition : messages vocaux pré-enregistrés (appel automatisé ou note vocale WhatsApp) pour les notifications les plus importantes — absence du jour, échéance de paiement, convocation — enregistrés en français simple et, idéalement, en langue locale par un membre du personnel.

### Points d'attention

Le message vocal ne peut pas être nominatif sans synthèse vocale : la solution réaliste est un **message générique + un SMS nominatif** en complément. Le coût par appel vocal est très supérieur à celui d'un SMS. À n'envisager que si l'expérience montre que les SMS restent non compris. Classée P3 avec un avis réservé.

---

## 4.16 IN-16 — Gestion des manuels, du matériel et des immobilisations (P3)

### Fonctionnement proposé

- **Manuels et ouvrages** : inventaire, prêt à un élève avec engagement de restitution, suivi des retours en fin d'année, facturation automatique en cas de perte ou de dégradation (via RG-207).
- **Matériel pédagogique** : parc informatique, matériel de laboratoire et de sport, avec affectation, état et historique d'entretien.
- **Immobilisations** : bâtiments, mobilier (tables-bancs), avec inventaire annuel, amortissement indicatif et suivi des besoins de renouvellement.
- **Dotation d'uniformes** : réutilise le module de stock déjà exigé par RG-135, dont ce module est l'extension naturelle.

---

## 4.17 IN-17 — Préparation et suivi des examens officiels (P2)

### Fonctionnement proposé

- **Constitution des dossiers de candidature** au BEPC (et GCE O/L si la section anglophone est ouverte) : liste des candidats de 3ᵉ, contrôle de complétude des pièces (acte de naissance, photos, frais d'examen réglés), édition des fiches d'inscription et du bordereau récapitulatif pour la délégation.
- **Examens blancs** : organisation, saisie des résultats, comparaison au niveau réel des élèves et identification des candidats à risque d'échec, pour cibler les séances de soutien.
- **Suivi des résultats officiels** : saisie des résultats, calcul du taux de réussite de l'établissement, comparaison pluriannuelle, et **exploitation dans la communication institutionnelle** (le taux de réussite au BEPC est le premier argument de recrutement d'un collège privé — c'est donc un module à valeur commerciale directe).
- **Répartition en salles et listes d'émargement** pour les compositions internes et les examens blancs.

---

## 4.18 IN-18 — Tableau d'affichage numérique (P3)

Affichage sur un écran ou un téléviseur du hall : palmarès et tableau d'honneur de la séquence, communiqués, calendrier des compositions, taux de recouvrement par classe (émulation saine entre classes), photos des événements. Alimenté automatiquement par le Nœud Maître, sans intervention quotidienne.

---

## 4.19 Recommandations techniques complémentaires

Ces recommandations ne sont pas des fonctionnalités mais des choix de conception qui conditionnent la fiabilité de l'ensemble. Elles sont détaillées au chapitre 6 et rappelées ici pour être explicitement arbitrées.

| Réf | Recommandation | Justification |
|---|---|---|
| RT-01 | **Identifiants distribués monotones** (UUIDv7 ou ULID) pour toutes les clés primaires, en plus d'un numéro métier lisible | Permet la création d'enregistrements sur plusieurs nœuds sans collision et sans négociation réseau, tout en conservant un tri chronologique naturel favorable aux index |
| RT-02 | **Séries de numérotation préfixées par site** (`26-A-000412`) | Un second poste ou un second établissement n'introduit aucune collision et la continuité reste vérifiable par série |
| RT-03 | **Journal d'événements (outbox) dans la transaction métier** | Élimine la classe de bugs « donnée enregistrée mais jamais synchronisée » : soit les deux existent, soit aucun |
| RT-04 | **Journal financier en ajout seul, protégé par trigger de base** | Interdit l'altération même par accès direct au fichier via un outil SQL tiers |
| RT-05 | **Montants en entiers de FCFA**, jamais en nombre à virgule flottante | Le franc CFA n'a pas de subdivision utilisée ; les flottants produisent des écarts de centimes inexplicables et des totaux qui ne bouclent pas |
| RT-06 | **Notes stockées en entiers de centièmes** (1425 pour 14,25) | Même raison : comparaisons de rangs et sommes de points exactes, aucun arrondi parasite |
| RT-07 | **Toute donnée calculée (moyenne, rang, solde) est recalculable à tout moment depuis les données sources** | Un cache corrompu se reconstruit ; une donnée dérivée non reconstructible est une bombe à retardement |
| RT-08 | **Horodatage double** : heure UTC pour l'ordonnancement technique, heure locale `Africa/Douala` pour l'affichage et les documents | Évite les incohérences d'ordre entre événements et les erreurs de date sur les reçus de fin de journée |
| RT-09 | **Paramétrage versionné avec date d'effet** pour tout paramètre à effet métier | Garantit la reproductibilité à l'identique d'un document réédité des années plus tard |
| RT-10 | **Noyau métier sans dépendance d'infrastructure**, partagé entre Desktop et Cloud | Un calcul de moyenne ou de paie ne peut pas donner deux résultats différents selon le canal de consultation |
| RT-11 | **Migrations de schéma versionnées, jamais destructives**, avec sauvegarde préalable automatique | Une mise à jour ne doit jamais pouvoir perdre de données en contexte non supervisé |
| RT-12 | **Chiffrement de la base au repos** (SQLCipher) et des sauvegardes | Un PC volé ne doit pas livrer les données de 400 familles et la paie du personnel |
| RT-13 | **Tests d'injection de panne** : coupure de courant simulée en plein milieu d'un encaissement, imprimante débranchée, clé USB retirée pendant un import, disque saturé | Le comportement en cas d'incident doit être spécifié et testé, pas découvert en production |
| RT-14 | **Compteurs séquentiels alloués par transaction verrouillée**, jamais par `MAX(numéro)+1` | `MAX+1` produit des doublons dès la moindre concurrence, y compris sur un poste unique avec des tâches de fond |
| RT-15 | **Budget de données mesuré et affiché** dans l'application | Le coût de la connectivité est un frein réel à l'adoption ; le rendre visible le rend gérable |

---

**Suite** → [Chapitre 5 : Modèle de données conceptuel et logique](05-modele-de-donnees.md)
