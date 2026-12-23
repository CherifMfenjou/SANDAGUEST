# Fiche d'identification du document

| Rubrique | Renseignement |
|---|---|
| Intitulé du document | Cahier des Charges Fonctionnel et Technique (CdCFT) |
| Objet | Informatisation de la gestion administrative, financière et pédagogique |
| Établissement bénéficiaire | Collège Polyvalent Bilingue NSANDAMOUN |
| Localisation | NJIKPARA / MAGBA, Département du Noun, Région de l'Ouest, Cameroun |
| Devise de l'établissement | Excellence – Discipline – Réussite |
| Nom du progiciel | NSANDA-GEST |
| Version du document | 1.0 — Version soumise à validation |
| Nature du document | Document de cadrage et de validation contractuelle |
| Destinataire principal | Monsieur le Promoteur / Monsieur le Principal |
| Rédigé par | Maîtrise d'œuvre — Consultant en Systèmes d'Information |
| Nombre de pages | Voir pied de page |
| Statut | **En attente de validation formelle par la direction** |

## Suivi des versions

| Version | Date | Auteur | Nature de la modification |
|---|---|---|---|
| 0.1 | — | Maîtrise d'œuvre | Recueil initial des besoins auprès de la direction |
| 0.5 | — | Maîtrise d'œuvre | Première rédaction complète des modules |
| 1.0 | — | Maîtrise d'œuvre | Version consolidée soumise à la validation de la direction |

## Diffusion

| Destinataire | Fonction | Pour |
|---|---|---|
| Le Promoteur / Fondateur | Décideur, financeur du projet | **Validation et signature** |
| Le Principal | Responsable de l'exécution quotidienne | **Validation et signature** |
| L'Économe / Intendant | Responsable de la caisse et de la paie | Relecture des chapitres 5.2 et 5.4 |
| Le Censeur | Responsable du domaine pédagogique | Relecture des chapitres 5.3 et 5.5 |
| La Maîtrise d'œuvre | Réalisation du logiciel | Exécution |

<!-- PAGE -->

# Guide de lecture à l'attention de la direction

## À quoi sert ce document

Ce document décrit, **dans un langage volontairement accessible**, l'intégralité de ce que le logiciel NSANDA-GEST fera pour le Collège Polyvalent Bilingue NSANDAMOUN. Il n'exige aucune connaissance en informatique pour être compris.

Il poursuit trois objectifs.

1. **Vous permettre de vérifier que rien n'a été oublié.** Chaque besoin que vous avez exprimé se retrouve ici sous forme écrite et numérotée.
2. **Fixer clairement les engagements réciproques.** Ce qui sera livré, dans quel ordre, dans quels délais, et ce que l'établissement doit fournir de son côté.
3. **Servir de référence en cas de désaccord.** Une fois signé, ce document fait foi. Toute demande nouvelle apparue après signature sera traitée comme une évolution, avec son propre délai et son propre coût.

> [ATTENTION] **Ce document n'est pas définitif tant qu'il n'est pas signé.** Vous êtes invité à l'annoter librement, à barrer ce qui ne correspond pas à votre intention, et à porter vos réserves dans la grille de validation prévue au chapitre 12. Une réserve écrite vaut mieux qu'un malentendu découvert en cours de développement.

## Comment lire ce document efficacement

Vous n'êtes pas obligé de tout lire dans l'ordre. Le tableau ci-dessous indique le chemin de lecture le plus court selon votre fonction.

| Si vous êtes… | Lisez en priorité | Temps estimé |
|---|---|---|
| Le Promoteur | Chapitres 1, 2, 6, 8, 10, 11 et 12 | 45 minutes |
| Le Principal | L'intégralité du document | 2 heures |
| L'Économe | Chapitres 5.2 (Caisse), 5.4 (Paie) et 7 (Sécurité) | 40 minutes |
| Le Censeur | Chapitres 5.3 (Évaluation), 5.5 (Discipline) et 3.3 (Saisie des notes) | 40 minutes |

## Les conventions employées dans ce document

Pour faciliter la lecture, quatre types d'encadrés sont utilisés.

> [REGLE] **Règle de gestion.** Un encadré bleu énonce une règle que le logiciel appliquera automatiquement et systématiquement. Ces règles sont numérotées afin de pouvoir être citées précisément. Elles constituent le cœur de votre validation : c'est en les lisant que vous vérifiez que le logiciel se comportera comme votre établissement le souhaite.

> [ATTENTION] **Point de vigilance.** Un encadré orange signale une contrainte, une limite ou un risque dont vous devez avoir conscience avant de signer.

> [DECISION] **Décision attendue de la direction.** Un encadré rose signale un choix que le logiciel ne peut pas faire à votre place et sur lequel votre arbitrage écrit est nécessaire. L'ensemble de ces décisions est récapitulé au chapitre 11.

> **Information complémentaire.** Un encadré gris apporte une précision utile mais non contractuelle.

## Vocabulaire

Ce document emploie systématiquement le vocabulaire de l'enseignement secondaire camerounais : *séquence*, *trimestre*, *APEE*, *pension*, *censeur*, *économe*, *surveillant général*, *vacataire*. Le logiciel lui-même n'affichera jamais d'autre vocabulaire à l'écran. Les rares termes techniques indispensables sont expliqués au glossaire, en annexe A.

<!-- PAGE -->

# 1. Contexte, enjeux et objectifs

## 1.1 Présentation de l'établissement

Le Collège Polyvalent Bilingue NSANDAMOUN est un établissement d'enseignement secondaire privé situé à Nsandamoun / Njikpara, dans l'Arrondissement de Magba, Département du Noun. Placé sous la devise **Excellence – Discipline – Réussite**, il accueille les élèves du premier cycle de l'enseignement secondaire général, de la classe de sixième à la classe de troisième, en section francophone comme en section bilingue.

| Caractéristique | Situation retenue pour le projet |
|---|---|
| Cycle couvert | Premier cycle complet : 6ᵉ, 5ᵉ, 4ᵉ, 3ᵉ |
| Sections | Enseignement général et enseignement bilingue |
| Examen préparé | Brevet d'Études du Premier Cycle (BEPC) |
| Disciplines principales | Mathématiques, Français, Anglais, Sciences de la Vie et de la Terre, Physique-Chimie, Histoire-Géographie, Informatique, Éducation à la Citoyenneté et à la Morale, et toute autre discipline que la direction déciderait d'ajouter |
| Organisation de l'année | 3 trimestres, 6 séquences d'évaluation |
| Approche pédagogique | Approche Par les Compétences (APC), conformément aux orientations du MINESEC |
| Politique d'effectifs | **Aucune limite rigide par classe.** La répartition et la taille des classes relèvent exclusivement de la décision de la direction |

## 1.2 La situation actuelle et ses difficultés

La gestion de l'établissement repose aujourd'hui sur des registres papier et des classeurs bureautiques tenus manuellement. Ce fonctionnement, éprouvé, atteint ses limites à mesure que les effectifs progressent. Les difficultés observées sont les suivantes.

| Domaine | Difficulté constatée aujourd'hui | Conséquence concrète |
|---|---|---|
| Caisse | Reçus manuscrits sur carnet à souche, report manuel dans un cahier | Recherche longue d'un versement ancien ; risque d'erreur de report ; contestation possible d'un parent sans preuve opposable |
| Suivi des impayés | Recensement manuel classe par classe | Le point exact des impayés n'est connu qu'au prix de plusieurs journées de travail, souvent trop tard dans le trimestre |
| Bulletins | Calcul des moyennes et des rangs à la calculatrice, recopie manuelle | Plusieurs semaines de travail par séquence ; erreurs de calcul et de recopie difficiles à détecter ; retard de remise aux familles |
| Paie des vacataires | Décompte des heures sur cahier d'émargement, calcul manuel | Contestations récurrentes sur le nombre d'heures dispensées ; absence de justificatif consolidé |
| Assiduité | Feuilles d'appel non centralisées | L'absentéisme durable d'un élève n'est détecté qu'après plusieurs semaines |
| Pilotage | Absence de vision consolidée | Le promoteur ne dispose pas d'une image fiable et immédiate de la trésorerie et des effectifs |
| Archives | Documents papier uniques | Un sinistre, une inondation ou une simple perte détruit définitivement l'information |

## 1.3 Les contraintes locales qui déterminent toute la conception

Ce projet ne peut pas être conçu comme un logiciel de gestion ordinaire. Trois contraintes de terrain, incontournables, commandent l'ensemble des choix techniques.

| Contrainte | Réalité du terrain | Conséquence imposée à la solution |
|---|---|---|
| **Absence de réseau permanent** | L'établissement ne dispose ni de routeur, ni de connexion Internet stable. L'accès au réseau se limite à un partage de connexion depuis un téléphone, de manière ponctuelle | Le logiciel doit fonctionner **intégralement sans Internet**. Aucune fonction, sans exception, ne peut dépendre du réseau |
| **Instabilité du courant électrique** | Coupures fréquentes, brutales et non annoncées | Le logiciel doit garantir qu'une coupure survenant au milieu d'une opération ne détruit ni ne corrompt jamais aucune donnée |
| **Absence de personnel informatique** | Aucun agent de l'établissement n'a de formation informatique | Le logiciel doit s'utiliser sans compétence technique, se sauvegarder tout seul, et se réparer par des gestes simples décrits en français |

> [REGLE] **RG-001 — Autonomie hors ligne totale.** Cent pour cent des actes de gestion de l'établissement — inscrire un élève, encaisser un versement, imprimer un reçu, saisir des notes, calculer et imprimer un bulletin, établir une fiche de paie — s'exécutent sans aucune connexion à Internet, sans dégradation de service et sans attente pour l'utilisateur. Internet n'est utilisé que pour des fonctions de confort : envoi des SMS, consultation par les parents, tableau de bord du promoteur à distance.

## 1.4 Les objectifs poursuivis et leur mesure

Un projet informatique ne vaut que par les résultats concrets qu'il produit. Les objectifs ci-dessous sont ceux sur lesquels la maîtrise d'œuvre s'engage et sur lesquels la réussite du projet sera jugée en fin de première année d'exploitation.

| Nº | Objectif | Situation actuelle | Cible visée | Comment le vérifier |
|---|---|---|---|---|
| O1 | Délivrer un reçu imprimé immédiatement à chaque versement | Reçu manuscrit, 2 à 3 minutes | **Moins de 20 secondes**, reçu imprimé | Chronométrage en situation réelle |
| O2 | Supprimer toute possibilité de disparition d'un encaissement | Non garantie | **Zéro suppression possible**, par quelque moyen que ce soit | Tentative de suppression en présence de la direction |
| O3 | Connaître l'état des impayés à tout moment | Plusieurs jours de travail | **Immédiat**, à l'écran et imprimable par classe | Démonstration |
| O4 | Réduire le délai de production des bulletins | 3 à 4 semaines | **Moins de 48 heures** après la clôture des saisies | Mesure sur la séquence de recette |
| O5 | Supprimer les erreurs de calcul de moyennes et de rangs | Erreurs résiduelles inévitables | **Zéro écart** avec le calcul de contrôle du censeur | Double calcul sur 20 élèves × 12 matières |
| O6 | Fiabiliser le décompte des heures des vacataires | Contestations fréquentes | **Décompte contradictoire signé** chaque mois | Récapitulatif mensuel contresigné |
| O7 | Détecter tôt le décrochage d'un élève | Détection tardive | **Signalement automatique** dès le seuil fixé par la direction | Liste d'alerte hebdomadaire |
| O8 | Garantir la conservation des données | Aucune garantie | **Sauvegarde automatique quotidienne**, restauration testée | Exercice de restauration en recette |
| O9 | Donner au promoteur une vision permanente | Aucune | **Tableau de bord consultable sur téléphone** | Démonstration |

## 1.5 Périmètre du projet

Il est aussi important de dire ce que le logiciel fera que de dire ce qu'il ne fera pas. Le tableau suivant fixe la frontière de la première version, appelée V1.

| Domaine | Inclus dans la V1 | Reporté à une version ultérieure |
|---|---|---|
| Inscriptions et dossiers élèves | Oui, intégralement | — |
| Caisse, facturation, reçus, impayés | Oui, intégralement | — |
| Évaluation, bulletins, conseils de classe | Oui, intégralement | — |
| Quotas horaires et paie | Oui, intégralement | Déclarations sociales dématérialisées auprès des organismes |
| Discipline et assiduité | Oui, intégralement | — |
| Portails mobiles promoteur et parents | Oui | Application téléchargeable sur les magasins d'applications |
| Alertes SMS et WhatsApp | Oui | Serveur vocal interactif |
| Emploi du temps | Aide à la construction et contrôle des conflits | Optimisation automatique complète |
| Bibliothèque, cantine, transport, infirmerie | Non | Oui, modules complémentaires |
| Second cycle (Seconde à Terminale) | Non, mais **la structure du logiciel le prévoit** | Activation par simple paramétrage le jour où l'établissement ouvrira le second cycle |
| Comptabilité générale normalisée OHADA | Non | Export des écritures vers le cabinet comptable |

> [DECISION] **Décision D1 attendue.** La direction confirme-t-elle le périmètre de la V1 tel que défini ci-dessus ? Souhaite-t-elle en retirer un domaine, ou au contraire y intégrer dès la première version l'un des modules reportés ?

<!-- PAGE -->

# 2. Les principes fondateurs de la solution

Cinq principes gouvernent l'ensemble de la conception. Ils ne sont pas négociables car chacun répond directement à une contrainte de terrain ou à une exigence de sécurité. Toute décision technique ultérieure devra s'y conformer.

## Principe 1 — Le logiciel fonctionne sans Internet, par conception

Le réseau n'est pas une condition de fonctionnement, mais un simple confort supplémentaire. Le logiciel n'est pas un site Internet auquel on se connecte : c'est un programme installé sur l'ordinateur de l'établissement, qui conserve toutes les données localement et travaille en autonomie complète.

Lorsqu'une connexion devient disponible — un partage de connexion depuis un téléphone, par exemple — le logiciel en profite silencieusement pour envoyer les données vers l'espace en ligne et expédier les SMS en attente. Si cette connexion n'arrive jamais, **rien ne se bloque et rien ne se perd** : le travail quotidien continue exactement de la même manière.

## Principe 2 — L'argent s'inscrit dans un journal, il ne se modifie jamais

Toute somme encaissée est inscrite dans un journal comparable à un carnet à souche officiel. Une fois l'écriture enregistrée, **elle ne peut plus jamais être modifiée ni supprimée**, ni par la secrétaire, ni par l'économe, ni par le principal, ni par le promoteur, ni par un informaticien.

Corriger une erreur reste évidemment possible, mais uniquement selon le procédé comptable régulier : on enregistre une **contre-passation**, c'est-à-dire une écriture inverse qui annule la première, en indiquant le motif et en la faisant valider par une autre personne. Les deux écritures restent visibles. La trace de l'erreur et de sa correction demeure.

> [REGLE] **RG-002 — Immuabilité du journal financier.** Aucune fonction du logiciel, aucun profil d'utilisateur et aucun accès technique ne permet de modifier ou de supprimer une écriture de caisse enregistrée. Toute correction s'effectue exclusivement par contre-passation motivée et validée par une seconde personne.

## Principe 3 — Une coupure de courant ne détruit jamais rien

Le logiciel est construit de telle sorte qu'une opération est **soit entièrement enregistrée, soit pas du tout enregistrée**. Il n'existe aucun état intermédiaire.

Concrètement : si le courant est coupé à l'instant précis où l'économe valide un encaissement de 25 000 FCFA, alors au redémarrage de l'ordinateur, de deux choses l'une. Soit l'écriture existe et le reçu s'imprime automatiquement. Soit l'écriture n'existe pas du tout et l'opération est simplement à refaire. **Jamais un demi-encaissement, jamais une base de données abîmée.** Ce comportement fait l'objet d'un test de réception spécifique, réalisé en coupant réellement le courant à dix reprises.

## Principe 4 — La direction décide, le logiciel n'interdit pas

Le logiciel n'a pas vocation à se substituer à l'autorité du chef d'établissement. Il ne fixe **aucune limite arbitraire** : ni sur le nombre d'élèves par classe, ni sur la répartition des élèves, ni sur les dérogations de scolarité.

Lorsqu'une situation sort de l'ordinaire — une classe qui dépasse l'effectif habituel, un élève admis à composer alors qu'il n'est pas à jour de ses frais — le logiciel **signale**, **demande une confirmation** et **conserve la trace** de la décision et de son auteur. Mais il n'empêche jamais la direction d'agir.

> [REGLE] **RG-003 — Aucun blocage d'effectif.** Le logiciel n'oppose aucun refus fondé sur la taille d'une classe. Un effectif indicatif peut être renseigné par la direction : son dépassement déclenche un simple message d'information, jamais un refus d'inscription.

## Principe 5 — L'ergonomie est pensée pour un utilisateur non informaticien

Les personnes qui utiliseront ce logiciel tous les jours ne sont pas informaticiennes. La conception en tient compte de bout en bout : vocabulaire exclusivement scolaire et camerounais, écrans épurés, opérations courantes réalisables au clavier seul sans souris, messages d'erreur rédigés en français courant et indiquant toujours quoi faire.

Deux objectifs chiffrés d'ergonomie sont retenus comme critères de réception :

- encaisser un versement et imprimer le reçu en **moins de 20 secondes** ;
- saisir une colonne de **60 notes en moins de 4 minutes**.

<!-- PAGE -->

# 3. Architecture générale de la solution

## 3.1 Vue d'ensemble

La solution s'organise autour d'un ordinateur central installé dans le bureau de l'administration, appelé le **poste principal**. Cet ordinateur détient la totalité des données de l'établissement et fonctionne en autonomie complète. Tous les autres éléments gravitent autour de lui.

| Élément | Où se trouve-t-il | À quoi sert-il | Fonctionne-t-il sans Internet |
|---|---|---|---|
| **Poste principal** (application Desktop) | Bureau de l'administration | Cœur du système : inscriptions, caisse, bulletins, paie. Détient toutes les données | **Oui, intégralement** |
| **Imprimante thermique 80 mm** | Reliée au poste principal | Impression instantanée des reçus de caisse | **Oui** |
| **Imprimante de bureau A4** | Reliée au poste principal | Bulletins, listes, états comptables, fiches de paie | **Oui** |
| **Poste de saisie dédié** | Salle des professeurs ou secrétariat | Saisie rapide des notes et des absences par les enseignants | **Oui** |
| **Clés USB de collecte** | Remises aux enseignants | Transport des feuilles de notes vers et depuis le domicile de l'enseignant | **Oui** |
| **Téléphones des enseignants** | — | Saisie des notes en se connectant au point d'accès diffusé par le poste principal | **Oui** (réseau local, sans Internet) |
| **Téléphone du promoteur** | — | Tableau de bord de pilotage à distance | Non — nécessite Internet |
| **Téléphones des parents** | — | Consultation des soldes et des bulletins | Non — nécessite Internet |
| **Espace en ligne** | Hébergement distant | Copie de sauvegarde, portails mobiles, envoi des SMS | Non — par nature |

> **Le point essentiel à retenir.** La partie gauche de ce tableau — celle qui fait tourner l'établissement au quotidien — fonctionne intégralement sans Internet. Seules les fonctions de consultation à distance et d'envoi de SMS en dépendent. Si Internet n'arrive jamais, le collège continue de fonctionner normalement.

## 3.2 Le poste principal : le cœur du dispositif

### 3.2.1 Ce qu'il fait

Le poste principal héberge l'application de gestion et la base de données complète de l'établissement. Il est utilisé par le principal, l'économe, la secrétaire, le censeur et le surveillant général, chacun avec son propre identifiant et ses propres droits.

### 3.2.2 L'impression : un point d'attention particulier

L'impression des reçus a fait l'objet d'un soin spécifique, car c'est l'opération la plus fréquente et la plus visible pour les familles.

> [REGLE] **RG-004 — Impression sans boîte de dialogue.** Lorsque l'économe valide un encaissement, le reçu part directement sur l'imprimante thermique. Aucune fenêtre « Choisir une imprimante », aucun aperçu, aucune confirmation. Le geste de l'utilisateur se limite à la validation de l'encaissement.

> [REGLE] **RG-005 — L'imprimante en panne ne bloque jamais la caisse.** Si l'imprimante est éteinte, débranchée ou à court de papier, l'encaissement est malgré tout enregistré et le reçu est placé dans une file d'attente. Dès que l'imprimante redevient disponible, l'impression se déclenche automatiquement. Un reçu de secours au format A5 peut être imprimé sur l'imprimante de bureau en attendant.

### 3.2.3 La résistance aux coupures de courant

| Situation | Comportement du logiciel |
|---|---|
| Coupure pendant la saisie d'un formulaire | La saisie en cours est restaurée à l'identique au redémarrage |
| Coupure pendant la validation d'un encaissement | L'écriture existe entièrement, ou n'existe pas du tout. Jamais d'état intermédiaire |
| Coupure pendant le calcul des bulletins d'une classe | Le calcul reprend là où il s'était arrêté |
| Coupure pendant une sauvegarde | La sauvegarde précédente reste intacte et exploitable |

> [ATTENTION] **Point de vigilance matériel.** Ces garanties logicielles ne dispensent pas d'un onduleur. Un onduleur de 650 VA au minimum est **indispensable** sur le poste principal : il protège l'ordinateur et l'imprimante contre les surtensions au retour du courant, qui sont la première cause de panne matérielle en zone rurale. Cet équipement figure dans les prérequis à la charge de l'établissement, au chapitre 10.

## 3.3 La collecte des notes auprès des enseignants : le dispositif tri-mode

### 3.3.1 Le problème à résoudre

L'établissement ne dispose d'aucun réseau permettant aux enseignants de saisir leurs notes depuis leur poste. Plutôt que d'imposer un mode unique qui ne conviendrait pas à tous, la solution en propose **trois, utilisables simultanément**. Chaque enseignant utilise celui qui correspond à sa situation, et l'administration n'a rien à changer à son organisation.

### 3.3.2 Tableau comparatif des trois modes

| Critère | **Mode A — Clé USB** | **Mode B — Point d'accès du PC** | **Mode C — Poste dédié** |
|---|---|---|---|
| Principe | L'administration exporte une feuille de notes pré-remplie sur clé USB. L'enseignant la remplit chez lui sur son ordinateur. Il rapporte la clé | Le poste principal diffuse un réseau sans fil local. L'enseignant s'y connecte avec son téléphone et saisit directement dans son navigateur | L'enseignant vient saisir ses notes sur un ordinateur installé en salle des professeurs |
| Routeur nécessaire | Non | **Non** — le PC diffuse lui-même le réseau | Non |
| Internet nécessaire | Non | Non | Non |
| Équipement requis de l'enseignant | Un ordinateur personnel avec Excel ou équivalent | Un téléphone Android récent | Aucun |
| Lieu de la saisie | Domicile de l'enseignant | Dans l'enceinte de l'établissement, à portée du signal | Salle des professeurs |
| Délai de restitution | Plusieurs jours | Immédiat | Immédiat |
| Nombre d'enseignants simultanés | Illimité | Jusqu'à 15 appareils connectés en même temps | Un seul à la fois |
| Contrôle des notes hors barème | À l'import, avec rapport détaillé | À la saisie, refus immédiat | À la saisie, refus immédiat |
| Risque de perte de la clé | Existant — atténué par le bordereau de remise | Sans objet | Sans objet |
| **Profil d'enseignant visé** | Enseignant équipé, à l'aise avec Excel | Enseignant équipé d'un smartphone | Enseignant non équipé, ou saisie de dernière minute |

> [REGLE] **RG-006 — Règles de contrôle identiques dans les trois modes.** Quel que soit le mode utilisé, les mêmes vérifications s'appliquent : la note doit être comprise entre zéro et le barème, l'élève doit appartenir à la classe, la séquence ne doit pas être verrouillée. Une note refusée dans un mode l'est dans les trois. Il n'existe aucun mode « plus permissif » qu'un autre.

### 3.3.3 Sécurité du Mode A : la protection contre les altérations

La circulation de feuilles de notes sur clé USB soulève une question légitime de confiance. Trois protections y répondent.

> [REGLE] **RG-007 — Scellement des feuilles de notes.** Chaque feuille exportée porte un sceau électronique invisible qui identifie la classe, la matière, la séquence et l'enseignant destinataire. Une feuille dont les colonnes d'identification des élèves auraient été modifiées, ou qui aurait été fabriquée en dehors du logiciel, est **intégralement refusée à l'import**, avec indication du motif.

> [REGLE] **RG-008 — Protection contre la double saisie.** Une feuille déjà importée ne peut pas l'être une seconde fois. Toute tentative est détectée et signalée, ce qui interdit l'écrasement accidentel de notes déjà enregistrées.

> [REGLE] **RG-009 — Rapport de contrôle avant intégration.** Aucune note n'entre dans la base sans qu'un rapport ait été affiché à l'agent : nombre de notes lues, notes hors barème isolées, élèves non notés, anomalies détectées. L'intégration ne se fait qu'après validation explicite de ce rapport, et elle est **totale ou nulle** : jamais partielle.

### 3.3.4 Précisions sur le Mode B

Le point d'accès est diffusé par le poste principal lui-même, au moyen de la fonction de partage de connexion intégrée à Windows. **Aucun routeur, aucun câble et aucun abonnement supplémentaire ne sont nécessaires.**

> [ATTENTION] **Portée du signal.** La portée utile du point d'accès diffusé par un ordinateur portable est de l'ordre de 15 à 25 mètres en intérieur, selon l'épaisseur des murs. Les enseignants doivent donc se trouver dans le bâtiment administratif ou à proximité immédiate. Ce mode ne permet pas une saisie depuis le domicile.

> [REGLE] **RG-010 — Cloisonnement du Mode B.** Un enseignant connecté au point d'accès n'accède **strictement qu'aux classes et aux matières qui lui sont affectées**, et uniquement à la saisie des notes et des présences. Il ne voit ni la caisse, ni les dossiers élèves, ni les autres classes, ni les salaires. Le point d'accès est désactivé automatiquement en dehors des plages horaires définies par la direction.

## 3.4 Les portails mobiles

Deux portails distincts sont accessibles depuis un téléphone, à travers un simple navigateur Internet. Il n'y a **aucune application à télécharger** : on ouvre une adresse, et l'on peut placer un raccourci sur l'écran d'accueil du téléphone.

### 3.4.1 Le tableau de bord du promoteur

Destiné au promoteur et au principal, il donne une vision synthétique de l'établissement, où que l'on se trouve.

| Information affichée | Détail |
|---|---|
| Encaissements du jour | Montant total, nombre de reçus, répartition espèces / mobile money |
| Situation de trésorerie | Solde de caisse, entrées et sorties de la période |
| Impayés | Montant total, répartition par classe, liste des situations les plus anciennes |
| Effectifs | Élèves inscrits par classe et par niveau, évolution depuis la rentrée |
| Heures d'enseignement | Volume d'heures dispensées par enseignant sur le mois |
| Validation à distance | Approbation des états de paie et des demandes de remise |
| Alertes | Anomalies signalées par le logiciel nécessitant une attention |

> [ATTENTION] **Fraîcheur des informations.** Les chiffres affichés sur le tableau de bord datent de la **dernière synchronisation réussie**. Si le poste principal n'a pas eu de connexion depuis trois jours, le tableau de bord affiche les données d'il y a trois jours — et il l'indique clairement en haut de l'écran. La donnée qui fait foi est toujours celle du poste principal.

### 3.4.2 L'espace des parents

| Fonction | Détail |
|---|---|
| Solde de scolarité | Montant dû, montant versé, reste à payer, prochaine échéance |
| Historique des versements | Liste des reçus avec dates et montants, téléchargeables |
| Bulletins | Consultation et téléchargement du bulletin officiel en PDF, portant un QR Code |
| Assiduité | Absences et retards de l'enfant sur la période |
| Informations de l'établissement | Communiqués publiés par la direction |

> [REGLE] **RG-011 — Cloisonnement strict de l'espace parents.** Un parent connecté ne voit **que ses propres enfants**. Il n'accède à aucune information concernant un autre élève, ni au rang des autres, ni à aucune donnée de l'établissement. Il n'a aucun droit de modification : l'espace parents est en lecture seule.

> [DECISION] **Décision D2 attendue.** La direction souhaite-t-elle que le **rang de l'élève dans sa classe** soit visible par les parents dans l'espace en ligne ? Certains établissements préfèrent le réserver au bulletin papier remis en main propre.

### 3.4.3 Le QR Code de vérification des bulletins

Chaque bulletin officiel porte un QR Code imprimé. En le scannant avec un téléphone, on obtient la confirmation que le document est authentique et qu'il n'a pas été retouché : nom de l'élève, classe, moyenne générale, rang et date d'édition s'affichent tels qu'ils figurent dans la base de l'établissement.

Cette fonction répond à un besoin réel : elle permet à un établissement d'accueil, à un employeur ou à une administration de vérifier un bulletin présenté par une famille, et elle rend **inopérante toute falsification** d'un bulletin retouché après impression.

> **Vérification possible hors ligne.** La vérification fonctionne également sans Internet, au moyen d'une signature électronique contenue dans le QR Code lui-même et contrôlable par le poste principal de l'établissement.

## 3.5 Les alertes par SMS et WhatsApp

Lorsque le poste principal obtient une connexion, il expédie les messages qui se sont accumulés depuis la dernière synchronisation.

| Message | Déclencheur | Destinataire |
|---|---|---|
| Confirmation de versement | Encaissement enregistré | Le parent payeur |
| Avis d'absence | Absence non justifiée constatée dans la journée | Le tuteur principal |
| Bulletin disponible | Publication des bulletins d'une classe | Tous les tuteurs de la classe |
| Rappel d'échéance | Échéance de pension arrivant à terme | Le tuteur principal |
| Convocation | Convocation émise par la direction | Le tuteur concerné |
| Communiqué | Information générale décidée par la direction | Sélection de destinataires |

> [REGLE] **RG-012 — Aucun message en double.** Chaque message porte une identification unique. Même si une synchronisation est interrompue puis reprise, un parent ne reçoit jamais deux fois le même message.

> [REGLE] **RG-013 — Maîtrise de la dépense.** Un plafond mensuel de dépense en messages est fixé par la direction. À l'approche du plafond, seuls les messages jugés prioritaires — les reçus d'encaissement — continuent de partir, et la direction est prévenue. Le logiciel n'engage jamais de dépense au-delà du plafond fixé.

> [REGLE] **RG-014 — Heures de silence.** Aucun message n'est expédié entre 21 heures et 6 heures du matin. Les messages produits durant cette plage sont mis en attente et partent le lendemain matin.

> [DECISION] **Décision D3 attendue.** Quel plafond mensuel de dépense en SMS la direction retient-elle ? Un ordre de grandeur de 25 000 FCFA par mois est proposé par défaut, à ajuster selon les effectifs et la politique de communication souhaitée.

<!-- PAGE -->

# 4. Qui a le droit de faire quoi

## 4.1 Le principe retenu

Chaque personne dispose de son propre identifiant et de son propre mot de passe. Les comptes partagés sont proscrits : c'est la condition pour que la trace des opérations désigne une personne réelle, ce qui protège autant l'établissement que les agents eux-mêmes.

Les droits sont attribués par **fonction** et non individuellement. Onze profils sont livrés, prêts à l'emploi. La direction peut les ajuster à tout moment.

## 4.2 Tableau synthétique des droits

Légende : **C** = créer · **L** = consulter · **M** = modifier · **V** = valider · **X** = imprimer et exporter · **—** = aucun accès

| Domaine | Promoteur | Principal | Censeur | Surv. général | Économe | Secrétaire | Enseignant | Parent |
|---|---|---|---|---|---|---|---|---|
| Paramétrage de l'établissement | L V | C L M V | L | — | L | — | — | — |
| Grille des frais de scolarité | C L M V | L V | — | — | L | L | — | — |
| Dossiers et inscriptions des élèves | L X | C L M X | L | L | L | **C L M X** | L (sa classe) | L (son enfant) |
| Répartition dans les classes | L V | C L M V | C L M | L | — | C L M | — | — |
| Dotation des tenues | L V X | C L M V X | — | L | C L M X | C L X | — | L (son enfant) |
| **Encaissement et reçus** | L X | L X | — | — | **C L X** | C L X | — | L (son enfant) |
| **Contre-passation d'une écriture** | **V** | **V** | — | — | C (demande) | — | — | — |
| **Remise ou exonération de frais** | **C V** | C V | — | — | C (demande) | — | — | — |
| Arrêté de caisse quotidien | L X | L V X | — | — | **C L X** | — | — | — |
| **Saisie des notes** | — | L | L M X | — | — | — | **C L M** (ses classes) | — |
| **Verrouillage et déverrouillage des notes** | L | V | **C V** | — | — | — | — | — |
| Calcul et édition des bulletins | L X | L V X | **C L X** | L | — | X | L (sa classe) | L X (son enfant) |
| Discipline et sanctions | L X | C L M V X | L | **C L M X** | — | L | C (signalement) | L (son enfant) |
| Absences et retards | L X | L X | L | **C L M X** | — | C L | **C** (son cours) | L (son enfant) |
| Quotas horaires et émargement | L V X | L V X | **C L M V X** | L | L | — | C L (le sien) | — |
| Calcul de la paie | L X | L X | — | — | **C L X** | — | L (la sienne) | — |
| **Validation du cycle de paie** | **V** | V | — | — | — | — | — | — |
| Tableau de bord de pilotage | **L X** | L X | L X | L | L X | — | — | — |
| Comptes utilisateurs | L V | **C L M V** | — | — | — | — | — | — |
| Journal des opérations | **L X** | L X | L | L | L (le sien) | L (le sien) | L (le sien) | — |

## 4.3 Les règles de séparation des tâches

Certaines combinaisons de droits créeraient un risque de fraude ou d'erreur non détectable. Le logiciel les interdit **techniquement**, quelle que soit la volonté de l'utilisateur, y compris celle du promoteur.

> [REGLE] **RG-015 — Celui qui encaisse ne valide pas l'annulation.** L'agent qui a enregistré un encaissement ne peut pas valider seul son annulation. La contre-passation exige l'intervention d'une seconde personne habilitée.

> [REGLE] **RG-016 — Celui qui calcule la paie ne la valide pas.** L'économe prépare et calcule le cycle de paie. Seul le promoteur ou le principal peut le valider et le rendre définitif.

> [REGLE] **RG-017 — Celui qui saisit une note ne la déverrouille pas.** Une fois une séquence verrouillée, seul le censeur ou le principal peut autoriser une modification, laquelle est journalisée avec son motif.

> [REGLE] **RG-018 — Celui qui accorde une remise ne l'encaisse pas.** Une remise ou une exonération de frais est décidée par le promoteur ou le principal, jamais par l'agent de caisse.

> [ATTENTION] **Une contrainte assumée.** Ces règles impliquent que **deux personnes différentes** soient présentes pour certaines opérations : annuler un reçu, valider une paie, accorder une exonération. C'est une gêne réelle dans un petit établissement, et c'est délibéré : c'est précisément ce qui rend la fraude interne difficile et protège les agents honnêtes de tout soupçon. Le logiciel prévoit une **délégation temporaire et datée** pour les périodes d'absence, elle-même tracée.

<!-- PAGE -->

# 5. Description détaillée des modules

Les cinq modules qui suivent constituent le cœur métier du logiciel. Chacun est présenté selon la même trame : l'objectif poursuivi, le déroulement concret du travail quotidien, les règles de gestion applicables, et les documents produits.

## 5.1 Module 1 — Inscriptions, scolarité et dotation des tenues

### 5.1.1 Objectif

Constituer et tenir à jour le dossier de chaque élève, de la préinscription jusqu'à son départ de l'établissement, et suivre la campagne de dotation des tenues offertes.

### 5.1.2 Le déroulement d'une inscription

| Étape | Ce que fait l'agent | Ce que fait le logiciel |
|---|---|---|
| 1. Identification | Saisit le nom, les prénoms, la date et le lieu de naissance | Recherche immédiatement si un dossier semblable existe déjà et alerte en cas de doublon probable |
| 2. Dossier | Renseigne l'état civil, l'établissement d'origine, le statut (nouveau, redoublant, ancien) | Attribue un **matricule unique et définitif** |
| 3. Tuteurs | Saisit les coordonnées du ou des tuteurs | Vérifie le format des numéros de téléphone ; exige au moins un numéro joignable |
| 4. Affectation | Choisit le niveau, la section et la classe | Affiche l'effectif actuel de la classe à titre indicatif, sans jamais bloquer |
| 5. Frais | Consulte les frais dus | Calcule automatiquement le montant total et l'échéancier selon la grille en vigueur |
| 6. Versement | Enregistre le premier versement | Imprime le reçu et met à jour le solde |
| 7. Édition | — | Imprime la fiche d'inscription et, si la direction le souhaite, la carte scolaire |

> [REGLE] **RG-101 — Matricule unique et définitif.** Chaque élève reçoit à sa première inscription un matricule au format `CPBN-AA-NNNN`, où `AA` désigne l'année d'entrée. Ce matricule est **attribué une seule fois et ne change jamais**, y compris en cas de redoublement, de changement de classe ou de réinscription après interruption. Il est la clé de tout le suivi pluriannuel de l'élève.

> [REGLE] **RG-102 — Distinction entre l'élève et son inscription.** Le dossier de l'élève est permanent ; son inscription est annuelle. Un élève possède donc un dossier unique et autant d'inscriptions que d'années passées dans l'établissement. C'est ce qui permet de consulter le parcours complet d'un élève sur plusieurs années.

> [REGLE] **RG-103 — Détection des doublons.** Avant toute création, le logiciel recherche les dossiers présentant des similitudes de nom, de prénom et de date de naissance, y compris en présence de fautes d'orthographe. Il signale le risque mais **laisse l'agent décider** s'il s'agit réellement du même élève.

> [REGLE] **RG-104 — Mutation de classe sans perte.** Le transfert d'un élève d'une classe à une autre en cours d'année conserve l'intégralité de ses notes, de ses versements et de son dossier disciplinaire. La date et le motif de la mutation sont enregistrés, et le bulletin mentionne le parcours de l'élève dans l'année.

> [REGLE] **RG-105 — Réinscription en masse.** À la rentrée suivante, la direction peut réinscrire une classe entière en une seule opération : le logiciel propose la promotion de chaque élève vers le niveau supérieur, permet de marquer individuellement les redoublants et les départs, et crée les inscriptions et les échéanciers correspondants.

### 5.1.3 La dotation des tenues offertes

L'établissement offre une tenue aux **cinquante premiers élèves dont le dossier est complet**. Cette mesure, simple dans son principe, exige des règles précises pour rester incontestable vis-à-vis des familles.

> [REGLE] **RG-110 — Attribution du rang de dotation.** Le rang est attribué **automatiquement et définitivement** à l'instant précis où le dossier de l'élève devient complet au sens défini par la direction. Le rang ne peut être ni saisi manuellement, ni modifié, ni échangé entre élèves. L'horodatage et l'agent à l'origine de l'opération sont enregistrés.

> [REGLE] **RG-111 — Rang unique et sans conflit.** Même si deux agents enregistrent simultanément deux dossiers sur deux postes différents, le logiciel garantit qu'un même rang ne peut jamais être attribué à deux élèves.

> [REGLE] **RG-112 — Liste d'attente automatique.** Au-delà du cinquantième, les élèves qui complètent leur dossier sont inscrits sur une liste d'attente ordonnée. Si un bénéficiaire quitte l'établissement avant la remise de sa tenue, le premier de la liste d'attente est promu automatiquement, et la direction en est informée.

> [REGLE] **RG-113 — Remise contre bon signé.** La remise physique de la tenue est enregistrée séparément de l'attribution du droit, avec la taille remise et la signature du tuteur sur un bon de dotation imprimé en double exemplaire. Le logiciel distingue donc en permanence trois populations : les élèves ayant droit, ceux ayant effectivement reçu, et ceux en attente de remise.

> [DECISION] **Décision D4 attendue — définition du « dossier complet ».** C'est le point le plus sensible de ce module, car il détermine qui reçoit une tenue. Trois définitions sont possibles :
>
> **(a)** la totalité des frais annuels est versée ;
> **(b)** la première tranche de pension et les frais d'APEE sont intégralement versés ;
> **(c)** les pièces administratives sont réunies et un premier versement d'un montant fixé par la direction est effectué.
>
> La définition retenue sera inscrite dans le paramétrage et **affichée sur le bon de dotation**, ce qui permettra à l'établissement de la justifier sans discussion possible auprès des familles. Une réponse écrite de la direction est nécessaire avant le démarrage du développement de ce module.

### 5.1.4 Documents produits par ce module

Fiche d'inscription · carte scolaire · liste de classe avec ou sans photographies · liste alphabétique par niveau · état des dossiers incomplets · certificat de scolarité · certificat de transfert · attestation de scolarité et de notes · état des effectifs par classe, par sexe et par statut · bon de dotation · état d'avancement de la campagne de dotation · liste d'attente de dotation.

<!-- PAGE -->

## 5.2 Module 2 — Caisse, facturation et suivi des impayés

### 5.2.1 Objectif

Enregistrer et tracer l'intégralité des mouvements financiers de l'établissement, délivrer un reçu incontestable à chaque versement, et donner à tout moment une vision exacte des sommes dues et des sommes encaissées.

> **C'est le module le plus sensible du logiciel.** Il touche à l'argent de l'établissement et à la confiance des familles. Son architecture a donc été conçue selon une exigence unique : **rendre techniquement impossible la disparition d'un encaissement**, y compris par un utilisateur mal intentionné disposant de tous les droits.

### 5.2.2 La structure des frais

| Nature du frais | Caractéristique | Exemple d'usage |
|---|---|---|
| Frais d'inscription | Exigible en une fois à l'inscription | Nouveaux élèves et réinscriptions |
| Pension | Fractionnable en plusieurs tranches avec échéances | Tranche 1, tranche 2, tranche 3 |
| Contribution APEE | Exigible selon le calendrier fixé par l'association | Cotisation annuelle |
| Frais annexes | Ponctuels, activables librement par la direction | Frais d'examen blanc, sortie pédagogique, tenue supplémentaire, duplicata de bulletin |

> [REGLE] **RG-201 — Grille de frais versionnée.** Les montants sont enregistrés avec une date d'effet. Une modification de tarif en cours d'année **n'altère jamais** les échéanciers déjà établis ni les reçus déjà imprimés. Chaque élève reste régi par la grille en vigueur au jour de son inscription, ce qui garantit qu'un document ancien pourra toujours être réimprimé à l'identique.

> [REGLE] **RG-202 — Montants en francs entiers.** Tous les montants sont manipulés en nombres entiers de francs CFA. Le logiciel n'utilise aucune valeur décimale, ce qui exclut toute erreur d'arrondi, même après des milliers d'opérations.

### 5.2.3 L'encaissement au quotidien

| Étape | Durée | Détail |
|---|---|---|
| Recherche de l'élève | 2 à 3 secondes | Par matricule, par nom, ou par les premières lettres du nom |
| Affichage de la situation | Immédiat | Total dû, déjà versé, reste à payer, prochaine échéance, historique |
| Saisie du montant | 3 à 5 secondes | Le logiciel propose par défaut le montant de la prochaine échéance |
| Imputation | Automatique | Le versement s'impute selon l'ordre de priorité fixé par la direction |
| Validation | 1 seconde | Écriture enregistrée de manière définitive |
| Impression | 3 à 5 secondes | Reçu thermique imprimé sans aucune fenêtre intermédiaire |

> [REGLE] **RG-203 — Imputation automatique et modifiable.** Un versement s'impute automatiquement sur les postes de frais selon l'ordre de priorité défini par la direction — par exemple : inscription, puis APEE, puis pension par ordre d'échéance. L'agent peut modifier cette imputation au cas par cas, et la modification est tracée. Le détail de l'imputation figure sur le reçu, ce qui évite toute contestation ultérieure sur l'affectation d'un versement.

> [REGLE] **RG-204 — Versement partiel toujours accepté.** Le logiciel accepte n'importe quel montant, si petit soit-il. Il n'impose jamais de verser une tranche entière. C'est une nécessité dans le contexte de l'établissement, où les familles règlent fréquemment par apports successifs.

> [REGLE] **RG-205 — Numérotation séquentielle sans trou.** Les reçus sont numérotés dans une série strictement continue. **Il ne peut exister aucun trou dans la numérotation.** Si un numéro manquait, le logiciel le détecterait au démarrage suivant et alerterait la direction. Cette règle est ce qui rend un détournement par destruction de reçu immédiatement visible.

> [REGLE] **RG-206 — Chaînage des écritures.** Chaque écriture porte une empreinte électronique calculée à partir de son contenu et de celle de l'écriture précédente, à la manière des maillons d'une chaîne. Modifier une écriture ancienne romprait la chaîne, et la rupture serait détectée automatiquement. Le logiciel vérifie l'intégrité de la chaîne à chaque démarrage et produit chaque soir un sceau d'intégrité journalier.

### 5.2.4 La correction d'une erreur

> [REGLE] **RG-207 — Suppression impossible, contre-passation obligatoire.** Aucune écriture ne peut être supprimée ni modifiée. Une erreur se corrige par une écriture inverse — la contre-passation — qui porte obligatoirement un **motif écrit** et la **validation d'une seconde personne** habilitée. Les deux écritures restent visibles dans le journal et sur le relevé de l'élève.

> [REGLE] **RG-208 — Reçu d'annulation.** Toute contre-passation donne lieu à l'impression d'un reçu d'annulation clairement identifié comme tel, remis au parent si le reçu initial lui avait déjà été délivré.

> [REGLE] **RG-209 — Réimpression tracée.** Un reçu peut être réimprimé autant de fois que nécessaire. Toute réimpression porte la mention « DUPLICATA » et le nombre d'exemplaires déjà émis, et elle est enregistrée dans le journal des opérations. Un duplicata ne peut jamais être confondu avec un original.

### 5.2.5 L'arrêté de caisse quotidien

En fin de journée, l'économe procède à l'arrêté de caisse : le logiciel affiche le solde théorique, l'agent saisit le comptage physique des espèces, et l'écart éventuel doit être justifié par écrit.

> [REGLE] **RG-210 — Écart justifié obligatoirement.** Tout écart entre le solde théorique et le comptage physique, même d'un franc, doit être motivé avant que l'arrêté ne puisse être clôturé. L'état d'arrêté est imprimé, signé par l'économe et visé par le principal. Une caisse non arrêtée depuis plus de vingt-quatre heures fait l'objet d'un rappel automatique.

> [REGLE] **RG-211 — Sorties de caisse encadrées.** Les décaissements sont enregistrés avec leur catégorie, leur bénéficiaire et leur justificatif. Au-delà d'un montant fixé par la direction, une validation préalable est exigée. Le solde de caisse ne peut jamais devenir négatif sans une alerte explicite.

### 5.2.6 Le suivi des impayés

Le logiciel produit à tout instant, sans délai de traitement, l'état des sommes restant dues, avec plusieurs niveaux de lecture : par classe, par ancienneté de la dette, par tuteur — ce qui permet de regrouper les enfants d'une même famille — et par tranche de montant.

> [REGLE] **RG-212 — Relances graduées.** Le logiciel propose une relance progressive : rappel courtois, puis relance écrite, puis convocation du tuteur. Chaque relance émise est enregistrée, ce qui permet de savoir exactement ce qui a déjà été entrepris auprès d'une famille et évite les démarches redondantes ou contradictoires.

> [DECISION] **Décision D5 attendue.** Le logiciel doit-il **empêcher la composition** ou la remise du bulletin d'un élève dont le solde n'est pas apuré ? Conformément au Principe 4, la recommandation de la maîtrise d'œuvre est de **signaler sans bloquer** : le logiciel affiche un avertissement visible et exige une confirmation de la direction, mais n'interdit pas. La direction peut toutefois retenir une règle plus stricte. Sa décision doit être écrite ici.

### 5.2.7 Documents produits par ce module

Reçu thermique 80 mm · reçu de secours au format A5 · reçu d'annulation · échéancier individuel · engagement de paiement · état des impayés par classe et par ancienneté · lettre de relance et convocation · bilan de caisse quotidien · arrêté de caisse · état des remises par motif · journal de caisse par période · état des recettes par poste de frais · certificat de non-redevance · bordereau de transfert au coffre ou à la banque.

<!-- PAGE -->

## 5.3 Module 3 — Évaluation pédagogique et bulletins MINESEC

### 5.3.1 Objectif

Collecter les notes, calculer sans erreur les moyennes, les rangs et les mentions, et produire des bulletins conformes aux exigences du MINESEC, dans un délai réduit de plusieurs semaines à quelques heures.

### 5.3.2 L'organisation de l'année

| Élément | Organisation retenue |
|---|---|
| Séquences | 6 séquences d'évaluation dans l'année |
| Trimestres | 3 trimestres, regroupant chacun 2 séquences |
| Évaluations par séquence et par matière | Interrogations, devoirs et évaluation séquentielle, avec des poids définis par la direction |
| Barème | Sur 20 par défaut, modifiable matière par matière |
| Coefficients | Définis par matière et par niveau |
| Approche | Approche Par les Compétences, avec regroupement des matières par domaine |

### 5.3.3 Les règles de calcul

Les formules employées sont établies une fois pour toutes, vérifiées par le censeur lors de la recette, puis appliquées de manière identique à tous les élèves. Elles figurent en annexe B avec des exemples chiffrés complets que le censeur pourra recalculer à la main.

> [REGLE] **RG-301 — Bornage des notes.** Une note doit être comprise entre zéro et le barème de l'évaluation. Toute valeur hors de ces bornes est refusée à la saisie dans les trois modes de collecte, sans exception ni possibilité de forçage.

> [REGLE] **RG-302 — Moyenne de matière.** La moyenne d'une matière est la moyenne des évaluations de la séquence, pondérée par leur poids respectif. Une matière non évaluée durant la séquence est **exclue du calcul** et signalée comme telle sur le bulletin : elle ne compte pas comme un zéro.

> [REGLE] **RG-303 — Moyenne générale.** La moyenne générale est la somme des moyennes de matière multipliées par leur coefficient, divisée par la somme des coefficients effectivement retenus. Le résultat est arrondi au centième.

> [REGLE] **RG-304 — Traitement des absences aux évaluations.** Une absence non justifiée compte pour zéro. Une absence justifiée neutralise l'évaluation, qui est alors exclue du calcul. Ce comportement est paramétrable par la direction et s'applique uniformément à tous les élèves.

> [REGLE] **RG-305 — Rang et ex æquo.** Le rang est calculé sur la moyenne générale. Les élèves à égalité partagent le même rang, et le rang suivant est décalé du nombre d'ex æquo. Ainsi, trois élèves deuxièmes sont tous mentionnés « 2ᵉ ex æquo » et l'élève suivant est classé cinquième.

> [REGLE] **RG-306 — Élèves non classés.** Un élève ne disposant d'aucune note dans la séquence est porté « NON CLASSÉ » et **n'entre pas** dans le calcul des rangs ni dans les moyennes de classe, afin de ne pas fausser les statistiques de la classe.

> [REGLE] **RG-307 — Mentions.** Les mentions sont attribuées selon un barème défini par la direction et modifiable. Le barème par défaut proposé est le suivant : Excellent à partir de 18, Très Bien à partir de 16, Bien à partir de 14, Assez Bien à partir de 12, Passable à partir de 10, Insuffisant en deçà.

### 5.3.4 Le verrouillage des notes

> [REGLE] **RG-310 — Verrouillage par le censeur.** À l'issue de la période de saisie, le censeur verrouille la séquence. Les notes ne sont alors plus modifiables par les enseignants. Le verrouillage n'est possible que si le logiciel dispose d'un état de complétude des saisies, qui signale les matières et les classes manquantes.

> [REGLE] **RG-311 — Déverrouillage exceptionnel et tracé.** Une correction après verrouillage reste possible, mais uniquement par le censeur ou le principal, avec un **motif écrit obligatoire**. Toute modification entraîne le recalcul automatique en cascade des moyennes, des rangs et des bulletins concernés. L'ensemble de ces interventions figure dans un état consultable par la direction, ce qui permet de constater qu'aucune note n'a été modifiée en dehors de la procédure régulière.

### 5.3.5 Le bulletin

Le bulletin est imprimé sur papier A4, en qualité vectorielle — c'est-à-dire parfaitement nette, sans effet de pixellisation, quel que soit le niveau de zoom ou la qualité de l'imprimante.

| Élément du bulletin | Contenu |
|---|---|
| En-tête | République du Cameroun, MINESEC, identification de l'établissement, devise, année scolaire, séquence ou trimestre |
| Identification de l'élève | Nom, prénoms, matricule, date de naissance, sexe, classe, effectif de la classe, statut |
| Corps du bulletin | Par matière : notes, moyenne, coefficient, moyenne pondérée, rang dans la matière, moyenne de la classe, appréciation de l'enseignant |
| Regroupement APC | Sous-totaux par domaine de compétences |
| Synthèse | Total des points, moyenne générale, rang, moyenne de la classe, plus forte et plus faible moyenne, mention |
| Assiduité et discipline | Heures d'absence justifiées et non justifiées, retards, sanctions de la période |
| Appréciations | Appréciation du professeur titulaire et décision du conseil de classe |
| Authentification | QR Code de vérification, numéro de vérification, date d'édition, visa du principal |

> [REGLE] **RG-312 — Bilinguisme du bulletin.** Le bulletin des classes de la section bilingue comporte les intitulés dans les deux langues. La maquette exacte est validée par la direction avant le développement.

> [REGLE] **RG-313 — Archivage et réédition à l'identique.** Chaque bulletin édité est archivé avec son empreinte électronique. Une réédition ultérieure produit un document **strictement identique** à l'original, même si des notes ont été modifiées depuis. Une réédition portant des données différentes de l'original serait signalée comme telle.

> [DECISION] **Décision D6 attendue.** La direction doit transmettre à la maîtrise d'œuvre **un exemplaire papier d'un bulletin réel** de l'établissement, afin que la maquette informatique en reproduise fidèlement la présentation, l'en-tête et les mentions officielles. Sans ce modèle, le développement de ce module ne peut pas démarrer.

### 5.3.6 Documents produits par ce module

Bulletin séquentiel, trimestriel et annuel · relevé de notes · fiche de notes vierge pour saisie papier · liste de classe avec moyennes · palmarès de classe et de niveau · tableau d'honneur · procès-verbal de conseil de classe · récépissé de saisie remis à l'enseignant · rapport d'anomalies de notes · état de complétude des saisies · statistiques par matière et par classe · répartition des moyennes par tranche · fiche de suivi individuel pluriannuel · liste des candidats au BEPC.

<!-- PAGE -->

## 5.4 Module 4 — Quotas horaires et paie du personnel

### 5.4.1 Objectif

Décompter avec exactitude les heures réellement dispensées par chaque enseignant, calculer la paie mensuelle des titulaires comme des vacataires, et produire les fiches de paie et les livres de paie.

> **L'enjeu principal de ce module est la fin des contestations.** Le décompte des heures des vacataires est aujourd'hui la première source de désaccord entre l'administration et les enseignants. Le dispositif retenu repose sur un principe simple : **l'enseignant déclare, le censeur vise, et les deux parties signent un récapitulatif mensuel** avant tout paiement.

### 5.4.2 Les deux catégories de personnel

| Critère | Personnel titulaire | Personnel vacataire |
|---|---|---|
| Base de rémunération | Salaire mensuel fixe | Nombre d'heures réellement dispensées × taux horaire |
| Variables du mois | Primes, indemnités, retenues pour absence | Heures visées par le censeur |
| Impact d'une séance non assurée | Selon le régime des absences défini par la direction | L'heure n'est pas due |
| Justificatif du paiement | Contrat de travail | Récapitulatif mensuel d'heures contresigné |

### 5.4.3 Le décompte des heures

| Étape | Acteur | Moyen |
|---|---|---|
| 1. Planification | Censeur | Les séances sont issues de l'emploi du temps |
| 2. Déclaration | Enseignant | Feuille d'émargement hebdomadaire, saisie au Mode A, B ou C |
| 3. Contrôle | Censeur | Vérification et visa, séance par séance |
| 4. Récapitulatif | Logiciel | Édition d'un récapitulatif mensuel par agent |
| 5. Contradictoire | Enseignant et censeur | Signature conjointe du récapitulatif |
| 6. Paie | Économe | Les heures visées et signées alimentent le calcul |

> [REGLE] **RG-401 — Seules les heures visées sont payées.** Une heure déclarée par un enseignant mais non visée par le censeur **n'entre pas** dans le calcul de la paie. Le récapitulatif mensuel, signé des deux parties, constitue la pièce justificative du paiement et est archivé.

> [REGLE] **RG-402 — Le cahier de textes justifie l'heure.** Toute séance déclarée comme assurée doit être accompagnée du contenu de la leçon dispensée. Cette exigence sert un double objectif : elle justifie le paiement et elle alimente le suivi de la couverture du programme.

> [REGLE] **RG-403 — Détection automatique des anomalies.** Le logiciel signale au censeur les déclarations improbables : chevauchement de deux séances pour un même enseignant, séance déclarée un jour férié, volume hebdomadaire manifestement excessif, séance déclarée pour une classe en examen, écart important entre l'horaire prévu et l'horaire déclaré. Ces signalements sont une aide au contrôle, non une accusation : le censeur reste seul juge.

### 5.4.4 Le calcul de la paie

> [REGLE] **RG-410 — Aucun taux codé en dur.** Tous les éléments de calcul — taux de cotisations sociales, barème de l'impôt sur le revenu, plafonds, taux horaires, primes — sont enregistrés comme des paramètres datés. Une évolution de la réglementation se traduit par une modification de paramétrage, **sans intervention sur le logiciel**, et n'altère jamais les bulletins de paie déjà émis.

> [REGLE] **RG-411 — Séparation du calcul et de la validation.** L'économe calcule et vérifie le cycle de paie. Seul le promoteur ou le principal peut le valider. Une fois validé, le cycle devient **définitif et immuable** : une correction ultérieure passe par un cycle rectificatif, jamais par une modification du cycle initial.

> [REGLE] **RG-412 — Validation à distance.** Le promoteur peut consulter et valider le cycle de paie depuis son téléphone, à travers le tableau de bord, sans avoir à se déplacer. Le détail par agent reste consultable avant validation.

> [ATTENTION] **Avertissement important sur les paramètres sociaux et fiscaux.** Le logiciel est livré avec un jeu de paramètres correspondant à la réglementation camerounaise en vigueur : cotisations sociales, barème de l'impôt sur le revenu des personnes physiques, contributions additionnelles. Ces valeurs sont fournies **à titre de configuration initiale** et ne constituent pas un conseil fiscal.
>
> Elles **doivent impérativement être vérifiées et contresignées par le comptable de l'établissement** avant la première paie réelle. La maîtrise d'œuvre garantit l'exactitude du moteur de calcul et sa conformité aux formules paramétrées ; elle ne peut garantir l'exactitude des taux eux-mêmes, qui relèvent de la responsabilité du conseil comptable de l'établissement et sont susceptibles d'évoluer.

### 5.4.5 Documents produits par ce module

Fiche de paie · livre de paie mensuel et annuel · état des cotisations sociales · état de l'impôt retenu à la source · récapitulatif mensuel d'heures par agent · feuille d'émargement hebdomadaire · état des heures par matière et par classe · état de couverture du programme · contrat de travail · attestation et certificat de travail · état de paiement des salaires · échéancier d'avance ou de prêt.

<!-- PAGE -->

## 5.5 Module 5 — Discipline et assiduité

### 5.5.1 Objectif

Enregistrer les absences, les retards et les faits disciplinaires, prévenir les familles le jour même, et alimenter automatiquement la rubrique correspondante du bulletin.

### 5.5.2 L'appel et le suivi des absences

| Mode de saisie | Utilisateur | Contexte |
|---|---|---|
| Appel en classe | Enseignant | Depuis son téléphone connecté au point d'accès, ou sur la feuille d'appel papier |
| Saisie centralisée | Surveillant général | Report des feuilles d'appel papier en fin de matinée |
| Justification | Secrétariat ou surveillant général | À la présentation du justificatif par le tuteur |

> [REGLE] **RG-501 — Appel rapide.** L'appel d'une classe de soixante élèves doit pouvoir être réalisé en **moins d'une minute**, par simple désignation des élèves absents, les présents étant considérés comme tels par défaut.

> [REGLE] **RG-502 — Notification du jour même.** Les absences non justifiées constatées dans la journée donnent lieu à un message unique et groupé au tuteur, expédié à la première synchronisation disponible. Un tuteur ayant plusieurs enfants absents reçoit un seul message récapitulatif.

> [REGLE] **RG-503 — Justification a posteriori.** Une absence peut être justifiée après coup. Le logiciel requalifie alors l'absence, recalcule le bilan de l'élève et, si un bulletin a déjà été édité, signale au censeur qu'une réédition est nécessaire.

### 5.5.3 Les faits disciplinaires

Les incidents sont enregistrés avec leur nature, leur gravité, les circonstances et la sanction prononcée. Le logiciel tient à jour le dossier disciplinaire de chaque élève et alerte en cas de récurrence.

> [REGLE] **RG-510 — Validation des sanctions lourdes.** Les sanctions les plus graves — exclusion temporaire, conseil de discipline — exigent la validation du principal. Le surveillant général instruit et propose ; la direction décide.

> [REGLE] **RG-511 — Bilan disciplinaire automatique sur le bulletin.** La rubrique « Assiduité et discipline » du bulletin est alimentée **automatiquement** à partir des saisies de la période, sans ressaisie manuelle : heures d'absence justifiées et non justifiées, nombre de retards, sanctions prononcées.

> [DECISION] **Décision D7 attendue.** La direction souhaite-t-elle faire figurer une **note de conduite** sur le bulletin ? Si oui, selon quelles modalités de calcul : appréciation libre du professeur titulaire, ou barème automatique dégressif fondé sur les absences et les sanctions ?

### 5.5.4 Documents produits par ce module

Feuille de présence journalière · état des absences par classe et par période · convocation de tuteur · notification de sanction · dossier disciplinaire individuel · procès-verbal de conseil de discipline · statistiques d'absentéisme · palmarès d'assiduité.

<!-- PAGE -->

# 6. Innovations proposées à valeur ajoutée

Ce chapitre rassemble des fonctionnalités qui ne figuraient pas dans la demande initiale et que la maîtrise d'œuvre propose au titre de son devoir de conseil. Elles sont issues de l'observation d'établissements comparables et visent à transformer le logiciel d'un simple outil d'enregistrement en un véritable outil d'aide à la décision.

**Aucune de ces propositions n'est imposée.** La direction retient celles qui lui paraissent utiles et écarte les autres. Les propositions retenues seront intégrées au périmètre ; les autres resteront disponibles pour une version ultérieure.

## 6.1 Propositions de première priorité

| Nº | Proposition | Le problème qu'elle résout | Ce qu'elle apporte concrètement |
|---|---|---|---|
| **I1** | **Relance prédictive des impayés** | Les relances arrivent trop tard, quand la famille est déjà très endettée | Le logiciel repère les familles dont le comportement de paiement se dégrade — retards croissants, versements de plus en plus petits — et les signale **avant** que la situation ne devienne critique. La direction agit tôt, sur un petit nombre de dossiers, avec un taux de recouvrement bien supérieur |
| **I2** | **Projection de trésorerie** | Le promoteur découvre les tensions de trésorerie au moment de payer les salaires | Une projection sur trois mois, fondée sur les échéances attendues et les charges connues, signale à l'avance les mois où la trésorerie sera tendue. Le promoteur peut anticiper au lieu de subir |
| **I3** | **Détection des anomalies de notes** | Une erreur de saisie ou de recopie passe inaperçue jusqu'à la réclamation d'un parent | Avant le verrouillage, le logiciel signale au censeur les situations statistiquement anormales : note très éloignée du profil habituel de l'élève, classe entière anormalement notée, colonne entière identique, note limite sous un seuil de passage. Le censeur vérifie une dizaine de cas au lieu de tout relire |
| **I4** | **Alerte de décrochage précoce** | Un élève décroche progressivement, et l'on s'en aperçoit trop tard | Le logiciel croise la baisse des résultats, l'augmentation des absences, les incidents disciplinaires et les difficultés de paiement. Il produit chaque semaine une courte liste d'élèves à recevoir en priorité. C'est un outil d'accompagnement, réservé à la direction, jamais affiché aux familles |
| **I5** | **Contrôleur d'intégrité quotidien** | Rien ne garantit aujourd'hui qu'une donnée n'a pas été altérée | Chaque soir, le logiciel vérifie automatiquement une trentaine de points de cohérence — continuité de la numérotation, intégrité de la chaîne des écritures, concordance des soldes — et produit un rapport de santé. Toute anomalie remonte immédiatement à la direction |
| **I6** | **Assistant de rentrée** | La rentrée concentre en deux semaines un volume de travail considérable | Un mode « rentrée » qui enchaîne les réinscriptions en masse, la constitution des classes, l'édition des listes et des cartes scolaires, et suit l'avancement à l'écran. Le temps de traitement d'une rentrée est divisé par trois |

## 6.2 Propositions de seconde priorité

| Nº | Proposition | Apport |
|---|---|---|
| **I7** | Aide à la construction de l'emploi du temps | Le logiciel ne fabrique pas l'emploi du temps à votre place, mais détecte instantanément les conflits : enseignant doublement affecté, salle occupée, dépassement du quota d'un vacataire |
| **I8** | Suivi de la couverture du programme | À partir du cahier de textes, le logiciel indique le pourcentage du programme traité par matière et par classe, et alerte le censeur lorsqu'une classe prend du retard |
| **I9** | Poste de secours | Un second ordinateur conserve une copie synchronisée de la base et peut prendre le relais en moins d'une heure en cas de panne du poste principal |
| **I10** | Fiche de suivi pluriannuel de l'élève | Une page unique retraçant le parcours complet d'un élève depuis son entrée : résultats, assiduité, discipline, régularité des paiements. Précieuse pour un entretien avec une famille |
| **I11** | Simulateur de grille tarifaire | Avant de fixer les frais de l'année suivante, la direction simule l'effet d'une modification sur les recettes attendues, à effectif constant |
| **I12** | Registre des décisions dérogatoires | Toutes les dérogations accordées — admission à composer malgré un impayé, remise, effectif dépassé — sont regroupées dans un registre unique consultable par le promoteur |

> [DECISION] **Décision D8 attendue.** La direction est invitée à indiquer, pour chaque proposition numérotée I1 à I12, si elle la **retient pour la V1**, la **reporte** à une version ultérieure, ou l'**écarte**. La grille de réponse figure au chapitre 12.3.

<!-- PAGE -->

# 7. Sécurité, confidentialité et conservation des données

## 7.1 L'accès au logiciel

| Mesure | Mise en œuvre |
|---|---|
| Identification individuelle | Un identifiant et un mot de passe par personne. Les comptes partagés sont interdits |
| Mot de passe | Douze caractères minimum, changement imposé à la première connexion |
| Second facteur pour les opérations sensibles | Un code confidentiel court est demandé pour valider une contre-passation, une remise ou une paie |
| Blocage après échecs | Le compte se bloque temporairement après cinq tentatives infructueuses |
| Verrouillage automatique | L'écran se verrouille après dix minutes d'inactivité, et après trois minutes sur le poste de saisie dédié |
| Traçabilité des connexions | Chaque connexion et chaque tentative échouée sont enregistrées |

## 7.2 La protection des données stockées

> [REGLE] **RG-601 — Base de données chiffrée.** L'intégralité des données est chiffrée sur le disque de l'ordinateur. Un ordinateur volé ou un disque dur extrait de la machine **ne livre aucune information exploitable** : ni les notes, ni les salaires, ni les coordonnées des familles, ni l'historique de caisse.

> [REGLE] **RG-602 — Sauvegardes également chiffrées.** Les copies de sauvegarde sont chiffrées avec la même rigueur, y compris celles déposées sur clé USB ou sur l'espace en ligne.

> [ATTENTION] **La clé de chiffrement est irremplaçable.** Le chiffrement n'a de valeur que si la clé est correctement conservée. La procédure de conservation — dépôt sous pli scellé dans le coffre de l'établissement, second exemplaire détenu par le promoteur — sera établie et signée lors de la mise en service. **Une clé perdue signifie des données définitivement inaccessibles**, y compris pour la maîtrise d'œuvre. Ce point fait l'objet d'un procès-verbal distinct.

## 7.3 Le journal des opérations

Le logiciel enregistre l'ensemble des actions importantes : qui a fait quoi, quand, depuis quel poste, et quelle était la valeur avant modification.

| Ce qui est enregistré | Exemple |
|---|---|
| Les opérations financières | Encaissement, contre-passation, sortie de caisse, remise |
| Les modifications de notes | Valeur précédente, nouvelle valeur, motif, auteur |
| Les décisions dérogatoires | Dépassement d'effectif confirmé, admission malgré un impayé |
| Les accès sensibles | Consultation des salaires, export de données, impression d'un état nominatif |
| L'administration | Création de compte, modification de droits, restauration de sauvegarde |

> [REGLE] **RG-603 — Journal inaltérable.** Le journal des opérations ne peut être ni modifié, ni purgé, ni désactivé, par aucun utilisateur ni par aucun administrateur technique. Il est chaîné de la même manière que le journal financier, de sorte que toute tentative de suppression d'une ligne serait détectée.

## 7.4 Les sauvegardes

La règle appliquée est celle dite « 3-2-1 » : **trois copies** des données, sur **deux supports différents**, dont **une hors de l'établissement**.

| Sauvegarde | Fréquence | Support | Automatique |
|---|---|---|---|
| Copie de travail | En continu | Disque du poste principal | Oui |
| Sauvegarde locale | Toutes les heures pendant les heures ouvrées | Second disque ou dossier dédié | Oui |
| Sauvegarde sur clé USB | Quotidienne | Clé USB dédiée, conservée au coffre | Semi-automatique — un rappel est affiché |
| Sauvegarde hors site | À chaque connexion disponible | Espace en ligne chiffré | Oui |
| Archive de fin de trimestre | Trimestrielle | Support conservé hors de l'établissement | Sur procédure écrite |

> [REGLE] **RG-604 — Une sauvegarde non testée n'est pas une sauvegarde.** Le logiciel vérifie automatiquement, chaque semaine, qu'une sauvegarde récente est bien restaurable. Un exercice de restauration complet est réalisé en présence de la direction lors de la recette, puis une fois par trimestre.

> [ATTENTION] **Une responsabilité qui reste humaine.** Le branchement quotidien de la clé USB de sauvegarde et sa mise au coffre relèvent de l'établissement. Le logiciel le rappelle chaque jour et signale l'absence de sauvegarde depuis plus de quarante-huit heures, mais il ne peut pas brancher la clé à la place de l'agent. **Une personne nommément désignée doit être responsable de cette tâche.**

## 7.5 La confidentialité des données des familles

L'établissement détient des données personnelles concernant des mineurs : état civil, résultats scolaires, situation financière familiale, éléments disciplinaires. Leur protection est une obligation morale autant que juridique.

| Principe | Application concrète |
|---|---|
| Accès limité au besoin | Un enseignant ne voit que ses classes ; un parent ne voit que ses enfants |
| Traçabilité des consultations | Toute consultation d'un dossier sensible est enregistrée |
| Pas de diffusion large | Aucune liste nominative de résultats ou d'impayés n'est publiée en ligne |
| Exports contrôlés | Toute extraction de données nominatives est journalisée avec son auteur et son motif |
| Durée de conservation | Les données de scolarité sont conservées sans limite ; les données financières selon les obligations légales ; les journaux techniques pendant cinq ans |

<!-- PAGE -->

# 8. Déroulement du projet et planning

## 8.1 La méthode retenue

Le projet est découpé en **dix lots livrés successivement**. Chaque lot fait l'objet d'une démonstration à la direction et d'une réception formelle avant que le suivant ne démarre. Cette méthode présente trois avantages pour l'établissement : elle permet de commencer à utiliser le logiciel avant la fin du projet, elle rend les écarts visibles tôt, et elle donne à la direction un point de contrôle régulier.

> **Un principe de bon sens.** L'établissement n'attend pas dix mois pour voir un résultat. Dès le troisième mois, la caisse est opérationnelle et produit de vrais reçus. Le reste s'ajoute progressivement, sans jamais interrompre ce qui fonctionne déjà.

## 8.2 Le contenu des lots

| Lot | Intitulé | Contenu principal | Durée |
|---|---|---|---|
| **L0** | Socle technique | Base de données, sécurité, comptes et droits, journal des opérations, sauvegardes, impression | 6 semaines |
| **L1** | Inscriptions et scolarité | Dossiers élèves, matricules, classes, dotation des tenues | 4 semaines |
| **L2** | **Caisse et facturation** | Encaissements, reçus, contre-passation, impayés, arrêté de caisse | 6 semaines |
| **L3** | Évaluation et bulletins | Notes, moyennes, rangs, bulletins, QR Code | 7 semaines |
| **L4** | Collecte tri-mode | Export et import par clé USB, point d'accès, poste dédié | 5 semaines |
| **L5** | Quotas horaires et paie | Émargement, visa, calcul de paie, fiches et livres de paie | 6 semaines |
| **L6** | Discipline et assiduité | Absences, retards, sanctions, bilan sur bulletin | 3 semaines |
| **L7** | Synchronisation et portails | Espace en ligne, tableau de bord promoteur, espace parents, SMS | 6 semaines |
| **L8** | Innovations retenues | Fonctionnalités I1 à I12 retenues par la direction | 5 semaines |
| **L9** | Recette et mise en service | Tests d'ensemble, reprise des données, formation, accompagnement | 4 semaines |

## 8.3 Le planning prévisionnel

Le planning est exprimé en mois relatifs — M1 désigne le premier mois de travail effectif — car sa date de départ dépend de la signature du présent document. Les lots se recouvrent partiellement : plusieurs travaux avancent en parallèle.

| Période | Travaux | Jalon soumis à la direction |
|---|---|---|
| M1 – M2 | Socle technique (L0) | Démonstration de la sécurité, des sauvegardes et de l'impression |
| M2 – M3 | Inscriptions (L1) | **Réception L1** : une inscription complète réalisée par la secrétaire |
| M3 – M4 | Caisse (L2) | **Réception L2** : caisse en service réel, en double avec le carnet papier |
| M4 – M6 | Évaluation et bulletins (L3) | **Réception L3** : bulletins d'une classe validés par le censeur |
| M5 – M6 | Collecte tri-mode (L4) | Démonstration avec cinq enseignants volontaires |
| M6 – M8 | Quotas et paie (L5) | **Réception L5** : une paie blanche comparée au calcul manuel |
| M7 | Discipline (L6) | Réception L6 |
| M8 – M9 | Portails et synchronisation (L7) | Démonstration au promoteur sur son propre téléphone |
| M9 – M10 | Innovations retenues (L8) | Réception L8 |
| M10 | Recette générale et formation (L9) | **Procès-verbal de réception définitive** |

> [ATTENTION] **Une contrainte de calendrier déterminante.** Ce planning doit impérativement être **calé sur le calendrier scolaire**. Deux lots ne peuvent pas être mis en service à n'importe quel moment :
>
> - le **module Caisse (L2)** doit être opérationnel **avant la période de réinscription**, sans quoi il faudra attendre l'année suivante ;
> - le **module Bulletins (L3)** doit être livré et éprouvé **au moins une séquence avant** son utilisation officielle, afin d'être testé en double avec la méthode manuelle.
>
> La direction et la maîtrise d'œuvre arrêteront la date de démarrage effective en tenant compte de ces deux contraintes.

## 8.4 La période de double saisie

> [REGLE] **RG-701 — Fonctionnement en double pendant un mois.** Durant le premier mois d'utilisation du module Caisse, l'établissement continue de tenir son carnet à souche papier **en parallèle** du logiciel. À la fin du mois, les deux totaux sont rapprochés. La bascule définitive n'est prononcée qu'en l'absence d'écart inexpliqué.
>
> Cette précaution représente une charge de travail réelle pendant quatre semaines. Elle est la seule manière d'acquérir une confiance justifiée dans l'outil, et elle est vivement recommandée.

## 8.5 La reprise des données existantes

| Donnée à reprendre | Origine | Méthode |
|---|---|---|
| Élèves inscrits | Registres et classeurs existants | Import de masse à partir d'un gabarit fourni |
| Soldes de scolarité | Cahier de caisse | Saisie d'un solde d'ouverture tracé, non imprimable en reçu |
| Personnel | Dossiers papier | Saisie assistée |
| Notes de l'année en cours | Cahiers de notes | Saisie par les enseignants, ou reprise à la séquence suivante |
| Historique des années antérieures | Archives papier | **Non repris** — les archives papier restent la référence pour le passé |

> [DECISION] **Décision D9 attendue.** À quelle **date de bascule** la direction souhaite-t-elle passer au logiciel : à une rentrée scolaire, ce qui est le plus simple et le plus sûr, ou en cours d'année, ce qui exige de reprendre les soldes et les notes déjà établis ? La recommandation de la maîtrise d'œuvre est une bascule à la rentrée.

<!-- PAGE -->

# 9. Formation, accompagnement et maintenance

## 9.1 La formation des utilisateurs

| Public | Durée | Contenu |
|---|---|---|
| Économe et secrétaire | 2 jours | Inscriptions, encaissements, reçus, impayés, arrêté de caisse |
| Censeur | 1 jour et demi | Notes, verrouillage, bulletins, conseils de classe, visa des heures |
| Surveillant général | 1 demi-journée | Absences, retards, sanctions |
| Principal | 1 jour | Vue d'ensemble, validations, états de pilotage, comptes utilisateurs |
| Promoteur | 2 heures | Tableau de bord mobile et validations à distance |
| Enseignants | 1 heure par groupe | Saisie des notes dans le mode qui les concerne |
| Référent interne désigné | 1 jour supplémentaire | Sauvegardes, incidents courants, premier niveau d'assistance |

> [REGLE] **RG-801 — Formation sur les données réelles de l'établissement.** La formation se déroule sur un jeu de données correspondant aux classes et aux élèves réels de l'établissement, jamais sur un exemple fictif. Les agents apprennent sur leur propre matière.

## 9.2 Les supports remis

Un guide d'utilisation illustré par fonction, des fiches mémo d'une page à afficher près de chaque poste, une procédure de sauvegarde et de restauration rédigée en français simple, et une fiche « que faire si… » couvrant les incidents les plus fréquents : imprimante bloquée, coupure pendant une opération, oubli de mot de passe, message d'erreur.

## 9.3 L'accompagnement au démarrage

Une présence sur site est prévue durant les premiers jours d'utilisation réelle de la caisse, puis une assistance à distance par téléphone et par messagerie. Un point de suivi est organisé à la fin de chaque mois durant le premier trimestre d'exploitation.

## 9.4 La maintenance

| Type | Contenu | Modalité |
|---|---|---|
| Corrective | Correction des anomalies constatées | Incluse pendant la période de garantie |
| Évolutive | Nouvelles fonctionnalités demandées | Sur devis, après validation de la direction |
| Réglementaire | Mise à jour des taux sociaux et fiscaux | Par simple paramétrage, réalisable par l'établissement après formation |
| Préventive | Vérification des sauvegardes, contrôle d'intégrité, purge des fichiers temporaires | Automatique, avec rapport mensuel |

> [DECISION] **Décision D10 attendue.** La direction souhaite-t-elle souscrire un **contrat de maintenance annuel** au terme de la période de garantie, et selon quel niveau de service : assistance aux heures ouvrées, ou intervention sur site sous délai garanti ?

<!-- PAGE -->

# 10. Engagements réciproques

## 10.1 Ce que la maîtrise d'œuvre s'engage à fournir

1. Un logiciel conforme à l'intégralité des règles de gestion énoncées dans le présent document.
2. Une installation complète sur le matériel de l'établissement, imprimantes comprises et opérationnelles.
3. La reprise des données selon le périmètre défini au chapitre 8.5.
4. La formation de l'ensemble du personnel concerné, selon le plan du chapitre 9.1.
5. La documentation d'utilisation en français.
6. Une garantie couvrant la correction des anomalies pendant la durée convenue au contrat.
7. La remise du code source et de la documentation technique, garantissant à l'établissement qu'il ne demeure pas captif d'un prestataire unique.

## 10.2 Ce que l'établissement s'engage à fournir

Ces prérequis conditionnent le respect du planning. Leur retard décale mécaniquement les échéances.

| Nº | Prérequis | Échéance | Responsable |
|---|---|---|---|
| P1 | Un ordinateur pour le poste principal : 8 Go de mémoire au minimum, disque à mémoire flash, Windows 10 ou 11 | Avant M1 | Établissement |
| P2 | **Un onduleur de 650 VA minimum** sur le poste principal | Avant M1 | Établissement |
| P3 | Une imprimante thermique 80 mm et une imprimante de bureau A4 | Avant M2 | Établissement |
| P4 | Deux clés USB dédiées aux sauvegardes | Avant M2 | Établissement |
| P5 | La désignation nommément d'un **référent interne** du projet | Avant M1 | Direction |
| P6 | La grille complète des frais de scolarité de l'année | Avant M2 | Direction |
| P7 | **Un exemplaire papier d'un bulletin réel** de l'établissement | Avant M4 | Direction |
| P8 | Les taux sociaux et fiscaux **contresignés par le comptable** | Avant M6 | Direction |
| P9 | La liste du personnel avec statut, salaire ou taux horaire | Avant M6 | Direction |
| P10 | Les réponses écrites aux décisions D1 à D10 | Avant M1 | Direction |
| P11 | La disponibilité des agents pour la formation et la recette | Selon planning | Direction |
| P12 | Un abonnement de messagerie SMS et une connexion mobile ponctuelle | Avant M8 | Établissement |

> [ATTENTION] **Le rôle du référent interne est déterminant.** L'expérience montre que les projets qui réussissent sont ceux où une personne de l'établissement, disponible et reconnue, porte le projet en interne. Ce référent est l'interlocuteur unique de la maîtrise d'œuvre, il organise les séances de recette, il centralise les remarques du personnel et il assure le premier niveau d'assistance après la mise en service. **Il ne s'agit pas nécessairement de la personne la plus à l'aise avec l'informatique, mais de la plus rigoureuse et de la plus disponible.**

## 10.3 La gestion des demandes nouvelles

Toute demande apparue après la signature du présent document est traitée selon la procédure suivante : formulation écrite par la direction, évaluation de son impact sur le délai et le coût par la maîtrise d'œuvre, puis décision écrite de la direction. **Aucune modification du périmètre n'est engagée sans accord écrit préalable.** Cette règle protège autant l'établissement, qui maîtrise sa dépense, que la maîtrise d'œuvre, qui maîtrise son engagement.

<!-- PAGE -->

# 11. Récapitulatif des décisions attendues de la direction

Les dix décisions ci-dessous ne peuvent pas être prises par la maîtrise d'œuvre. Elles relèvent de la politique de l'établissement. **Une réponse écrite est nécessaire avant le démarrage du développement.**

| Nº | Sujet | Question posée | Recommandation de la maîtrise d'œuvre | Chapitre |
|---|---|---|---|---|
| **D1** | Périmètre de la V1 | Le périmètre défini est-il confirmé ? | Confirmer tel quel ; ajouter des modules ultérieurement | 1.5 |
| **D2** | Rang visible des parents | Le rang de l'élève doit-il apparaître dans l'espace parents ? | Non — le réserver au bulletin remis en main propre | 3.4.2 |
| **D3** | Budget de messages | Quel plafond mensuel de dépense en SMS ? | 25 000 FCFA par mois pour commencer, à ajuster | 3.5 |
| **D4** | **Définition du dossier complet** | Quel critère ouvre droit à la tenue offerte ? | Critère (b) : première tranche et APEE intégralement versées | 5.1.3 |
| **D5** | Impayés et composition | Faut-il bloquer un élève non à jour ? | Signaler sans bloquer, avec confirmation de la direction | 5.2.6 |
| **D6** | **Maquette du bulletin** | Transmission d'un bulletin réel de l'établissement | Indispensable avant le lot L3 | 5.3.5 |
| **D7** | Note de conduite | Doit-elle figurer sur le bulletin, et selon quel calcul ? | Appréciation du professeur titulaire, sans barème automatique | 5.5.3 |
| **D8** | Innovations | Quelles propositions I1 à I12 sont retenues ? | Retenir I1, I3, I5 et I6 en V1 | 6 |
| **D9** | Date de bascule | Rentrée scolaire ou cours d'année ? | À une rentrée scolaire | 8.5 |
| **D10** | Maintenance | Contrat annuel et niveau de service souhaité ? | Contrat avec assistance aux heures ouvrées | 9.4 |

**Espace de réponse de la direction :**

| Nº | Décision retenue par la direction | Date |
|---|---|---|
| D1 | | |
| D2 | | |
| D3 | | |
| D4 | | |
| D5 | | |
| D6 | | |
| D7 | | |
| D8 | | |
| D9 | | |
| D10 | | |

<!-- PAGE -->

# 12. Validation formelle du cahier des charges

## 12.1 Grille de validation chapitre par chapitre

Il est demandé au responsable de l'établissement de se prononcer sur chaque chapitre. Cocher **Conforme** signifie que le chapitre traduit fidèlement les attentes de l'établissement et peut servir de base au développement.

| Chapitre | Intitulé | Conforme | À modifier | Observations |
|---|---|---|---|---|
| 1 | Contexte, enjeux et objectifs | ☐ | ☐ | |
| 2 | Principes fondateurs | ☐ | ☐ | |
| 3.2 | Poste principal et impression | ☐ | ☐ | |
| 3.3 | Collecte tri-mode des notes | ☐ | ☐ | |
| 3.4 | Portails mobiles promoteur et parents | ☐ | ☐ | |
| 3.5 | Alertes SMS et WhatsApp | ☐ | ☐ | |
| 4 | Rôles et droits d'accès | ☐ | ☐ | |
| 5.1 | Inscriptions et dotation des tenues | ☐ | ☐ | |
| 5.2 | Caisse et facturation | ☐ | ☐ | |
| 5.3 | Évaluation et bulletins | ☐ | ☐ | |
| 5.4 | Quotas horaires et paie | ☐ | ☐ | |
| 5.5 | Discipline et assiduité | ☐ | ☐ | |
| 6 | Innovations proposées | ☐ | ☐ | |
| 7 | Sécurité et sauvegardes | ☐ | ☐ | |
| 8 | Déroulement et planning | ☐ | ☐ | |
| 9 | Formation et maintenance | ☐ | ☐ | |
| 10 | Engagements réciproques | ☐ | ☐ | |

## 12.2 Réserves et demandes de modification

Prière d'indiquer ci-dessous, en citant le numéro du chapitre ou de la règle de gestion concernée, toute réserve ou demande de modification. Une règle de gestion se cite par son numéro, par exemple `RG-205`.

| Nº | Chapitre ou règle visée | Nature de la réserve ou de la modification demandée |
|---|---|---|
| 1 | | |
| 2 | | |
| 3 | | |
| 4 | | |
| 5 | | |
| 6 | | |
| 7 | | |
| 8 | | |

## 12.3 Arbitrage sur les innovations proposées

| Nº | Proposition | Retenue en V1 | Reportée | Écartée |
|---|---|---|---|---|
| I1 | Relance prédictive des impayés | ☐ | ☐ | ☐ |
| I2 | Projection de trésorerie | ☐ | ☐ | ☐ |
| I3 | Détection des anomalies de notes | ☐ | ☐ | ☐ |
| I4 | Alerte de décrochage précoce | ☐ | ☐ | ☐ |
| I5 | Contrôleur d'intégrité quotidien | ☐ | ☐ | ☐ |
| I6 | Assistant de rentrée | ☐ | ☐ | ☐ |
| I7 | Aide à la construction de l'emploi du temps | ☐ | ☐ | ☐ |
| I8 | Suivi de la couverture du programme | ☐ | ☐ | ☐ |
| I9 | Poste de secours | ☐ | ☐ | ☐ |
| I10 | Fiche de suivi pluriannuel de l'élève | ☐ | ☐ | ☐ |
| I11 | Simulateur de grille tarifaire | ☐ | ☐ | ☐ |
| I12 | Registre des décisions dérogatoires | ☐ | ☐ | ☐ |

<!-- PAGE -->

## 12.4 Encart d'approbation

<!-- ENCART -->

**COLLÈGE POLYVALENT BILINGUE NSANDAMOUN**

*Excellence – Discipline – Réussite*

**PROCÈS-VERBAL DE VALIDATION DU CAHIER DES CHARGES**

Je soussigné, agissant en qualité de responsable du Collège Polyvalent Bilingue NSANDAMOUN, déclare avoir pris connaissance de l'intégralité du présent Cahier des Charges Fonctionnel et Technique relatif au progiciel de gestion NSANDA-GEST, comprenant douze chapitres et deux annexes.

Je certifie que ce document traduit fidèlement les besoins et les attentes de l'établissement, sous réserve des observations portées au chapitre 12.2, et j'autorise le démarrage des travaux de développement sur cette base.

Je reconnais avoir été informé que toute demande formulée postérieurement à la présente validation sera traitée comme une évolution du périmètre, avec les conséquences correspondantes en matière de délai et de coût.

**Décision :**

☐ **APPROUVÉ SANS RÉSERVE** — le développement peut démarrer

☐ **APPROUVÉ AVEC LES RÉSERVES** portées au chapitre 12.2 — le développement peut démarrer, les réserves étant intégrées

☐ **AJOURNÉ** — une version corrigée du document est attendue avant toute validation

<!-- FIN ENCART -->

### Signataires

| | **Le Promoteur / Fondateur** | **Le Principal** |
|---|---|---|
| Nom et prénoms | | |
| Fonction exacte | | |
| Date | | |
| Lieu | | |
| Mention manuscrite obligatoire | *« Lu et approuvé »* | *« Lu et approuvé »* |
| **Signature et cachet** | | |
| | | |
| | | |
| | | |

### Commentaires généraux du signataire

| |
|---|
| |
| |
| |
| |
| |
| |
| |
| |

### Pour la maîtrise d'œuvre

| | |
|---|---|
| Nom et prénoms | |
| Qualité | |
| Date | |
| Signature | |
| | |
| | |

<!-- PAGE -->

# Annexe A — Glossaire

| Terme | Signification |
|---|---|
| **APC** | Approche Par les Compétences. Démarche pédagogique officielle du MINESEC, qui regroupe les matières par domaines de compétences |
| **APEE** | Association des Parents d'Élèves et Enseignants. Sa contribution est distincte de la pension |
| **Arrêté de caisse** | Opération de fin de journée consistant à comparer le solde théorique de la caisse au comptage physique des espèces |
| **Contre-passation** | Écriture comptable inverse annulant une écriture erronée, sans la supprimer. Seule manière régulière de corriger une erreur de caisse |
| **Échéancier** | Calendrier des sommes dues par une famille, avec les dates auxquelles chaque tranche est exigible |
| **Hors ligne** *(offline)* | Fonctionnement sans aucune connexion à Internet |
| **Imputation** | Affectation d'un versement aux différents postes de frais : inscription, APEE, pension |
| **MINESEC** | Ministère des Enseignements Secondaires |
| **Mobile money** | Paiement par porte-monnaie électronique de téléphonie mobile |
| **Onduleur** | Appareil intercalé entre la prise et l'ordinateur, qui maintient l'alimentation quelques minutes après une coupure et protège contre les surtensions |
| **PDF vectoriel** | Document électronique dont le texte reste parfaitement net quel que soit le zoom ou la qualité de l'imprimante |
| **Point d'accès** *(hotspot)* | Réseau sans fil local diffusé ici par l'ordinateur lui-même, sans routeur. Il permet de relier des téléphones au poste principal, sans donner accès à Internet |
| **PWA** | Application consultable depuis un navigateur de téléphone, sans téléchargement sur un magasin d'applications, et pouvant être placée en raccourci sur l'écran d'accueil |
| **QR Code** | Code carré à scanner avec un téléphone, permettant ici de vérifier l'authenticité d'un bulletin |
| **Recette** | Phase de vérification durant laquelle l'établissement teste le logiciel et le déclare conforme, ou non |
| **Séquence** | Période d'évaluation. L'année en compte six, regroupées deux par deux en trois trimestres |
| **Synchronisation** | Échange de données entre le poste principal et l'espace en ligne, lorsqu'une connexion est disponible |
| **Vacataire** | Enseignant rémunéré à l'heure effectivement dispensée, par opposition au titulaire salarié au mois |
| **Verrouillage** | Clôture de la saisie des notes d'une séquence, après laquelle les enseignants ne peuvent plus modifier leurs notes |

<!-- PAGE -->

# Annexe B — Exemples de calcul vérifiables

Cette annexe permet au censeur et à l'économe de **vérifier eux-mêmes**, à la calculatrice, que les formules employées par le logiciel correspondent bien à leur pratique. Tout écart constaté doit être signalé comme une réserve au chapitre 12.2.

## B.1 Calcul d'une moyenne de matière

Situation : élève évalué en Mathématiques durant la séquence 2.

| Évaluation | Note obtenue | Barème | Poids |
|---|---|---|---|
| Interrogation | 12,50 | 20 | 1 |
| Devoir | 14,00 | 20 | 2 |
| Évaluation séquentielle | 11,00 | 20 | 2 |

**Formule appliquée :** somme des (note × poids) ÷ somme des poids

**Calcul :** (12,50 × 1) + (14,00 × 2) + (11,00 × 2) = 12,50 + 28,00 + 22,00 = **62,50**
Somme des poids : 1 + 2 + 2 = **5**
Moyenne de Mathématiques : 62,50 ÷ 5 = **12,50 sur 20**

## B.2 Calcul d'une moyenne générale

Situation : le même élève, sur six matières. La matière Informatique n'a pas été évaluée durant la séquence.

| Matière | Moyenne | Coefficient | Points pondérés |
|---|---|---|---|
| Mathématiques | 12,50 | 5 | 62,50 |
| Français | 11,00 | 5 | 55,00 |
| Anglais | 13,50 | 4 | 54,00 |
| SVT | 09,50 | 3 | 28,50 |
| Physique-Chimie | 10,00 | 3 | 30,00 |
| Histoire-Géographie | 14,00 | 2 | 28,00 |
| *Informatique* | *non évaluée* | *2* | *exclue* |
| **Total retenu** | | **22** | **258,00** |

**Calcul :** 258,00 ÷ 22 = 11,7272…
**Moyenne générale arrondie au centième : 11,73 sur 20 — Mention Assez Bien**

> **Point à noter.** Le coefficient 2 de l'Informatique est exclu du diviseur puisque la matière n'a pas été évaluée. Si l'on avait compté l'Informatique comme un zéro, la moyenne serait tombée à 258,00 ÷ 24 = 10,75, soit près d'un point de moins. **C'est précisément ce que la règle RG-302 interdit**, car l'élève serait pénalisé pour une évaluation qui n'a pas eu lieu.

## B.3 Calcul du rang avec ex æquo

Situation : classement de six élèves selon la règle RG-305.

| Élève | Moyenne générale | Rang attribué |
|---|---|---|
| A | 15,20 | 1ᵉʳ |
| B | 13,45 | 2ᵉ ex æquo |
| C | 13,45 | 2ᵉ ex æquo |
| D | 13,45 | 2ᵉ ex æquo |
| E | 11,73 | 5ᵉ |
| F | *aucune note* | NON CLASSÉ |

Trois élèves étant deuxièmes, les rangs 3 et 4 ne sont pas attribués et l'élève suivant reçoit le rang 5. L'élève F, dépourvu de toute note, n'est pas classé et n'entre pas dans le calcul de la moyenne de la classe.

## B.4 Imputation d'un versement

Situation : un parent verse 40 000 FCFA. La priorité d'imputation définie par la direction est : inscription, puis APEE, puis pension par ordre d'échéance.

| Poste | Montant dû | Déjà versé | Restant dû | Imputation du versement | Nouveau solde |
|---|---|---|---|---|---|
| Frais d'inscription | 10 000 | 10 000 | 0 | 0 | 0 |
| Contribution APEE | 8 000 | 0 | 8 000 | **8 000** | 0 |
| Pension — tranche 1 | 30 000 | 5 000 | 25 000 | **25 000** | 0 |
| Pension — tranche 2 | 30 000 | 0 | 30 000 | **7 000** | 23 000 |
| Pension — tranche 3 | 30 000 | 0 | 30 000 | 0 | 30 000 |
| **Total** | **108 000** | **15 000** | **93 000** | **40 000** | **53 000** |

Le reçu imprimé porte le détail de cette imputation, poste par poste, ainsi que le nouveau solde de 53 000 FCFA. Le parent repart avec une pièce indiquant précisément à quoi son versement a été affecté, ce qui exclut toute contestation ultérieure.

## B.5 Calcul de la rémunération d'un vacataire

Situation : enseignant vacataire au taux de 1 200 FCFA de l'heure, pour le mois considéré.

| Semaine | Heures déclarées | Heures visées par le censeur | Motif de l'écart |
|---|---|---|---|
| Semaine 1 | 10 | 10 | — |
| Semaine 2 | 10 | 8 | Deux séances non assurées |
| Semaine 3 | 12 | 10 | Deux heures déclarées hors emploi du temps, non retenues |
| Semaine 4 | 10 | 10 | — |
| **Total** | **42** | **38** | |

**Rémunération brute des heures : 38 × 1 200 = 45 600 FCFA**

Seules les 38 heures visées sont payées, conformément à la règle RG-401. Le récapitulatif mensuel présentant ce décompte, écart compris avec son motif, est signé par l'enseignant et par le censeur avant tout paiement. Les retenues sociales et fiscales éventuelles s'appliquent ensuite selon le paramétrage contresigné par le comptable.

---

*Fin du document. Les chapitres 11 et 12 sont à compléter, à signer et à retourner à la maîtrise d'œuvre.*
