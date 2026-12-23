# Manuel d’utilisation - NSANDA-GEST

**À l’attention du promoteur et de la direction**  
Collège Polyvalent Bilingue NSANDAMOUN  
NJIKPARA / MAGBA  
*Excellence - Discipline - Réussite*

Version du logiciel : V1 (lots 0 à 6, emploi du temps manuel)  
Document : octobre 2026

---

## 1. À quoi sert NSANDA-GEST

NSANDA-GEST est le logiciel de **gestion quotidienne** du collège. Il remplace les cahiers, les classeurs Excel et les calculs à la main pour :

- inscrire les élèves et leur donner un matricule définitif ;
- encaisser la pension, l’APEE et les frais d’inscription, et délivrer un reçu ;
- saisir les notes des six séquences et éditer les bulletins ;
- concevoir, consulter et imprimer l’emploi du temps d’une classe ;
- compter les heures des enseignants et préparer la paie du mois ;
- faire l’appel et enregistrer les sanctions ;
- garder une copie de sécurité sur clé USB ;
- montrer au promoteur et aux parents un **résumé en lecture**, quand une copie est publiée (soldes, bulletins, emploi du temps).

**Tout le travail du jour se fait sans Internet.** Une coupure de courant n’efface pas une opération déjà validée : elle est entièrement enregistrée, ou pas du tout.

Ce que la V1 **ne fait pas** : SMS, WhatsApp, tenues, cantine, bibliothèque, comptabilité OHADA, second cycle, emploi du temps automatique (le logiciel ne place pas les cours tout seul).

---

## 2. Qui utilise quoi

Chaque agent a **son propre compte**. On ne partage pas un mot de passe.  
À la saisie du mot de passe, le bouton **Afficher / Masquer** fonctionne aussi sur le portail en ligne.

| Fonction | Ce qu’il ouvre dans le menu |
|---|---|
| **Promoteur** | Tableau de bord, caisse (consultation), emploi du temps (lecture et impression), heures et paie (validation), sauvegarde, publication de la copie |
| **Principal** | Tout, y compris les inscriptions, les comptes du personnel, la conception de l’emploi du temps et le déverrouillage d’une séquence |
| **Économe** | Caisse, sauvegarde, calcul de la paie. Pas d’emploi du temps, pas de notes |
| **Censeur** | Notes et bulletins, emploi du temps (conception), heures (visa), assiduité |
| **Surveillant général** | Assiduité et discipline, emploi du temps (lecture). **Aucune information d’argent** |
| **Enseignant** | Notes de **ses** classes seulement, assiduité, emploi du temps de **ses** classes (lecture). Pas de tableau de bord, pas de caisse |
| **Parent** | Portail lecture : solde, bulletin et **emploi du temps** de **ses** enfants seulement |

Il n’y a plus de rôle **secrétaire**. Les inscriptions sont tenues par le principal.

---

## 3. Démarrer le poste

1. Allumer l’ordinateur de l’administration (de préférence sur **onduleur**).
2. Lancer **NSANDA-GEST**.
3. Saisir l’identifiant et le mot de passe. On peut **afficher** le mot de passe pour vérifier la saisie.
4. **Premier démarrage seulement** : identifiant `admin`, mot de passe temporaire `Admin123456!`. Le logiciel **exige** un mot de passe personnel avant d’entrer.
5. Le travail se fait **sans réseau**. C’est normal.

À la connexion :

- le **principal**, le **promoteur**, l’**économe** et le **censeur** arrivent sur le tableau de bord ;
- l’**enseignant** arrive sur **Notes et bulletins** ;
- le **surveillant général** arrive sur **Assiduité et discipline**.

Pour quitter : **Se déconnecter** (changer d’agent) ou **Fermer le logiciel**.

---

## 4. Inscriptions

Menu **Inscriptions** (principal seulement).

- **Nouvel élève** : nom, prénoms, sexe, date de naissance, tuteur, téléphone, classe, type (nouveau / réinscription / redoublant).
- Le logiciel attribue le matricule `CPBN-AA-NNNN` **une fois pour toutes**. On ne le change jamais, même après un changement de classe.
- L’échéancier se crée tout seul : inscription 10 000 F, APEE 8 000 F, pension 90 000 F (tarifs de l’année).
- **Changer de classe** : les notes et les versements restent.
- **Importer un fichier** : gabarit fourni, pour la rentrée. Une erreur dans le fichier annule tout l’import (rien n’est à moitié enregistré).
- On n’interdit **jamais** une inscription parce que la classe serait « trop pleine ».

---

## 5. Caisse (le cœur du logiciel)

Menu **Caisse** (principal, promoteur, économe).

Objectif : trouver l’élève, encaisser, reçu — **en moins de 20 secondes**.

1. Rechercher par nom ou matricule (touche Entrée).
2. Vérifier le solde (inscription, APEE, pension).
3. Saisir le montant en **FCFA entiers**, le mode (espèces, mobile money, chèque), éventuellement le nom du payeur.
4. **Encaisser**. Le versement s’impute dans cet ordre : inscription, puis APEE, puis pension. Un acompte est accepté.
5. Le reçu part vers l’imprimante 80 mm. Si l’imprimante est éteinte, **l’argent est quand même enregistré** ; le reçu attend.

**Règle d’or, à dire au promoteur :**  
un encaissement **ne se modifie pas et ne se supprime pas**. Une erreur se corrige par une **contre-passation** : écriture inverse, motif obligatoire, **second agent** (identifiant et mot de passe d’une autre personne). Celui qui a encaissé ne peut pas contre-passer seul.

Onglets : **Encaissement**, **Journal du jour**, **Élèves impayés**.

Le surveillant général et l’enseignant **ne voient pas** la caisse ni les montants du tableau de bord.

---

## 6. Notes et bulletins

Menu **Notes et bulletins** (principal, censeur, enseignant).

- Six séquences (année en cours).
- Grille : interrogation, devoir, séquentielle (notes de 0 à 20).
- Une matière sans note **n’est pas comptée zéro** : elle est exclue de la moyenne.
- **Verrouiller la séquence** : le censeur. Plus aucune saisie.
- **Déverrouiller** : le principal, et **pas** la personne qui a saisi les notes.
- Feuille USB (export / import) pour les enseignants sans téléphone.
- Saisie enseignants sur le hotspot du PC (port local), sans accès à la caisse.
- **Éditer le bulletin** A4 : moyennes, rangs (ex æquo : 1, 2 ex, 2 ex, 5), mention, absences de la séquence.

**Portée de l’enseignant.** Un enseignant n’ouvre que les classes et les matières qui lui sont affectées dans **Heures et paie**. Il n’a pas les onglets Bulletins, Feuilles et Journal. S’il n’a aucune affectation, le logiciel le dit clairement.

---

## 7. Emploi du temps

Menu **Emploi du temps** (principal et censeur : concevoir ; promoteur, surveillant général et enseignant : consulter et imprimer).

L’écran montre une **semaine** (lundi à vendredi) et les créneaux du premier cycle, de 07:30 à 15:30, avec la récréation et la pause de midi.

### Concevoir (principal ou censeur)

1. Choisir la **classe**.
2. Cliquer une case vide. Le panneau de droite liste les **cours déjà affectés à cette classe** (matière et enseignant).
3. Choisir le cours, éventuellement la salle, puis **Enregistrer**.
4. Pour changer un cours : recliquer la case, choisir un autre cours, enregistrer.
5. Pour vider une case : **Retirer le cours**.
6. On ne place rien sur une pause.
7. Si le même enseignant a déjà un cours à cette heure dans une autre classe, le logiciel refuse et indique laquelle.

S’il n’y a aucun cours dans la liste : aller d’abord dans **Heures et paie** et affecter l’enseignant à la matière et à la classe.

### Consulter et imprimer

- **Imprimer** produit un PDF A4 paysage, même présentation que les bulletins.
- L’enseignant ne voit que **ses** classes.
- Le logiciel **ne fabrique pas** l’emploi du temps tout seul. Le censeur le compose.

---

## 8. Heures et paie

Menu **Heures et paie**.

- Fiche **agent** : titulaire (salaire mensuel) ou vacataire (taux horaire).
- **Affectation** : matière × classe. C’est cette liste qui alimente l’emploi du temps.
- **Séance** : date, durée, faite ou non, contenu de la leçon (obligatoire si faite).
- Seules les séances **faites et visées** par le censeur comptent pour le vacataire.
- Le titulaire est payé à son **salaire mensuel**, pas à l’heure.
- Retenues : un montant unique en FCFA, pas un moteur d’impôts.
- **Calculer** (économe ou principal) puis **valider** par **une autre personne** (promoteur ou principal). Celui qui calcule ne valide pas.
- **Fiche** : imprime la fiche de paie de l’agent (PDF).

La paie n’écrit pas automatiquement dans la caisse.

---

## 9. Assiduité et discipline

Menu **Assiduité et discipline** (principal, censeur, surveillant général, promoteur, enseignant).

- Choisir la classe et la date. On clique **seulement les absents**. Enregistrer l’appel.
- **Justifier** une absence après coup : l’absence reste, elle devient justifiée (motif obligatoire). On ne l’efface pas.
- Sanctions : avertissement, blâme, travail, exclusion de cours.  
  **Exclusion temporaire** et **conseil de discipline** : principal seulement.
- Les totaux de la séquence apparaissent sur le bulletin (en **jours**).

---

## 10. Sauvegarde — geste du soir

Menu **Sauvegarde des données**.

Chaque soir, avant d’éteindre :

1. Brancher la **clé USB du collège**.
2. **Parcourir…** si besoin, puis **Sauvegarder maintenant**.
3. Vérifier qu’un fichier `nsanda_backup_…db` apparaît dans la liste.

Sans cette copie, une panne d’ordinateur fait perdre la journée. Le logiciel peut tout enregistrer ; il ne remplace pas la clé.

---

## 11. Portails promoteur et parents

Internet **n’est pas obligatoire**. Quand le réseau est là (ou une clé) :

1. Le principal ou le promoteur clique **Publier la copie**.
2. Une copie **en lecture** est créée sur le poste (et envoyée au loin seulement si une adresse a été configurée). S’il n’y a pas de réseau, le message le dit calmement : le bureau continue.
3. **Ouvrir le portail** (`http://127.0.0.1:8080`) :  
   - **Promoteur** : totaux de caisse du jour et liste des impayés ;  
   - **Parent** : solde, bulletin PDF et **emploi du temps de la classe** de **ses** enfants uniquement (le principal lie le compte parent aux enfants).

Aucun parent ne voit la caisse ni les autres élèves. On n’envoie pas de SMS.  
Sur le portail aussi, le parent peut **afficher ou masquer** son mot de passe.

---

## 12. Démonstration type (12 minutes)

À enchaîner devant le promoteur, compte **principal** :

1. Connexion, tableau de bord (année, effectif, modules).
2. Inscrire un élève de démonstration (ou en ouvrir un déjà là).
3. Caisse : encaisser 18 000 F — montrer le reçu et le solde (inscription + APEE soldées, pension restante).
4. Dire la règle : « on ne peut pas effacer cet encaissement ».
5. Notes : ouvrir une grille, ou un bulletin déjà calculé.
6. Emploi du temps : ouvrir une classe, placer un cours déjà affecté, imprimer.
7. Sauvegarde : montrer le bouton et la clé.
8. Publier la copie / ouvrir le portail parent : montrer l’emploi du temps de l’enfant.

Identifiants de démonstration : ceux créés par le principal pour l’économe, le censeur, etc. Ne pas laisser `Admin123456!` en production.

Comptes de démonstration habituels (si le jeu de démo a été préparé) :

| Identifiant | Mot de passe | Rôle |
|---|---|---|
| `admin` | `Admin123456!` (à changer) | Principal |
| `censeur` | `Censeur123` | Censeur |
| `econome` | `Econome123` | Économe |
| `survgen` | `SurvGen123` | Surveillant général |
| `enseignant` | `Enseignant123` | Enseignant |
| `promoteur` | `Promoteur123` | Promoteur |
| `parent` | `Parent123` | Parent |

---

## 13. Ce que le promoteur doit retenir

1. **Le collège travaille sans Internet.**  
2. **L’argent ne s’efface pas.**  
3. **La clé USB du soir n’est pas optionnelle.**  
4. **Chaque agent a son compte.**  
5. **Le téléphone du promoteur lit ; il ne saisit pas la caisse.**  
6. **L’emploi du temps se compose à la main** ; les parents le lisent après publication de la copie.

Pour toute question de paramétrage (tarifs, année, comptes), s’adresser au principal. Le présent manuel décrit l’usage, non le code du logiciel.
