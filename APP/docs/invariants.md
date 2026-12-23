# Invariants NSANDA-GEST

Toute implémentation **doit** les respecter. Un invariant cassé = produit non livrable, même si l’écran est joli.

## I1 — Offline-First
Inscrire, encaisser, imprimer, noter, calculer un bulletin, établir une paie : **aucune** de ces opérations n’appelle le réseau. Internet n’alimente que les portails (promoteur / parents) et une copie de sauvegarde, plus tard.

## I2 — L’argent est un journal
`ecriture_caisse` : pas d’`UPDATE`, pas de `DELETE`. Une erreur se corrige par une **contre-passation** (écriture inverse, motif obligatoire, auteur différent). Les montants sont des **entiers FCFA**.

## I3 — Atomicité
Une opération métier tient dans **une seule transaction SQLite**. Coupure de courant : tout est là, ou rien n’est là.

## I4 — Matricule immuable
Attribué une fois (`CPBN-{AA}-{NNNN}`). Jamais modifié, même après redoublement ou mutation de classe.

## I5 — Une inscription par élève et par année
La classe peut changer ; le dossier élève et les notes restent.

## I6 — Notes bornées et verrouillables
Note chiffrée ∈ [0, 20]. Séquence verrouillée ⇒ plus aucune saisie. Matière non évaluée : **exclue** de la moyenne (pas un zéro).

## I7 — Effectifs non bloquants
Le logiciel n’interdit jamais une inscription pour cause d’effectif. Il peut prévenir, pas bloquer.

## I8 — Séparation des tâches (minimum)
Qui encaisse ne contre-passe pas seul. Qui calcule la paie ne la valide pas. Qui saisit une note ne déverrouille pas la séquence.

## I9 — Vocabulaire métier
Interface en français scolaire camerounais : séquence, APEE, censeur, économe, pension. Pas de jargon technique à l’écran.

## I10 — Hors V1 (ne pas construire)
Dotation des tenues. SMS / WhatsApp. Bibliothèque, cantine, second cycle, comptabilité OHADA.

## Formules (source de vérité des calculs)

**Moyenne de matière** = Σ (note × poids) / Σ poids  
Poids par défaut : interrogation 1, devoir 2, séquentielle 2. Absence non justifiée = 0. Absence justifiée = évaluation ignorée.

**Moyenne générale** = Σ (moyenne_matière × coefficient) / Σ coefficients **des matières effectivement évaluées**.

**Rang** : ex æquo partagent le rang ; le suivant saute autant de places (1, 2 ex, 2 ex, 2 ex, 5). Élève sans aucune note : non classé.

**Imputation d’un versement** : dans l’ordre inscription → APEE → pension, jusqu’à épuisement du montant. Versement partiel accepté.
