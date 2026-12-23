# Annexes

1. [Glossaire](#a1--glossaire)
2. [Formules de calcul normalisées et exemples chiffrés](#a2--formules-de-calcul-normalisées-et-exemples-chiffrés)
3. [Paramètres de paie — note d'avertissement et exemple](#a3--paramètres-de-paie--note-davertissement-et-exemple)
4. [Maquettes des documents officiels](#a4--maquettes-des-documents-officiels)
5. [Gabarits d'import et d'export](#a5--gabarits-dimport-et-dexport)
6. [Matrice de traçabilité](#a6--matrice-de-traçabilité)
7. [Catalogue des états et documents imprimables](#a7--catalogue-des-états-et-documents-imprimables)

---

## A1 — Glossaire

### A1.1 Vocabulaire métier camerounais

| Terme | Définition |
|---|---|
| **APEE** | Association des Parents d'Élèves et Enseignants. Sa contribution est un poste de frais distinct de la pension, généralement affecté au fonctionnement et à la rémunération d'une partie du personnel. |
| **APC** | Approche Par Compétences. Cadre pédagogique officiel structurant les apprentissages par domaines de compétences et par niveaux de maîtrise, plutôt que par simple accumulation de connaissances. |
| **BEPC** | Brevet d'Études du Premier Cycle. Examen national sanctionnant la fin du premier cycle dans le sous-système francophone. |
| **Censeur** | Responsable pédagogique de l'établissement : affectations des enseignants, emploi du temps, évaluations, bulletins, conseils de classe. |
| **Économe / Intendant** | Responsable de la caisse, de la facturation et de l'exécution de la paie. |
| **GCE O/L** | General Certificate of Education, Ordinary Level. Équivalent anglophone du BEPC, en fin de Form 5. |
| **MINESEC** | Ministère des Enseignements Secondaires. Autorité de tutelle pédagogique. |
| **Pension** | Frais de scolarité proprement dits, généralement fractionnés en trois tranches. |
| **Principal** | Chef d'établissement d'un collège d'enseignement secondaire. |
| **Promoteur / Fondateur** | Propriétaire de l'établissement privé, détenteur du pouvoir financier et stratégique. |
| **Séquence** | Période d'évaluation. L'année en compte six, regroupées deux par deux en trois trimestres. |
| **Surveillant général** | Responsable de la discipline, de l'assiduité et de la vie scolaire. |
| **Vacataire** | Enseignant rémunéré à l'heure effectivement dispensée, par opposition au titulaire mensualisé. |
| **XAF / FCFA** | Franc CFA d'Afrique centrale. Devise sans subdivision utilisée : tous les montants sont des entiers. |

### A1.2 Vocabulaire technique du projet

| Terme | Définition |
|---|---|
| **Chaînage cryptographique** | Technique par laquelle chaque enregistrement contient l'empreinte du précédent, rendant toute altération ou suppression détectable. |
| **Contre-passation** | Écriture de sens inverse annulant comptablement une écriture erronée, sans jamais la supprimer. Seul mode de correction autorisé en caisse. |
| **Ed25519** | Algorithme de signature numérique utilisé pour rendre les bulletins et les reçus vérifiables, en ligne comme hors ligne. |
| **ESC/POS** | Jeu d'instructions standard des imprimantes thermiques de reçus, permettant l'impression directe sans boîte de dialogue. |
| **Hotspot hébergé** | Point d'accès Wi-Fi diffusé par le PC lui-même, remplaçant le routeur absent (Mode B). |
| **Idempotence** | Propriété d'une opération qui, répétée, produit le même résultat qu'une exécution unique. Garantit l'absence de doublons après une coupure de synchronisation. |
| **Nœud Maître** | Le PC d'administration, détenteur unique de la vérité métier de l'établissement. |
| **Offline-First** | Conception dans laquelle l'absence de réseau est le mode nominal, et non un mode dégradé. |
| **Outbox (journal de sortie)** | File d'événements écrite dans la même transaction que la donnée métier, rejouée lors de la synchronisation. |
| **PWA** | Progressive Web App. Application web installable sur l'écran d'accueil d'un téléphone, fonctionnant partiellement hors ligne, sans passer par un magasin d'applications. |
| **RBAC** | Contrôle d'accès fondé sur les rôles, complété ici par une notion de portée et des règles de séparation des tâches. |
| **Sceau** | Empreinte signée d'un état ou d'un fichier, publiée pour rendre toute réécriture ultérieure détectable. |
| **Séparation des tâches** | Principe interdisant à une même personne de cumuler deux pouvoirs incompatibles (par exemple encaisser et annuler un encaissement). |
| **ULID** | Identifiant unique de 26 caractères, triable chronologiquement, générable localement sans coordination réseau. |
| **WAL** | Write-Ahead Logging. Mode de journalisation de SQLite garantissant la durabilité et autorisant les lectures pendant l'écriture. |

---

## A2 — Formules de calcul normalisées et exemples chiffrés

> Tous les exemples de cette annexe ont été **vérifiés par calcul**. Ils constituent les jeux de données de référence des tests unitaires du lot L3 et le support du critère de recette « concordance exacte avec le calcul manuel du censeur ».

### A2.1 Conventions de calcul

| Réf | Convention |
|---|---|
| FC-01 | Les notes sont stockées en **entiers de centièmes** (1425 = 14,25) et les calculs intermédiaires menés en arithmétique entière ou décimale exacte. **Jamais de nombre à virgule flottante.** |
| FC-02 | Arrondi **au centième le plus proche, à l'unité supérieure en cas d'égalité** (« demi vers le haut »). 12,185 → 12,19. |
| FC-03 | L'arrondi n'est appliqué qu'à **l'affichage et à l'impression**. Les calculs en cascade (moyenne de matière → moyenne générale → moyenne trimestrielle) utilisent les valeurs non arrondies, afin d'éviter l'accumulation d'erreurs d'arrondi. |
| FC-04 | Une matière dont toutes les évaluations sont neutralisées (`ABJ`, `DISP`, `NN`) est **exclue du numérateur et du dénominateur**. Son coefficient ne pénalise pas l'élève. |
| FC-05 | Le traitement de `ABS` (absence non justifiée) est un paramètre d'établissement : `ZERO` (compté 0) ou `NEUTRALISE`. Valeur par défaut livrée : `ZERO`. |
| FC-06 | Les montants sont des **entiers de FCFA**. Tout calcul proportionnel (remise en pourcentage, tranche de pension) est arrondi à l'unité, et le **dernier terme absorbe l'écart d'arrondi** afin que la somme des parties égale toujours exactement le total. |

### A2.2 Moyenne d'une matière sur une séquence

```
                   Σ ( note_i × poids_du_type_i )
moyenne_matiere = ────────────────────────────────     (évaluations non neutralisées uniquement)
                       Σ ( poids_du_type_i )
```

**Exemple vérifié — Français, séquence 1**

| Évaluation | Note | Poids | Produit |
|---|---|---|---|
| Interrogation | 11,50 | 1 | 11,50 |
| Devoir | 13,00 | 2 | 26,00 |
| Évaluation séquentielle | 12,50 | 2 | 25,00 |
| **Totaux** | | **5** | **62,50** |

`moyenne_matiere = 62,50 / 5 = ` **12,50 / 20**

### A2.3 Moyenne générale d'une séquence

```
                    Σ ( moyenne_matiere_j × coefficient_j )
moyenne_generale = ─────────────────────────────────────────    (matières évaluées uniquement)
                          Σ ( coefficient_j )
```

**Exemple vérifié — élève de 3ᵉ, 12 matières dont une non évaluée**

| Matière | Moyenne | Coef. | Points |
|---|---|---|---|
| Français | 12,50 | 5 | 62,50 |
| Anglais | 14,00 | 5 | 70,00 |
| Mathématiques | 8,75 | 5 | 43,75 |
| SVT | 11,00 | 3 | 33,00 |
| Physique-Chimie-Techno. | 9,50 | 3 | 28,50 |
| Histoire-Géographie | 13,00 | 3 | 39,00 |
| Informatique | 15,00 | 2 | 30,00 |
| ECM | 16,00 | 2 | 32,00 |
| EPS | 14,00 | 1 | 14,00 |
| Éducation artistique | 12,00 | 1 | 12,00 |
| Travail manuel | 13,00 | 1 | 13,00 |
| Langues et cultures nationales | *non évaluée* | ~~1~~ | — |
| **TOTAUX** | | **31** | **377,75** |

`moyenne_generale = 377,75 / 31 = 12,185… → ` **12,19 / 20**

Mention associée (barème par défaut, plage 12,00–13,99) : **Assez Bien** · niveau de maîtrise APC : **Acquis**.

> Noter que le coefficient de la matière non évaluée est exclu du dénominateur (31 et non 32). C'est la règle FC-04 : l'élève n'est pas pénalisé par une matière que l'établissement n'a pas évaluée.

### A2.4 Moyenne trimestrielle — et le piège à éviter

**Méthode officielle retenue (RG-306)** : on calcule d'abord la moyenne trimestrielle **de chaque matière**, puis on applique la formule coefficientée.

```
moyenne_matiere_trimestre = ( moyenne_sequence_a + moyenne_sequence_b ) / 2

                              Σ ( moyenne_matiere_trimestre_j × coefficient_j )
moyenne_generale_trimestre = ────────────────────────────────────────────────────
                                        Σ ( coefficient_j )
```

**Méthode fausse, fréquemment rencontrée dans les tableurs** : faire la moyenne des deux moyennes générales de séquence. Les deux méthodes divergent dès qu'une matière n'est pas évaluée dans les deux séquences.

**Exemple vérifié de divergence** — deux matières : A (coefficient 5) et B (coefficient 1).

| | Matière A | Matière B | Moyenne générale de séquence |
|---|---|---|---|
| Séquence 1 | 10,00 | *non évaluée* | 50 / 5 = **10,00** |
| Séquence 2 | 10,00 | 20,00 | (50 + 20) / 6 = **11,67** |

- Méthode **fausse** : (10,00 + 11,67) / 2 = **10,83**
- Méthode **officielle** : A_trim = 10,00 · B_trim = 20,00 → (10,00×5 + 20,00×1) / 6 = **11,67**

**Écart : 0,84 point** sur une moyenne trimestrielle — largement suffisant pour changer un rang, une mention et une décision de conseil de classe. C'est précisément le type d'erreur silencieuse que le progiciel doit supprimer.

### A2.5 Moyenne annuelle

```
moyenne_matiere_annee = ( M_trim1 × p1 + M_trim2 × p2 + M_trim3 × p3 ) / ( p1 + p2 + p3 )
```
Pondérations `p1, p2, p3` paramétrables, **égales par défaut**. La moyenne générale annuelle est ensuite recalculée sur les moyennes annuelles de matière avec la formule coefficientée (même logique que A2.4).

### A2.6 Moyenne par domaine APC

```
                      Σ ( moyenne_matiere_j × coefficient_j )     pour les matières j du domaine
moyenne_domaine = ──────────────────────────────────────────────
                            Σ ( coefficient_j )
```

**Exemple** — domaine *Sciences et Technologies* de l'élève de A2.3 : Mathématiques (8,75 ; coef 5), SVT (11,00 ; coef 3), PCT (9,50 ; coef 3), Informatique (15,00 ; coef 2).

`(43,75 + 33,00 + 28,50 + 30,00) / (5+3+3+2) = 135,25 / 13 = 10,403… → ` **10,40 / 20**

### A2.7 Calcul du rang avec ex æquo

Méthode retenue : **rang de compétition** (les ex æquo partagent le même rang, le rang suivant tient compte du nombre d'ex æquo).

```
rang(eleve) = 1 + nombre d'élèves de la classe ayant une moyenne STRICTEMENT supérieure
```

**Exemple vérifié** — classe de 6 élèves évalués :

| Élève | Moyenne | Rang affiché |
|---|---|---|
| A | 15,80 | 1ᵉʳ / 6 |
| B | 14,25 | 2ᵉ ex / 6 |
| C | 14,25 | 2ᵉ ex / 6 |
| D | 14,25 | 2ᵉ ex / 6 |
| E | 12,00 | 5ᵉ / 6 |
| F | 9,40 | 6ᵉ / 6 |
| G | *aucune note* | **NON CLASSÉ** |

Les rangs 3 et 4 ne sont pas attribués : c'est la définition même du rang de compétition. L'élève G, sans aucune note évaluée, est hors classement et l'effectif évalué affiché est 6 (RG-312).

### A2.8 Statistiques de classe

| Indicateur | Formule |
|---|---|
| Moyenne de la classe | Moyenne arithmétique des moyennes générales des élèves **évalués** |
| Plus forte / plus faible moyenne | Maximum / minimum des moyennes générales des élèves évalués |
| Écart-type | Écart-type de population sur les moyennes générales des élèves évalués |
| Taux de réussite | (nombre d'élèves avec moyenne ≥ 10 / effectif évalué) × 100 |
| Rang par matière | Même méthode qu'en A2.7, appliquée à la moyenne de la matière |

### A2.9 Imputation automatique d'un versement

Algorithme : trier les lignes d'échéancier non soldées par **priorité du poste de frais**, puis par **date d'échéance croissante** ; imputer le montant disponible jusqu'à épuisement.

**Exemple vérifié** — versement de 30 000 FCFA pour un élève devant :

| Poste | Priorité | Montant dû | Imputé | Reste à ventiler |
|---|---|---|---|---|
| Frais d'inscription | 10 | 10 000 | **10 000** | 20 000 |
| Contribution APEE | 20 | 5 000 | **5 000** | 15 000 |
| Pension — tranche 1 | 30 | 24 000 | **15 000** | 0 |
| Pension — tranche 2 | 31 | 18 000 | 0 | 0 |

Le reçu imprime cette ventilation ligne par ligne, puis le solde restant (9 000 sur la tranche 1 + 18 000 sur la tranche 2 = **27 000 FCFA**) et la prochaine échéance. L'économe peut surcharger cette ventilation avant validation (RG-211).

### A2.10 Score de risque d'impayé (IN-01)

```
score = Σ ( valeur_normalisée(variable_i) × poids_i )        borné à [0 ; 100]
```

Chaque variable est normalisée sur 0–100 avant pondération, et **la contribution de chaque variable est affichée** à l'utilisateur. Poids par défaut : retard historique 25, taux de règlement à date 25, relances nécessaires l'an passé 15, fractionnement des versements 10, régime tarifaire 10, absentéisme 10, taille de la fratrie 5. Segments : `SUR` 0–24 · `A_SURVEILLER` 25–49 · `A_RISQUE` 50–74 · `CRITIQUE` 75–100.

---

## A3 — Paramètres de paie : note d'avertissement et exemple

### A3.1 Avertissement formel

> **Les taux et barèmes présentés dans cette annexe et dans `sql/seed_parametrage.sql` sont des valeurs de travail plausibles, destinées à valider le moteur de calcul. Ils n'ont aucune portée juridique en l'état.**
>
> Les paramètres sociaux et fiscaux camerounais (taux de cotisations sociales et leurs plafonds, barème de l'impôt sur le revenu, centimes additionnels communaux, contribution au Crédit Foncier, Fonds National de l'Emploi, taxe de développement local, régime applicable aux vacataires) **évoluent** et comportent des particularités selon le secteur d'activité, le statut de l'agent et la nature du contrat.
>
> **Prérequis de mise en production du module 4 (PR-10)** : le comptable de l'établissement doit examiner, corriger et **contresigner par écrit** le tableau complet des rubriques de paie, avant le premier cycle réel. Ce document contresigné est annexé au procès-verbal de recette du lot L5.
>
> L'architecture protège l'établissement de ce risque : **aucun taux n'est codé en dur** (RG-424). Chaque rubrique est une donnée versionnée à date d'effet, modifiable par un habilité, journalisée. Une réforme fiscale se traite par paramétrage en quelques minutes, sans nouvelle version logicielle et sans intervention du prestataire.

### A3.2 Structure de calcul implémentée

```
1. BRUT = salaire de base + primes + (heures validées × taux horaire) + heures supplémentaires
          + éléments variables du mois

2. BASE DE COTISATION SOCIALE = brut taxable, plafonné le cas échéant

3. RETENUES SALARIALES, dans l'ordre de calcul paramétré :
     · cotisation sociale salariale   = base plafonnée × taux
     · contribution Crédit Foncier    = base × taux
     · base imposable annuelle        = (brut annuel − cotisations sociales) × (1 − frais professionnels %) − abattement
     · impôt sur le revenu            = barème progressif par tranches, sur base annuelle, ramené au mois
     · centimes additionnels          = impôt × taux
     · retenues diverses              = avances, prêts, absences

4. NET À PAYER = BRUT − Σ RETENUES SALARIALES

5. CHARGES PATRONALES (hors net, mesurent le coût employeur) :
     cotisation pension, prestations familiales, risques professionnels,
     Crédit Foncier employeur, Fonds National de l'Emploi

6. COÛT TOTAL EMPLOYEUR = BRUT + Σ CHARGES PATRONALES
```

### A3.3 Exemple de calcul vérifié — enseignant titulaire mensualisé

**Éléments de brut**

| Rubrique | Montant (FCFA) |
|---|---|
| Salaire de base | 150 000 |
| Prime de responsabilité | 20 000 |
| Prime de transport | 15 000 |
| **BRUT MENSUEL** | **185 000** |

**Retenues salariales** (taux indicatifs à confirmer)

| Rubrique | Base | Taux | Montant |
|---|---|---|---|
| Cotisation sociale salariale | 185 000 | 4,20 % | 7 770 |
| Contribution Crédit Foncier | 185 000 | 1,00 % | 1 850 |
| Impôt sur le revenu | base annuelle 988 732 | 10 % → 98 873/an | 8 239 |
| Centimes additionnels communaux | 8 239 | 10 % | 824 |
| **TOTAL RETENUES** | | | **18 683** |

*Détail de la base imposable annuelle : (185 000 × 12 − 7 770 × 12) × 70 % − 500 000 = (2 220 000 − 93 240) × 0,70 − 500 000 = 988 732 FCFA.*

**NET À PAYER : 185 000 − 18 683 = 166 317 FCFA**
*(en lettres : cent soixante-six mille trois cent dix-sept francs CFA)*

**Charges patronales**

| Rubrique | Taux | Montant |
|---|---|---|
| Cotisation pension employeur | 4,20 % | 7 770 |
| Prestations familiales | 7,00 % | 12 950 |
| Risques professionnels | 1,75 % | 3 238 |
| Crédit Foncier employeur | 1,50 % | 2 775 |
| Fonds National de l'Emploi | 1,00 % | 1 850 |
| **TOTAL** | | **28 583** |

**COÛT TOTAL EMPLOYEUR : 185 000 + 28 583 = 213 583 FCFA**, soit **+15,45 %** par rapport au brut. C'est cette dernière ligne — et non le net — que le tableau de bord du promoteur doit mettre en avant pour un pilotage réaliste de la masse salariale.

### A3.4 Exemple de calcul vérifié — enseignant vacataire

| Élément | Valeur |
|---|---|
| Heures déclarées par l'enseignant | 46 h |
| Heures **visées par le censeur** | **44 h** (2 séances non tenues, motifs consignés) |
| Taux horaire contractuel | 1 200 FCFA |
| **BRUT** | 44 × 1 200 = **52 800 FCFA** |
| Cotisation sociale salariale (si l'agent est déclaré, 4,20 %) | 2 218 |
| **NET indicatif** | **50 582 FCFA** |

Le récapitulatif mensuel d'heures remis à l'agent pour signature avant paie (RG-418) détaille les 44 séances retenues et les 2 séances écartées avec leur motif. C'est ce document, et non une discussion de fin de mois, qui fait foi.

> **Point à arbitrer avec le comptable** : le régime social et fiscal applicable aux vacataires (assujettissement à cotisation, retenue à la source, seuils) diffère de celui des mensualisés. Le paramétrage doit permettre des jeux de rubriques distincts par type de contrat — ce que le modèle `rubrique_paie` autorise déjà.

---

## A4 — Maquettes des documents officiels

### A4.1 Reçu thermique 80 mm (42 caractères de large)

```
==========================================
   REPUBLIQUE DU CAMEROUN / REPUBLIC OF
              CAMEROON
       Paix - Travail - Patrie
------------------------------------------
    COLLEGE POLYVALENT BILINGUE
           NSANDAMOUN
  Excellence - Discipline - Reussite
   Nsandamoun / Njikpara - Magba - Noun
        Tel : 6.. .. .. ..
==========================================
         RECU DE VERSEMENT
        No 26-A-000412
------------------------------------------
Date    : 14/09/2026  a 09:12
Caissier: NGOUFACK Marie
------------------------------------------
Eleve   : KAMGA NANA Jean Pierre
Matricule: CPBN-26-0147
Classe  : 5eme A          Annee 2026-2027
Payeur  : KAMGA Paul (Pere)
------------------------------------------
DETAIL DU VERSEMENT
  Frais d'inscription         10 000
  Contribution APEE            5 000
  Pension - tranche 1         15 000
------------------------------------------
TOTAL VERSE                   30 000 FCFA
Mode : ESPECES
------------------------------------------
En lettres : trente mille francs CFA
------------------------------------------
Total du annee               60 500 FCFA
Deja verse                   33 500 FCFA
SOLDE RESTANT                27 000 FCFA
Prochaine echeance : 15/12/2026
------------------------------------------
        [ QR CODE DE VERIFICATION ]
        verif.cpb-nsandamoun.cm
             Code : 4KQ-8TF-29
------------------------------------------
  Recu a conserver precieusement.
  Verifiez l'authenticite en scannant
  le code ci-dessus.
==========================================
      Exemplaire PARENT  (1/2)
==========================================
              [ MASSICOT ]
```

Le second exemplaire, identique, porte la mention `Souche ETABLISSEMENT (2/2)`. Une réimpression porte en outre, sous le numéro, la mention `*** DUPLICATA No 1 ***`.

### A4.2 Bulletin de notes — structure d'une page A4

```
┌──────────────────────────────────────────────────────────────────────────────┐
│ REPUBLIQUE DU CAMEROUN          │          REPUBLIC OF CAMEROON              │
│ Paix - Travail - Patrie         │        Peace - Work - Fatherland           │
│ MINISTERE DES ENSEIGNEMENTS     │      MINISTRY OF SECONDARY EDUCATION       │
│ SECONDAIRES                     │                                            │
│ Delegation Regionale de l'Ouest │   Regional Delegation for the West         │
│ Delegation Departementale du Noun│  Divisional Delegation for Noun           │
│──────────────────────────────────────────────────────────────────────────────│
│ [LOGO]   COLLEGE POLYVALENT BILINGUE NSANDAMOUN                    [PHOTO]   │
│          Excellence - Discipline - Reussite                        eleve     │
│          Nsandamoun / Njikpara - Arrondissement de Magba                     │
│──────────────────────────────────────────────────────────────────────────────│
│ BULLETIN DE NOTES - SEQUENCE 2  /  REPORT CARD - SEQUENCE 2                  │
│ Nom et prenoms : KAMGA NANA Jean Pierre     Matricule : CPBN-26-0147         │
│ Ne(e) le : 12/03/2013 a Foumban             Sexe : M      Redoublant : Non   │
│ Classe : 3eme A     Effectif : 58     Annee scolaire : 2026-2027             │
│──────────────────────────────────────────────────────────────────────────────│
│ DOMAINE / MATIERE        │ Notes    │ Moy. │Coef│ Total│Rang│ Appreciation   │
│                          │ 1  2  3  │ /20  │    │ pts  │mat.│  + Enseignant  │
│──────────────────────────────────────────────────────────────────────────────│
│ 1. LANGUES ET LITTERATURES                                                   │
│   Francais               │11,5 13 12,5│12,50│ 5 │ 62,50│ 14 │ Assez Bien     │
│   Anglais                │13  15  14  │14,00│ 5 │ 70,00│  6 │ Bien           │
│   > Sous-total domaine 1                │13,25│10 │132,50│    │ Acquis        │
│ 2. SCIENCES ET TECHNOLOGIES                                                  │
│   Mathematiques          │ 8  9,5 8,5 │ 8,75│ 5 │ 43,75│ 31 │ Insuffisant    │
│   SVT                    │10  12  11  │11,00│ 3 │ 33,00│ 18 │ Passable       │
│   Physique-Chimie-Techno.│ 9  10  9,5 │ 9,50│ 3 │ 28,50│ 22 │ Insuffisant    │
│   Informatique           │14  16  15  │15,00│ 2 │ 30,00│  4 │ Bien           │
│   > Sous-total domaine 2                │10,40│13 │135,25│    │ En cours      │
│ 3. SCIENCES HUMAINES                                                         │
│   Histoire-Geographie    │12  14  13  │13,00│ 3 │ 39,00│ 11 │ Assez Bien     │
│   ECM                    │15  17  16  │16,00│ 2 │ 32,00│  3 │ Tres Bien      │
│ 4. DEVELOPPEMENT PERSONNEL                                                   │
│   EPS                    │14  14  14  │14,00│ 1 │ 14,00│  9 │ Bien           │
│   Education artistique   │12  12  12  │12,00│ 1 │ 12,00│ 15 │ Assez Bien     │
│   Travail manuel         │13  13  13  │13,00│ 1 │ 13,00│ 12 │ Assez Bien     │
│ 5. CULTURES NATIONALES ET ETRANGERES                                         │
│   Langues et cultures nat.│ -  -   -  │  -  │ - │   -  │  - │ Non evaluee    │
│──────────────────────────────────────────────────────────────────────────────│
│ TOTAL GENERAL                          │     │31 │377,75│    │                │
│──────────────────────────────────────────────────────────────────────────────│
│ MOYENNE GENERALE : 12,19/20   RANG : 13e / 58   MENTION : Assez Bien         │
│ Moy. sequence precedente : 11,45 (+0,74)                                     │
│ Moy. de la classe : 11,02   Plus forte : 16,85   Plus faible : 5,20          │
│──────────────────────────────────────────────────────────────────────────────│
│ ASSIDUITE ET DISCIPLINE                                                      │
│ Absences justifiees : 4 h   Non justifiees : 2 h   Retards : 1               │
│ Sanctions : 1 avertissement ecrit (insolence, 12/11/2026)                    │
│ Distinction : Encouragements du conseil                                      │
│──────────────────────────────────────────────────────────────────────────────│
│ APPRECIATION DU PROFESSEUR TITULAIRE                                         │
│ Resultats en progression. Doit impérativement consolider les                 │
│ Mathematiques. Assiduite a surveiller. Encouragements.                       │
│──────────────────────────────────────────────────────────────────────────────│
│ Le Professeur titulaire    Le Principal          [ QR CODE ]                 │
│                            (cachet et visa)     Verification :               │
│ ______________________     ________________     verif.cpb-nsandamoun.cm      │
│                                                 Code : BT7-2XM-94            │
│ Edite le 18/12/2026 - Edition No 1                                           │
└──────────────────────────────────────────────────────────────────────────────┘
```

> Les valeurs de cette maquette correspondent **exactement** à l'exemple vérifié de l'annexe A2.3 (moyenne générale 12,19 sur un total de coefficients de 31, la matière non évaluée étant exclue). La maquette et le moteur de calcul sont donc cohérents et testables ensemble.

### A4.3 Autres documents : blocs obligatoires

| Document | Blocs obligatoires |
|---|---|
| Fiche d'inscription A4 | En-tête officiel · identité complète de l'élève · tuteurs et coordonnées · classe et régime tarifaire · liste des pièces du dossier avec état · échéancier généré · engagement et signature du tuteur · signature de l'agent · date |
| Arrêté de caisse | En-tête · caissier · date et heure d'ouverture et de fermeture · fonds initial · totaux par mode de règlement · totaux par poste de frais · sorties · solde théorique · solde compté · écart et justification · premier et dernier numéros de pièce et nombre de pièces · sceau du jour · signatures caissier et contreseing |
| Fiche de paie | En-tête · identification de l'agent (matricule, fonction, numéro de sécurité sociale, numéro fiscal) · période · éléments de brut détaillés (avec heures et taux pour les vacataires) · retenues avec base et taux · brut, total des retenues, net en chiffres **et en lettres** · cumuls annuels · mode de paiement · zones de signature |
| Bon de dotation d'uniforme | En-tête · élève et matricule · campagne et **rang d'éligibilité** · nature, taille et quantité · date de remise · agent remettant · signature du tuteur |
| Bordereau de remise de lot (Mode A) | En-tête · enseignant · liste des lots confiés (classe, matière, séquence, nombre d'élèves) · date de remise · date de retour attendue · signatures |
| Récépissé de saisie (Mode C) | Enseignant · classe, matière, séquence · nombre de notes saisies · moyenne de classe · horodatage · empreinte courte de contrôle |
| Certificat de non-redevance | En-tête · élève · année · attestation d'absence de solde à la date d'édition · signature et cachet · QR de vérification |

---

## A5 — Gabarits d'import et d'export

Les gabarits réels sont livrés dans le dossier [`templates/`](../templates/).

| Fichier | Usage | Direction |
|---|---|---|
| [`import_notes_modele.csv`](../templates/import_notes_modele.csv) | Feuille de notes séquentielle Mode A | Export puis réimport |
| [`import_emargement_modele.csv`](../templates/import_emargement_modele.csv) | Cahier de textes et émargement hebdomadaire | Export puis réimport |
| [`import_eleves_modele.csv`](../templates/import_eleves_modele.csv) | Reprise de masse des élèves | Import |

### A5.1 Règles communes aux fichiers d'échange

| Réf | Règle |
|---|---|
| GA-01 | Encodage **UTF-8 avec BOM** pour le CSV (ouverture correcte dans Excel francophone sans manipulation). Lecture également tolérante au Windows-1252. |
| GA-02 | Séparateur détecté automatiquement parmi `;` `,` et tabulation. Le point-virgule est utilisé à l'export (convention Excel francophone). |
| GA-03 | Séparateur décimal : la **virgule** et le **point** sont tous deux acceptés en lecture. La virgule est utilisée à l'écriture. |
| GA-04 | La version XLSX ajoute : validation de cellule (nombre entre 0 et le barème), listes déroulantes pour les valeurs spéciales, protection des colonnes d'identification, feuille technique masquée portant le sceau HMAC, et feuille d'instructions. |
| GA-05 | Les colonnes d'identification (`MATRICULE`, `NOM`, `PRENOMS`) sont **protégées en écriture** dans la version XLSX. Le rapprochement à l'import se fait sur le matricule (RG-IMP-04). |
| GA-06 | Toute ligne dont le matricule est inconnu, dupliqué ou modifié est **isolée** et non importée ; elle figure au rapport pré-import avec son motif. |
| GA-07 | L'ordre des colonnes est libre à l'import : le rapprochement se fait sur les **en-têtes**, pas sur les positions. |
| GA-08 | Un fichier sans sceau valide est rejeté intégralement (RG-IMP-01), sauf pour le gabarit de reprise des élèves, qui n'est pas scellé par nature et fait donc l'objet d'un contrôle humain systématique avant validation. |
| GA-09 | Les lignes commençant par `#` sont des métadonnées et des instructions destinées à l'utilisateur : elles sont ignorées à l'import mais conservées à l'export pour que l'enseignant dispose du mode d'emploi sur la clé. |
| GA-10 | L'import est **atomique** : soit la totalité des lignes valides est intégrée après validation du rapport de contrôle, soit rien ne l'est. Aucun import partiel silencieux. |

---

## A6 — Matrice de traçabilité

La matrice complète (environ 420 lignes) est maintenue dans un classeur de suivi du projet. L'extrait ci-dessous en illustre la structure et couvre les exigences les plus critiques.

| Exigence | Intitulé abrégé | Module | Lot | Cas de test | Priorité |
|---|---|---|---|---|---|
| RG-101 / RG-102 | Matricule unique, immuable, transactionnel | M1 | L1 | CT-004 (concurrence), CT-029 | P1 |
| RG-107 | Détection de doublons d'élèves | M1 | L1 | recette JD-3 | P1 |
| RG-114 | Réinscription en masse | M1 | L1 | US-103 | P1 |
| RG-120 / RG-121 | Effectifs non bloquants, mutation sans perte de notes | M1 | L1, L3 | CT-028, CT-029 | P1 |
| RG-132 / RG-133 | Rang de dotation atomique, liste d'attente, promotion | M1 | L1 | CT-018, CT-019 | P1 |
| RG-204 / RG-211 | Échéancier et imputation automatique | M2 | L2 | A2.9, CT-032 | P1 |
| RG-212 | Numérotation séquentielle sans trou | M2 | L2 | CT-004 | P1 |
| RG-213 | Interdiction technique de suppression et de modification | M2 | L2 | CT-003 | P1 |
| RG-214 / RG-215 | Contre-passation motivée, validée par un tiers | M2 | L2 | CT-005 | P1 |
| RG-216 | Chaînage cryptographique des écritures | M2 | L0, L2 | CT-003, CI-11 | P1 |
| RG-230 / RG-236 | Arrêté avec écart justifié et contrôles de cohérence | M2 | L2 | US-203 | P1 |
| RG-302 | Bornage des notes dans les trois canaux | M3 | L3, L4 | CT-009 | P1 |
| RG-304 / RG-305 | Moyennes de matière et générale | M3 | L3 | A2.2, A2.3, CT-008 | P1 |
| RG-306 | Moyenne trimestrielle par la méthode officielle | M3 | L3 | A2.4 | P1 |
| RG-310 / RG-312 | Rang avec ex æquo, élèves non classés | M3 | L3 | A2.7, CT-007 | P1 |
| RG-320 / RG-322 | Verrouillage, déverrouillage par un tiers, recalcul en cascade | M3 | L3 | CT-012 | P1 |
| RG-340 à RG-343 | Conformité et bilinguisme du bulletin | M3 | L3 | A4.2 + validation direction | P1 |
| RG-347 | Archivage avec empreinte et réédition à l'identique | M3 | L3 | CT-030 | P1 |
| RG-IMP-01 à 09 | Contrôles d'intégrité à l'import Mode A | M3 | L4 | CT-010, CT-011 | P1 |
| RG-413 / RG-415 | Émargement et double validation des heures | M4 | L5 | CT-016 | P1 |
| RG-414 | Détection des anomalies d'heures | M4 | L5 | CI-08, CT-016 | P1 |
| RG-421 à RG-424 | Moteur de paie paramétrable, aucun taux codé | M4 | L5 | CT-015, A3.3 | P1 |
| RG-426 / RG-428 | Validation par un tiers, cycle validé immuable | M4 | L5, L7 | CT-017 | P1 |
| RG-504 / RG-505 | Appel rapide et notification du jour | M5 | L6 | CT-033, CT-023 | P1 |
| RG-516 | Bilan disciplinaire automatique sur bulletin | M5 | L6 | CT-024 | P1 |
| RG-601 | Piste d'audit universelle et chaînée | Transv. | L0 | EN-AUD-08 | P1 |
| RG-SOD-01 à 06 | Séparation des tâches | Transv. | L0 | CT-005, CT-017, CT-RBAC-01 | P1 |
| EN-OFF-01 | 100 % des fonctions hors ligne | Archi. | L0 | CT-001 | P1 |
| EN-PRN-01 / 05 | Impression thermique sans dialogue, file en cas d'incident | Archi. | L0, L2 | CT-006 | P1 |
| EN-RES-01 / 02 | Atomicité et durabilité en coupure | Archi. | L0 | CT-002 | P1 |
| EN-MB-06 / 09 | Concurrence et isolation du Mode B | Archi. | L4 | CT-013, CT-014 | P1 |
| EN-QR-02 / 04 | Signature et vérification hors ligne | Archi. | L3, L7 | CT-020, CT-021 | P1 |
| EN-SYN-03 / 04 | Idempotence et reprise au point d'arrêt | Archi. | L7 | CT-022 | P1 |
| EN-NOT-02 / 04 / 05 | File persistante, anti-doublon, plafond de coût | Archi. | L7 | CT-023 | P1 |
| EN-PWA-07 | Cloisonnement de l'espace Parents | Archi. | L7 | CT-025 | P1 |
| EN-SAV-03 / 04 | Vérification de restaurabilité, restauration guidée | Archi. | L0, L9 | CT-026 | P1 |
| IN-05 | Contrôleur d'intégrité et sceau quotidien | Innov. | L0, L8 | CT-003 | P1 |
| IN-10 | Poste de secours et promotion en Nœud Maître | Innov. | L8 | CT-027 | P1 |
| IN-03 | Détection d'anomalies de notes | Innov. | L8 | CT-031 | P1 |
| EN-PERF-01 à 13 | Cibles de performance | Transv. | L9 | CT-032, CT-033, CT-034 | P1 |

**Règle de gestion de la matrice** : toute exigence sans cas de test associé est considérée comme **non livrable**. Toute anomalie découverte en production donne lieu à l'ajout d'un cas de test dans JD-3 et à une ligne dans la matrice, ce qui interdit sa réapparition.

---

## A7 — Catalogue des états et documents imprimables

| Catégorie | Documents |
|---|---|
| **Scolarité** | Fiche d'inscription · carte scolaire · liste de classe (avec ou sans photos) · liste alphabétique par niveau · état des dossiers incomplets · certificat de scolarité · certificat de transfert · attestation de scolarité et de notes · fiche de renseignements · état des effectifs par classe, sexe et statut · bon de dotation · état de campagne de dotation · liste d'attente de dotation |
| **Finance** | Reçu thermique · reçu A5 de secours · reçu d'annulation · échéancier individuel · engagement de paiement · état des impayés par classe et par ancienneté · relance individuelle et convocation · bilan de caisse quotidien · arrêté de caisse · état des remises par motif · journal de caisse par période · état des recettes par poste de frais · certificat de non-redevance · bordereau de transfert au coffre ou à la banque · état des avoirs |
| **Pédagogie** | Bulletin séquentiel, trimestriel et annuel · relevé de notes · fiche de notes vierge pour saisie papier · liste de classe avec moyennes · palmarès de classe et de niveau · tableau d'honneur · procès-verbal de conseil de classe · récépissé de saisie · rapport de contrôle d'anomalies de notes · état de complétude de saisie · statistiques par matière et par classe · répartition des moyennes par tranche · fiche de suivi individuel pluriannuel · liste des candidats au BEPC · bordereau de candidature |
| **Ressources humaines** | Fiche de paie · livre de paie mensuel et annuel · état des cotisations sociales · état de l'impôt retenu · récapitulatif mensuel d'heures par agent · feuille d'émargement hebdomadaire · état des heures par matière et par classe · état de couverture du programme · contrat de travail · attestation et certificat de travail · état de paiement des salaires · échéancier d'avance ou de prêt |
| **Vie scolaire** | Feuille de présence journalière · état des absences par classe et par période · convocation de tuteur · notification de sanction · dossier disciplinaire individuel · procès-verbal de conseil de discipline · statistiques d'absentéisme · palmarès d'assiduité |
| **Pilotage et tutelle** | Tableau de bord du promoteur (export PDF) · rapport de rentrée · fiche de carte scolaire · état des effectifs pour la tutelle · évolution pluriannuelle des effectifs et des résultats · projection de trésorerie · ratio masse salariale sur recettes · rapport hebdomadaire de santé du système · export d'audit · registre des traitements de données personnelles |

**Exigence commune à tous les états** (RG-603) : en-tête officiel, titre, périmètre du filtre appliqué, date et heure d'extraction, identité de l'extracteur, pagination `page n / N`, et pour les documents officiels un QR Code ou un numéro de vérification. Tout état est exportable en PDF, XLSX et CSV, et toute extraction est journalisée.

---

**Retour** → [Index du CdCFT](../README.md)
