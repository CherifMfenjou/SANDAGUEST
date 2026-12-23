# Objet du document

Ce cahier des charges décrit ce que le logiciel **NSANDA-GEST** fera pour le Collège Polyvalent Bilingue NSANDAMOUN. Il a été validé par la direction dans sa version 1.0. La présente version 2.1 en est la **version de travail allégée** : elle conserve l'intégralité des engagements et des règles de gestion validés, retire ce qui ne servait qu'à la procédure de validation, et consigne l'éditeur manuel d'emploi du temps livré en V1 (RG-411).

Les numéros des règles de gestion (`RG-xxx`) sont ceux de la version validée, afin qu'ils puissent continuer à être cités. En cas de doute sur une formulation, la version 1.0 signée fait foi. La version 2.1 précise le périmètre réellement ouvert dans le logiciel.

| Rubrique | Renseignement |
|---|---|
| Établissement | Collège Polyvalent Bilingue NSANDAMOUN — NJIKPARA / MAGBA |
| Devise | Excellence – Discipline – Réussite |
| Cycle couvert | Premier cycle, de la 6ᵉ à la 3ᵉ, sections générale et bilingue |
| Organisation de l'année | 3 trimestres, 6 séquences, approche par les compétences (APC) |
| Contraintes de terrain | Ni routeur ni Wi-Fi permanent, courant instable, aucun personnel informatique |

# 1. Objectifs et périmètre

## 1.1 Les objectifs mesurables

Ces objectifs servent de critères de réception du logiciel.

| Nº | Objectif | Cible | Vérification |
|---|---|---|---|
| O1 | Reçu imprimé à chaque versement | Moins de 20 secondes | Chronométrage réel |
| O2 | Aucune disparition possible d'un encaissement | Zéro suppression, par aucun moyen | Tentative devant la direction |
| O3 | État des impayés disponible à tout moment | Immédiat, par classe | Démonstration |
| O4 | Délai de production des bulletins | Moins de 48 heures après clôture des saisies | Séquence de recette |
| O5 | Exactitude des moyennes et des rangs | Zéro écart avec le calcul du censeur | 20 élèves × 12 matières |
| O6 | Décompte des heures des vacataires | Récapitulatif mensuel signé par les deux parties | Contrôle mensuel |
| O7 | Détection précoce du décrochage | Signalement automatique au seuil fixé | Liste hebdomadaire |
| O8 | Conservation des données | Sauvegarde quotidienne, restauration testée | Exercice de restauration |
| O9 | Pilotage à distance | Tableau de bord sur le téléphone du promoteur | Démonstration |

## 1.2 Le périmètre de la version 1

| Inclus | Reporté à une version ultérieure |
|---|---|
| Inscriptions et dossiers élèves | Bibliothèque, cantine, transport, infirmerie, dotation des tenues |
| Caisse, facturation, reçus, impayés | Comptabilité générale OHADA (un export est prévu) |
| Évaluation, bulletins, conseils de classe | Second cycle (prévu dans la structure, activable par paramétrage) |
| Quotas horaires et paie | Déclarations sociales dématérialisées |
| Discipline et assiduité | Application sur les magasins d'applications |
| Emploi du temps manuel (concevoir, consulter, imprimer) | Optimisation automatique de l'emploi du temps (solveur IN-06) |
| Portails promoteur et parents (soldes, bulletins, emploi du temps en lecture) | Alertes SMS et WhatsApp |

# 2. Les cinq principes fondateurs

| Principe | Ce que cela signifie concrètement |
|---|---|
| **1. Fonctionner sans Internet** | Tout le travail quotidien se fait sans réseau. Internet ne sert qu'à alimenter les portails et à faire une copie hors site. S'il n'arrive jamais, rien ne se bloque |
| **2. L'argent ne se modifie jamais** | Un encaissement enregistré ne peut être ni modifié ni supprimé, par personne. Une erreur se corrige par une écriture inverse, motivée et validée par une seconde personne |
| **3. Une coupure ne détruit rien** | Une opération est entièrement enregistrée ou pas du tout. Jamais de demi-encaissement ni de base abîmée |
| **4. La direction décide** | Aucune limite d'effectif ni aucun blocage arbitraire. Le logiciel signale, demande confirmation et garde la trace, mais n'empêche pas |
| **5. Simple à utiliser** | Vocabulaire scolaire camerounais, opérations courantes au clavier, messages en français courant qui disent quoi faire |

> [REGLE] **RG-001 à RG-003.** Cent pour cent des actes de gestion s'exécutent sans Internet. Aucune écriture de caisse ne peut être modifiée ou supprimée. Le logiciel n'oppose aucun refus fondé sur la taille d'une classe : un effectif indicatif peut être fixé, son dépassement déclenche une simple information.

# 3. Architecture de la solution

## 3.1 Les composants

| Composant | Rôle | Sans Internet |
|---|---|---|
| **Poste principal** (bureau de l'administration) | Détient toutes les données : inscriptions, caisse, bulletins, paie | **Oui** |
| Imprimante thermique 80 mm | Reçus de caisse instantanés | **Oui** |
| Imprimante de bureau A4 | Bulletins, listes, états, fiches de paie, emplois du temps | **Oui** |
| Collecte des notes en trois modes | Saisie par les enseignants, voir 3.2 | **Oui** |
| Tableau de bord du promoteur | Pilotage depuis un téléphone | Non |
| Espace des parents | Soldes, versements, bulletins, emploi du temps de la classe | Non |

> [REGLE] **RG-004 et RG-005 — Impression.** À la validation d'un encaissement, le reçu part directement sur l'imprimante thermique, sans aucune fenêtre intermédiaire. Si l'imprimante est indisponible, l'encaissement est quand même enregistré et le reçu s'imprime automatiquement dès son retour.

> [ATTENTION] **Un onduleur de 650 VA minimum est indispensable** sur le poste principal. Le logiciel protège les données contre les coupures, mais seul l'onduleur protège le matériel contre les surtensions au retour du courant.

## 3.2 La saisie des notes sans routeur : trois modes au choix

Chaque enseignant utilise le mode qui lui convient. Les trois fonctionnent en même temps.

| Critère | **Mode A — Clé USB** | **Mode B — Point d'accès du PC** | **Mode C — Poste dédié** |
|---|---|---|---|
| Principe | Feuille Excel pré-remplie, remplie à domicile, rapportée sur clé | Le PC diffuse son propre réseau ; saisie depuis un téléphone | Saisie sur un ordinateur en salle des professeurs |
| Équipement de l'enseignant | Ordinateur avec Excel | Téléphone Android | Aucun |
| Lieu | Domicile | Bâtiment administratif, portée de 15 à 25 m | Salle des professeurs |
| Enseignants simultanés | Illimité | Jusqu'à 15 | Un seul |
| Contrôle des notes | À l'import, avec rapport | Immédiat | Immédiat |

> [REGLE] **RG-006 à RG-010 — Sécurité de la collecte.** Les contrôles sont identiques dans les trois modes : note comprise entre zéro et le barème, élève appartenant à la classe, séquence non verrouillée. Les feuilles du Mode A portent un sceau électronique : une feuille altérée, fabriquée hors du logiciel ou déjà importée est refusée. Aucune note n'est intégrée sans validation d'un rapport de contrôle, et l'intégration est totale ou nulle. En Mode B, l'enseignant n'accède qu'à ses propres classes et matières, et le point d'accès est coupé hors des plages horaires fixées.

## 3.3 Les portails mobiles

Les portails s'ouvrent dans le navigateur du téléphone, sans application à télécharger.

| Portail | Contenu |
|---|---|
| **Tableau de bord du promoteur** | Encaissements du jour, solde de caisse, impayés par classe, effectifs, heures dispensées, validation à distance de la paie et des remises |
| **Espace des parents** | Solde et échéances, historique des versements, bulletins PDF avec QR Code, absences de l'enfant, emploi du temps de sa classe |

Le **QR Code** imprimé sur chaque bulletin permet à quiconque de vérifier, en le scannant, que le document est authentique et n'a pas été retouché. La vérification fonctionne aussi hors ligne.

> [REGLE] **RG-011.** Un parent ne voit que ses propres enfants, en lecture seule.

> [ATTENTION] Les chiffres des portails datent de la **dernière synchronisation**, indiquée en haut de l'écran. La donnée qui fait foi est celle du poste principal.

# 4. Qui a le droit de faire quoi

Chaque agent a son propre identifiant ; les comptes partagés sont interdits. Les droits sont attribués par fonction.

**C** créer · **L** consulter · **M** modifier · **V** valider · **X** imprimer · **—** aucun accès

| Domaine | Promoteur | Principal | Censeur | Surv. gén. | Économe | Enseignant | Parent |
|---|---|---|---|---|---|---|---|
| Paramétrage, grille des frais | C L M V | C L M V | L | — | L | — | — |
| Dossiers et inscriptions | L X | **C L M X** | L | L | L | L (sa classe) | L (son enfant) |
| Encaissement et reçus | L X | **C L X** | — | — | **C L X** | — | L (son enfant) |
| Annulation d'un reçu, remise | **V** | **V** | — | — | C (demande) | — | — |
| Saisie des notes | — | L | L M X | — | — | **C L M** (ses classes) | — |
| Verrouillage des notes, bulletins | L X | V X | **C V X** | L | — | L | L X (son enfant) |
| Discipline et absences | L X | C L M V X | L | **C L M X** | — | C (son cours) | L (son enfant) |
| Emploi du temps | L X | **C L M X** | **C L M X** | L X | — | L X (ses classes) | L (la classe de son enfant) |
| Heures et émargement | L V X | L V X | **C L M V X** | L | L | C L (les siennes) | — |
| Calcul de la paie | L X | L X | — | — | **C L X** | L (la sienne) | — |
| Validation de la paie | **V** | V | — | — | — | — | — |
| Comptes utilisateurs | L V | **C L M V** | — | — | — | — | — |
| Tableau de bord (argent) | L | L | L | — | L | — | — |

Le rôle **secrétaire** n'existe plus dans le logiciel : les inscriptions sont tenues par le principal ; la caisse par le principal, le promoteur et l'économe. L'enseignant n'ouvre pas le tableau de bord : il arrive sur les notes. Le surveillant général ne voit aucune information d'argent.

> [REGLE] **RG-015 à RG-018 — Séparation des tâches.** Celui qui encaisse ne valide pas l'annulation de son reçu. Celui qui calcule la paie ne la valide pas. Celui qui saisit une note ne la déverrouille pas. Celui qui encaisse n'accorde pas de remise. Ces interdictions sont techniques et s'appliquent à tous, promoteur compris. Une délégation datée et tracée couvre les absences.

# 5. Les modules

## 5.1 Inscriptions et scolarité

L'agent saisit l'identité de l'élève, ses tuteurs et sa classe ; le logiciel détecte les doublons probables, attribue le matricule, calcule les frais et l'échéancier, puis imprime le reçu et la fiche d'inscription.

> [REGLE] **RG-101 à RG-105.** Le matricule `CPBN-AA-NNNN` est attribué une fois et ne change jamais. Le dossier de l'élève est permanent, l'inscription est annuelle, ce qui conserve tout le parcours. Les doublons probables sont signalés, l'agent tranche. Une mutation de classe conserve notes, versements et discipline. Une classe entière peut être réinscrite en une opération à la rentrée.

## 5.2 Caisse, facturation et impayés

| Nature du frais | Caractéristique |
|---|---|
| Inscription | Payable en une fois |
| Pension | En tranches avec échéances |
| APEE | Selon le calendrier de l'association |
| Frais annexes | Activables librement : examen blanc, sortie, duplicata… |

**L'encaissement** : recherche de l'élève, affichage de sa situation, saisie du montant (la prochaine échéance est proposée), validation, impression. L'ensemble prend moins de 20 secondes.

> [REGLE] **RG-201 à RG-204.** Les tarifs sont datés : un changement en cours d'année n'altère ni les échéanciers établis ni les reçus émis. Les montants sont en francs entiers, sans décimale. Tout montant est accepté, même partiel. Le versement s'impute automatiquement selon l'ordre fixé par la direction, l'agent peut le modifier, et le détail figure sur le reçu.

> [REGLE] **RG-205 à RG-209 — Traçabilité.** Les reçus sont numérotés sans aucun trou ; un numéro manquant est détecté au démarrage. Chaque écriture est chaînée électroniquement à la précédente, ce qui rend toute altération détectable. Aucune écriture ne se supprime : une erreur se corrige par contre-passation motivée, validée par une seconde personne, avec reçu d'annulation. Toute réimpression porte la mention « DUPLICATA ».

> [REGLE] **RG-210 à RG-212 — Contrôle quotidien et impayés.** Chaque soir, l'économe arrête la caisse : tout écart avec le comptage physique, même d'un franc, doit être justifié avant clôture. Les sorties au-delà d'un seuil fixé exigent une validation préalable. L'état des impayés est disponible à tout instant, par classe, par ancienneté ou par famille, et les relances graduées sont tracées.

## 5.3 Évaluation et bulletins MINESEC

L'année compte six séquences regroupées en trois trimestres. Pour chaque séquence et chaque matière, les interrogations, devoirs et évaluations séquentielles ont un poids fixé par la direction ; chaque matière a un coefficient par niveau.

> [REGLE] **RG-301 à RG-307 — Calculs.** Une note doit être comprise entre zéro et le barème. La moyenne de matière est la moyenne pondérée des évaluations. La moyenne générale est la somme des moyennes multipliées par leur coefficient, divisée par la somme des coefficients retenus, arrondie au centième. Une matière non évaluée est exclue du calcul, et non comptée zéro. Une absence non justifiée compte zéro ; une absence justifiée neutralise l'évaluation. Les ex æquo partagent le rang et le suivant est décalé. Un élève sans aucune note est « non classé ». Les mentions suivent un barème modifiable.

> [REGLE] **RG-310 et RG-311 — Verrouillage.** Le censeur verrouille la séquence au vu d'un état de complétude des saisies. Une correction après verrouillage n'est possible que par le censeur ou le principal, avec motif écrit ; elle recalcule automatiquement moyennes, rangs et bulletins, et figure dans un état consultable par la direction.

**Le bulletin** est imprimé en A4 de qualité vectorielle. Il comporte l'en-tête officiel, l'identification de l'élève, le détail par matière avec moyenne, coefficient, rang et appréciation, les sous-totaux par domaine de compétences, la synthèse (moyenne, rang, mention, statistiques de classe), le bilan d'assiduité et de discipline, les appréciations, et le QR Code de vérification.

> [REGLE] **RG-312 et RG-313.** Le bulletin des classes bilingues est rédigé dans les deux langues, selon la maquette validée par la direction. Chaque bulletin est archivé avec son empreinte électronique et se réimprime à l'identique, même si des notes ont changé depuis.

## 5.4 Quotas horaires et paie

| Critère | Titulaire | Vacataire |
|---|---|---|
| Rémunération | Salaire mensuel fixe | Heures visées × taux horaire |
| Variables | Primes, indemnités, retenues | Heures visées par le censeur |
| Justificatif | Contrat de travail | Récapitulatif mensuel signé |

**Le décompte des heures** : les séances d'émargement s'appuient sur les affectations (enseignant, matière, classe) et, lorsque la grille est remplie, sur l'emploi du temps ; l'enseignant les déclare ; le censeur les vise ; le logiciel édite un récapitulatif mensuel ; l'économe calcule la paie sur cette base.

> [REGLE] **RG-401 à RG-403.** Seules les heures visées sont payées. Toute séance déclarée doit indiquer le contenu de la leçon, ce qui alimente aussi le suivi du programme. Le logiciel signale au censeur les déclarations improbables — chevauchements, jours fériés, volumes excessifs — sans jamais trancher à sa place.

> [REGLE] **RG-410 à RG-412.** Aucun taux n'est inscrit en dur : cotisations, impôt, plafonds et taux horaires sont des paramètres datés, modifiables sans intervention sur le logiciel. L'économe calcule, le promoteur ou le principal valide, au besoin depuis son téléphone. Un cycle validé est définitif ; une correction passe par un cycle rectificatif.

> [ATTENTION] Les taux sociaux et fiscaux livrés sont une configuration initiale. Ils **doivent être contresignés par le comptable de l'établissement** avant la première paie réelle.

## 5.5 Discipline et assiduité

L'appel se fait par le surveillant général, le censeur ou le principal. Les justificatifs sont enregistrés par le surveillant général, le censeur ou le principal.

> [REGLE] **RG-501 à RG-503.** L'appel d'une classe de soixante élèves prend moins d'une minute : on désigne seulement les absents. Une absence justifiée après coup est requalifiée et le censeur est prévenu si un bulletin doit être réédité.

> [REGLE] **RG-510 et RG-511.** Les sanctions lourdes — exclusion temporaire, conseil de discipline — sont validées par le principal. La rubrique « Assiduité et discipline » du bulletin est remplie automatiquement à partir des saisies de la période.

## 5.6 Emploi du temps (éditeur manuel, RG-411)

Le logiciel fournit une **grille hebdomadaire** (lundi à vendredi) pour concevoir, consulter et imprimer l'emploi du temps d'une classe. Ce n'est pas un solveur automatique : le censeur ou le principal place les cours à la main.

**Concevoir.** On choisit une classe. La grille reprend les créneaux habituels du premier cycle (07:30 à 15:30), avec la récréation et la pause de midi. Un clic sur une case ouvre la liste des **cours déjà affectés à cette classe** (matière et enseignant, issus de Heures et paie). On enregistre, on remplace ou on retire. Une salle peut être indiquée. On ne place rien sur une pause. Si le même enseignant a déjà un cours à la même heure dans une autre classe, le placement est refusé.

**Consulter et imprimer.** Le principal, le censeur, le promoteur et le surveillant général voient toutes les classes. L'enseignant ne voit que les siennes. Le bouton Imprimer produit un PDF A4 paysage, même présentation que les bulletins.

**Portail parents.** Après publication de la copie, le parent lit l'emploi du temps de la classe de chaque enfant, sans pouvoir le modifier.

> [REGLE] **RG-411 (livré en V1).** L'emploi du temps décline les affectations en créneaux (jour, horaire, salle). Seuls le principal et le censeur conçoivent. La détection de conflit porte sur le même enseignant au même créneau. L'optimisation automatique (I7 / IN-06) reste hors V1.

# 6. Les innovations à valeur ajoutée

Celles qui sont retenues pour la version 1 figurent au chapitre 9.2 ; les autres restent disponibles pour une version ultérieure.

| Nº | Innovation | Apport |
|---|---|---|
| **I1** | Relance prédictive des impayés | Repère les familles dont les paiements se dégradent avant que la dette ne devienne critique |
| **I2** | Projection de trésorerie | Annonce trois mois à l'avance les mois tendus, notamment pour les salaires |
| **I3** | Détection des anomalies de notes | Signale au censeur, avant verrouillage, la dizaine de notes statistiquement suspectes |
| **I4** | Alerte de décrochage | Croise résultats, absences, discipline et paiements pour lister chaque semaine les élèves à recevoir |
| **I5** | Contrôleur d'intégrité quotidien | Vérifie chaque soir la numérotation, la chaîne des écritures et les soldes, et alerte en cas d'anomalie |
| **I6** | Assistant de rentrée | Enchaîne réinscriptions, constitution des classes et éditions, divise par trois le temps de la rentrée |

L'**éditeur manuel d'emploi du temps** (grille, conflits enseignant, impression, lecture parents) est livré en V1. L'**optimisation automatique** (I7 / IN-06) reste reportée. Cinq autres propositions restent disponibles : couverture du programme (I8), poste de secours (I9), fiche de suivi pluriannuel (I10), simulateur de grille tarifaire (I11) et registre des dérogations (I12).

# 7. Sécurité et sauvegardes

| Mesure | Mise en œuvre |
|---|---|
| Accès | Identifiant personnel, mot de passe de 12 caractères, code confidentiel pour les opérations sensibles, blocage après 5 échecs, verrouillage de l'écran après 10 minutes |
| Données | Base et sauvegardes chiffrées : un ordinateur volé ne livre rien |
| Journal | Toutes les actions importantes sont tracées (qui, quoi, quand, valeur avant) ; le journal ne peut être ni modifié ni purgé (RG-603) |
| Sauvegardes | Règle 3-2-1 : copie horaire locale, clé USB quotidienne au coffre, copie en ligne à chaque connexion ; restaurabilité vérifiée chaque semaine (RG-604) |
| Confidentialité | Accès limité au besoin, aucune liste nominative publiée en ligne, exports journalisés |

> [ATTENTION] Deux responsabilités restent humaines. **La clé de chiffrement** doit être conservée sous pli scellé au coffre, avec un second exemplaire chez le promoteur : perdue, elle rend les données définitivement inaccessibles. **La clé USB de sauvegarde** doit être branchée et rangée chaque jour par une personne nommément désignée.

# 8. Déroulement du projet

Le projet est livré en dix lots successifs, chacun démontré puis réceptionné par la direction. La caisse est en service réel dès le quatrième mois.

| Mois | Lot | Jalon de réception |
|---|---|---|
| M1 – M2 | L0 — Socle : sécurité, comptes, sauvegardes, impression | Démonstration |
| M2 – M3 | L1 — Inscriptions et scolarité | Inscription complète par le principal |
| M3 – M4 | L2 — Caisse et facturation | Caisse en service, en double avec le carnet papier pendant un mois (RG-701) |
| M4 – M6 | L3 — Évaluation et bulletins | Bulletins d'une classe validés par le censeur |
| M5 – M6 | L4 — Collecte tri-mode | Essai avec cinq enseignants |
| M6 – M8 | L5 — Quotas, paie et emploi du temps | Paie blanche comparée au calcul manuel ; grille d'une classe conçue et imprimée |
| M7 | L6 — Discipline et assiduité | Réception |
| M8 – M9 | L7 — Portails mobiles | Démonstration sur le téléphone du promoteur |
| M9 – M10 | L8 — Innovations retenues | Réception |
| M10 | L9 — Recette générale, reprise des données, formation | **Procès-verbal de réception définitive** |

> [ATTENTION] **Calage sur le calendrier scolaire.** La caisse doit être en service **avant la période de réinscription**, et les bulletins éprouvés **au moins une séquence avant** leur usage officiel.

**Reprise des données** : élèves et soldes de scolarité par import et saisie d'ouverture tracée ; personnel par saisie assistée ; les archives des années antérieures restent sur papier.

**Formation** : sur les données réelles de l'établissement — deux jours pour l'économe, un jour et demi pour le censeur (notes, affectations, emploi du temps), un jour pour le principal, une demi-journée pour le surveillant général, deux heures pour le promoteur, une heure par groupe d'enseignants, un jour supplémentaire pour le référent interne. Une présence sur site accompagne les premiers jours de caisse.

# 9. Engagements et paramètres arrêtés

## 9.1 Prérequis à la charge de l'établissement

| Nº | Prérequis | Échéance |
|---|---|---|
| P1 | Poste principal : 8 Go de mémoire, disque SSD, Windows 10 ou 11 | Avant M1 |
| P2 | **Onduleur 650 VA minimum** | Avant M1 |
| P3 | Imprimante thermique 80 mm et imprimante A4 | Avant M2 |
| P4 | Deux clés USB de sauvegarde | Avant M2 |
| P5 | **Désignation d'un référent interne**, rigoureux et disponible | Avant M1 |
| P6 | Grille complète des frais de l'année | Avant M2 |
| P7 | **Un bulletin papier réel** servant de modèle | Avant M4 |
| P8 | **Taux sociaux et fiscaux contresignés par le comptable** | Avant M6 |
| P9 | Liste du personnel avec statut, salaire ou taux horaire | Avant M6 |
| P10 | Connexion mobile ponctuelle pour la synchronisation des portails | Avant M8 |

La maîtrise d'œuvre fournit en retour le logiciel conforme, son installation, la reprise des données, la formation, la documentation en français, la garantie de correction des anomalies, ainsi que le code source. Toute demande nouvelle fait l'objet d'une évaluation écrite de délai et de coût, puis d'un accord écrit de la direction avant d'être engagée.

## 9.2 Paramètres arrêtés lors de la validation

| Sujet | Paramètre retenu |
|---|---|
| Élève non à jour de ses frais | Signalé avec confirmation de la direction, jamais bloqué |
| Rang visible dans l'espace parents | Non — réservé au bulletin papier |
| Note de conduite sur le bulletin | Appréciation du professeur titulaire, sans barème automatique |
| Date de bascule | Une rentrée scolaire |
| Innovations en version 1 | I1, I3, I5 et I6 |
| Maintenance après garantie | Contrat annuel, assistance aux heures ouvrées |

Ces paramètres sont modifiables par la direction dans le logiciel, à l'exception de la date de bascule et du périmètre, qui relèvent du planning.
