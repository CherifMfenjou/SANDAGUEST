# Chapitre 2 — Architecture applicative détaillée

## 2.1 Vue d'ensemble

### 2.1.1 Principe fondateur : le « Nœud Maître d'Établissement »

L'architecture refuse le modèle classique client-serveur hébergé, inadapté au contexte. Elle repose sur un **Nœud Maître** installé sur le PC d'administration, qui est simultanément :

1. une **application de bureau** pour le personnel administratif ;
2. un **serveur web local** (`localhost` + interface Wi-Fi hébergée) pour la saisie enseignante en Mode B ;
3. une **base de données autonome** détenant la vérité métier de l'établissement ;
4. un **agent de synchronisation** opportuniste vers le Cloud ;
5. un **pilote matériel** pour les imprimantes thermique et bureautique.

Le Cloud n'est **jamais** dans le chemin critique d'une opération de gestion. Il est un **miroir de diffusion** (portails mobiles, sauvegarde, notifications), alimenté par le Nœud Maître.

```
                          ┌───────────────────────────────────────────────┐
                          │         COLLÈGE — SITE DE NSANDAMOUN          │
                          │                                               │
   Imprimante             │   ┌─────────────────────────────────────────┐ │
   thermique 80mm ◄───────┼───┤        NŒUD MAÎTRE (PC Admin)           │ │
   (ESC/POS, USB)         │   │                                         │ │
                          │   │  ┌───────────────────────────────────┐  │ │
   Imprimante A4   ◄──────┼───┤  │  UI Desktop (coquille native)     │  │ │
   (bulletins, états)     │   │  ├───────────────────────────────────┤  │ │
                          │   │  │  Noyau métier (règles, calculs)   │  │ │
                          │   │  ├───────────────────────────────────┤  │ │
   Poste dédié Mode C ────┼──►│  │  Serveur HTTP local (Kestrel)     │  │ │
   (session restreinte)   │   │  ├───────────────────────────────────┤  │ │
                          │   │  │  Base locale chiffrée (SQLite)    │  │ │
   Clé USB Mode A  ◄─────►│   │  │  + Journal d'événements (outbox)  │  │ │
   (Excel/CSV scellés)    │   │  ├───────────────────────────────────┤  │ │
                          │   │  │  Agent de synchronisation         │  │ │
                          │   │  │  Service d'impression             │  │ │
                          │   │  │  Ordonnanceur de tâches           │  │ │
                          │   │  └───────────────────────────────────┘  │ │
                          │   └──────────────┬──────────┬───────────────┘ │
                          │                  │          │                 │
                          │      Hotspot Wi-Fi hébergé  │                 │
                          │      (Mode B, sans routeur)  │                 │
                          │           │  │  │            │                 │
                          │      ┌────▼┐┌▼──┐┌▼───┐      │                 │
                          │      │Tél. ││Tab││PC  │      │                 │
                          │      │ens. ││ens││ens.│      │                 │
                          │      └─────┘└───┘└────┘      │                 │
                          └──────────────────────────────┼─────────────────┘
                                                         │
                                       Fenêtre de synchronisation
                                       (4G partagée / modem USB)
                                       HTTPS, différentiel compressé
                                                         │
                          ┌──────────────────────────────▼─────────────────┐
                          │              CLOUD (miroir de diffusion)        │
                          │  API de synchronisation · PostgreSQL            │
                          │  Stockage objets (PDF, sauvegardes chiffrées)   │
                          │  Passerelle SMS / WhatsApp · Service QR         │
                          └───────┬───────────────────────────────┬─────────┘
                                  │                               │
                      ┌───────────▼──────────┐       ┌────────────▼─────────┐
                      │  PWA Promoteur       │       │  PWA Parents         │
                      │  (KPI, validations)  │       │  (solde, bulletins)  │
                      └──────────────────────┘       └──────────────────────┘
                                                                  ▲
                                                     SMS / WhatsApp│
                                                     (reçus, absences, bulletins)
```

### 2.1.2 Décomposition en composants et responsabilités

| Réf | Composant | Responsabilité unique | Hébergement |
|---|---|---|---|
| CMP-01 | `NG.Desktop.Shell` | Coquille native : fenêtre, menus, raccourcis clavier, gestion du cycle de vie, mode plein écran caisse | PC Admin |
| CMP-02 | `NG.Core.Domain` | Noyau métier pur : règles de gestion, calculs de moyennes/rangs, moteur de paie, moteur de facturation. **Sans aucune dépendance à l'infrastructure** (testable unitairement à 100 %) | Partagé (Desktop + Cloud) |
| CMP-03 | `NG.Core.Data` | Persistance, migrations de schéma, transactions, journal d'événements, chaînage cryptographique | PC Admin |
| CMP-04 | `NG.LocalServer` | Serveur HTTP/HTTPS local servant l'interface de saisie enseignante (Mode B) et l'API locale | PC Admin |
| CMP-05 | `NG.Sync.Agent` | Détection de connectivité, négociation de session de synchronisation, envoi/réception différentiels, résolution de conflits, reprise sur coupure | PC Admin |
| CMP-06 | `NG.Print.Service` | Impression directe : ESC/POS (reçus) et rendu PDF vectoriel (bulletins, états) — **sans boîte de dialogue** | PC Admin |
| CMP-07 | `NG.Exchange` | Génération et lecture des classeurs scellés Mode A (export/import USB), contrôles d'intégrité | PC Admin |
| CMP-08 | `NG.Backup` | Sauvegardes locales, rotation, chiffrement, vérification de restaurabilité | PC Admin |
| CMP-09 | `NG.Cloud.Api` | API de synchronisation, authentification des nœuds, stockage, génération d'URL de vérification QR | Cloud |
| CMP-10 | `NG.Pwa.Promoteur` | Tableau de bord décisionnel et validations à distance | Cloud (PWA) |
| CMP-11 | `NG.Pwa.Parent` | Espace parents : solde, historique, bulletins PDF | Cloud (PWA) |
| CMP-12 | `NG.Notify` | File de notifications SMS/WhatsApp, gabarits, anti-doublon, plafonnement de coût | Cloud |
| CMP-13 | `NG.Analytics` | Moteur d'indicateurs et de scores (impayés, décrochage, anomalies de notes) | PC Admin (calcul) + Cloud (diffusion) |

### 2.1.3 Choix technologiques et justification

| Couche | Technologie retenue | Justification dans ce contexte | Alternative écartée |
|---|---|---|---|
| Plateforme Desktop | **.NET 8 (C#)**, publication *self-contained single-file* | Un seul exécutable sans installation de runtime ; empreinte mémoire faible (~150 Mo) ; intégration Windows natives (imprimantes, hotspot, services) de premier ordre ; démarrage < 4 s sur machine modeste | Electron (empreinte 300–500 Mo, gourmand en RAM sur un PC unique partagé) |
| Interface Desktop | **WPF** (ou Avalonia si portabilité Linux souhaitée) pour la coquille, **WebView2 + React/Vite** pour les écrans riches partagés avec le Mode B | Écrit **une seule fois** les écrans de saisie, réutilisés en Desktop et en navigateur enseignant : gain majeur de coût et de cohérence | Deux interfaces distinctes (doublement du coût de maintenance) |
| Serveur local | **ASP.NET Core Kestrel** embarqué dans le processus Desktop | Aucun serveur web à installer/administrer ; démarrage et arrêt pilotés par l'application ; HTTPS local possible avec certificat auto-généré | IIS / Apache (installation et administration hors de portée de l'utilisateur) |
| Base locale | **SQLite 3** en mode **WAL**, chiffrée via **SQLCipher** (AES-256) | Fichier unique donc sauvegardable/copiable ; zéro administration ; extrêmement résistant aux coupures avec la bonne configuration ; performant jusqu'à plusieurs millions de lignes — très au-delà du besoin | PostgreSQL local (service à administrer, sauvegarde plus complexe, surdimensionné) |
| ORM / accès données | **EF Core 8** pour le CRUD + **Dapper** pour les requêtes de reporting | Productivité sur le modèle, contrôle fin des requêtes lourdes (rangs, bilans) | ORM unique (compromis inutile) |
| Génération PDF | **QuestPDF** (rendu vectoriel, licence communautaire) | PDF vectoriel léger et net, maîtrise totale de la maquette du bulletin MINESEC, aucun moteur externe ni dépendance navigateur | HTML→PDF via Chromium (poids, polices, rendu non déterministe) |
| Impression thermique | **Écriture RAW ESC/POS** directement sur le port/spouleur de l'imprimante | Suppression totale des boîtes de dialogue ; impression en < 2 s ; contrôle du massicot, du gras, du QR Code natif | Impression via pilote Windows générique (dialogues, mise en page imprévisible) |
| Front mobile | **PWA React + Vite**, `Workbox` pour le cache, installable sur écran d'accueil | Pas de publication sur store, mise à jour immédiate, fonctionne sur téléphones d'entrée de gamme, consulte hors ligne les données déjà chargées | Application native (coût, mise à jour, fragmentation Android) |
| Cloud | **API ASP.NET Core** + **PostgreSQL 16** + stockage objets compatible S3 | Réutilise `NG.Core.Domain` (mêmes règles, zéro divergence de calcul) ; coût mensuel maîtrisé (VPS modeste suffisant) | Architecture serverless (complexité et coût imprévisible) |
| Format d'échange Mode A | **XLSX** (protégé, avec validation de cellules) et **CSV UTF-8 avec BOM** en secours | XLSX offre bornage et listes déroulantes native côté enseignant ; le CSV garantit l'ouverture sur n'importe quel poste vétuste | CSV seul (aucun garde-fou de saisie) |
| Tests | xUnit + FluentAssertions (unitaire), Testcontainers (intégration), Playwright (E2E PWA et Mode B) | Couverture du noyau métier critique (calculs financiers et pédagogiques) | — |

> **Alternative acceptable** si l'équipe de développement est spécialisée JavaScript : `Tauri (Rust) + React + better-sqlite3 + Fastify embarqué`. L'architecture logique du présent document reste valide sans modification ; seuls les noms de briques changent. Le choix .NET est cependant recommandé pour l'intégration matérielle Windows et la robustesse des calculs décimaux.

---

## 2.2 Application Desktop principale (Offline-First)

### 2.2.1 Exigences de fonctionnement hors ligne

| Réf | Exigence |
|---|---|
| EN-OFF-01 | L'application démarre, s'authentifie et donne accès à **100 % des fonctions métier** sans aucune connexion réseau, sans message d'avertissement bloquant. |
| EN-OFF-02 | Aucun appel réseau **synchrone** dans un flux utilisateur. Toute communication distante est déléguée à `NG.Sync.Agent` en arrière-plan. |
| EN-OFF-03 | L'état de connectivité est indiqué par un **unique témoin visuel discret** (vert = synchronisé, orange = en attente de synchronisation, gris = hors ligne) avec le compteur d'opérations en attente. Jamais de fenêtre modale. |
| EN-OFF-04 | Les ressources nécessaires à l'impression (polices, logo, maquettes, en-têtes officiels) sont embarquées localement. Un bulletin est imprimable en cave sans réseau. |
| EN-OFF-05 | Le fonctionnement dégradé n'existe pas : le mode hors ligne **est** le mode nominal. |

### 2.2.2 Structure de l'interface Desktop

| Zone | Contenu |
|---|---|
| Bandeau supérieur | Nom de l'établissement, année scolaire active, séquence active, utilisateur connecté, témoin de synchronisation, témoin d'imprimante, heure |
| Navigation latérale | 8 entrées : **Tableau de bord · Élèves · Caisse · Notes & Bulletins · Personnel & Paie · Vie scolaire · Emploi du temps · Paramètres** |
| Zone de travail | Écran actif, avec fil d'Ariane et bouton d'aide contextuelle (F1) |
| Barre d'état | Dernière sauvegarde, espace disque, nombre de notifications en file, raccourcis clavier de l'écran courant |
| Palette de commandes | `Ctrl+K` : recherche universelle (élève, reçu, personnel, action) — permet d'atteindre toute fonction sans souris |

### 2.2.3 Raccourcis clavier normalisés (exigence de productivité)

Le personnel de caisse doit pouvoir travailler **sans souris** en période de rentrée.

| Raccourci | Action |
|---|---|
| `F1` | Aide contextuelle de l'écran |
| `F2` | Nouvel encaissement |
| `F3` | Recherche élève (matricule, nom, téléphone du tuteur) |
| `F4` | Nouvelle inscription |
| `F5` | Réimprimer le dernier reçu |
| `F6` | Saisie rapide des absences du jour |
| `F8` | Arrêté / bilan de caisse du jour |
| `F9` | Déclencher une tentative de synchronisation |
| `Ctrl+K` | Palette de commandes universelle |
| `Ctrl+S` | Valider et enregistrer le formulaire courant |
| `Échap` | Annuler la saisie en cours (avec confirmation si données saisies) |
| `Ctrl+P` | Imprimer le document affiché |

### 2.2.4 Gestion matérielle directe

#### Imprimante thermique 80 mm — reçus

| Réf | Exigence |
|---|---|
| EN-PRN-01 | Impression par envoi **RAW ESC/POS** au spouleur nommé, sans boîte de dialogue, sans aperçu, sans confirmation. Un encaissement validé = un reçu qui sort. |
| EN-PRN-02 | Délai maximal entre validation et début d'impression : **2 secondes**. |
| EN-PRN-03 | Le contenu du reçu (Annexe `docs/08` §5.1) est composé côté application : en-tête établissement, numéro de reçu, date/heure, élève + matricule + classe, détail des postes réglés, montant en chiffres **et en lettres**, solde restant, échéance suivante, nom du caissier, QR Code de vérification, pied de page avec mention « Reçu à conserver ». |
| EN-PRN-04 | **Double exemplaire** paramétrable (souche établissement + exemplaire parent) avec massicot automatique entre les deux. |
| EN-PRN-05 | Détection d'incident (imprimante hors ligne, absence de papier) : l'encaissement **reste validé et enregistré** ; le reçu entre dans une file d'impression locale réimprimable en un clic. Jamais de perte d'écriture pour cause d'imprimante. |
| EN-PRN-06 | Toute réimpression est marquée `DUPLICATA` avec numéro d'ordre de réimpression et est journalisée (qui, quand, pourquoi). |
| EN-PRN-07 | Test d'imprimante disponible dans les Paramètres, avec impression d'un motif de contrôle (largeur, densité, QR, massicot). |
| EN-PRN-08 | Support du repli : si aucune imprimante thermique n'est disponible, génération d'un reçu A5 PDF sur l'imprimante bureautique, avec conservation du même numéro de reçu. |

#### Imprimante bureautique A4 — bulletins et états

| Réf | Exigence |
|---|---|
| EN-PRN-10 | Impression par lot sans interaction : « imprimer les 62 bulletins de la 5ᵉ A » produit un travail d'impression unique, avec barre de progression et reprise possible à la page N en cas de bourrage. |
| EN-PRN-11 | Rendu **vectoriel** : texte sélectionnable, poids cible ≤ 120 Ko par bulletin, lisible en impression noir et blanc sur papier ordinaire (pas de fond coloré massif consommant l'encre). |
| EN-PRN-12 | Paramétrage par document : imprimante cible, recto/verso, nombre de copies, bac, marges — mémorisés par type de document et par poste. |
| EN-PRN-13 | Chaque édition officielle est archivée en PDF dans le dépôt local (`/documents/AAAA-AAAA/type/`) avec son empreinte SHA-256, pour réédition strictement identique. |
| EN-PRN-14 | Filigrane automatique `BROUILLON — NON OFFICIEL` sur toute édition antérieure au verrouillage des notes ou à la validation du conseil de classe. |

### 2.2.5 Résilience aux coupures de courant

| Réf | Mécanisme |
|---|---|
| EN-RES-01 | SQLite configuré en `journal_mode=WAL`, `synchronous=FULL`, `foreign_keys=ON`, `busy_timeout=5000`. Compromis assumé : léger coût en écriture contre garantie de durabilité. |
| EN-RES-02 | Toute opération métier composite (encaissement + reçu + échéancier + notification) est exécutée dans **une transaction unique**. Il n'existe pas d'état intermédiaire persistant. |
| EN-RES-03 | Au démarrage, contrôle d'intégrité automatique (`PRAGMA quick_check`) et vérification de continuité du chaînage des écritures financières. Anomalie → écran de diagnostic guidé et proposition de restauration. |
| EN-RES-04 | Sauvegarde locale automatique : à chaque fermeture de session, à l'arrêté de caisse quotidien, et toutes les 30 minutes en cas d'activité (snapshot `VACUUM INTO`, non bloquant). |
| EN-RES-05 | Les brouillons de formulaires longs (fiche d'inscription, grille de notes) sont persistés localement toutes les 20 secondes ; après coupure, l'utilisateur retrouve sa saisie à l'ouverture (« reprise de brouillon »). |
| EN-RES-06 | Préconisation d'un onduleur (PR-02) accompagnée d'une détection d'alimentation sur batterie : en cas de bascule sur ASI, l'application affiche un bandeau et force une sauvegarde immédiate. |

---

## 2.3 Collecte des notes et quotas : architecture tri-mode sans routeur

### 2.3.1 Principe de convergence

Les trois modes sont des **portes d'entrée différentes vers le même service métier** `SaisieNotesService`. Les règles de validation, de bornage, de traçabilité et de verrouillage sont **identiques** quel que soit le canal. Aucune règle n'est dupliquée ni relâchée dans un mode.

```
  Mode A (USB/XLSX) ─┐
  Mode B (Hotspot)  ─┼──►  Validateur commun  ──►  SaisieNotesService  ──►  Base locale
  Mode C (Poste)    ─┘     (bornage, intégrité,     (verrouillage,          + Journal d'audit
                            authenticité, doublons)   audit, recalcul)
```

Chaque note enregistrée porte obligatoirement son **canal d'origine** (`MODE_A`, `MODE_B`, `MODE_C`, `ADMIN`), l'identité du saisisseur et l'horodatage — information reportée dans la piste d'audit et exploitable pour le contrôle qualité.

### 2.3.2 Mode A — Export / Import par clé USB (classeurs scellés)

**Cas d'usage** : enseignant sans smartphone, présent ponctuellement, ou préférant travailler chez lui au calme.

#### Flux nominal

| Étape | Acteur | Action | Contrôle système |
|---|---|---|---|
| A1 | Censeur | Sélectionne séquence + enseignant (ou classe/matière) → « Générer les fiches de notes » | Vérifie que la séquence est ouverte et l'affectation valide |
| A2 | Système | Produit un classeur XLSX par couple (classe × matière) dans un dossier daté sur la clé USB | Pré-remplit matricules, noms, prénoms triés alphabétiquement ; colonnes de notes vides |
| A3 | Système | **Scelle** le classeur : feuille technique masquée contenant `id_lot`, `id_classe`, `id_matiere`, `id_sequence`, `empreinte_liste_eleves` (SHA-256), `signature HMAC-SHA256` | Le sceau rend toute altération structurelle détectable |
| A4 | Enseignant | Emporte la clé, saisit les notes hors ligne dans Excel / LibreOffice / WPS | Validation de cellule Excel : nombre, 0–20, pas plus de 2 décimales ; `ABS` accepté pour absent ; listes déroulantes pour appréciations |
| A5 | Enseignant | Rapporte la clé au secrétariat | — |
| A6 | Secrétaire/Censeur | « Importer les fiches » → sélection du dossier | Détection automatique de tous les classeurs à importer |
| A7 | Système | Contrôle d'intégrité en 9 points (ci-dessous) puis affiche un **rapport pré-import** | Aucune écriture en base avant validation humaine du rapport |
| A8 | Censeur | Valide l'import (globalement ou ligne à ligne pour les lignes en anomalie) | Écriture transactionnelle, journalisation, marquage du lot comme consommé |
| A9 | Système | Marque le lot `CONSOMME` et archive le classeur source avec son empreinte | Un lot consommé ne peut pas être réimporté (anti-double saisie) |

#### Contrôles d'intégrité à l'import (RG-IMP)

| Réf | Contrôle | Comportement en cas d'échec |
|---|---|---|
| RG-IMP-01 | Signature HMAC du sceau valide | **Rejet total** du fichier : « fiche non authentique ou modifiée structurellement » |
| RG-IMP-02 | Le lot correspond à une séquence encore **ouverte** | Rejet avec message explicite : séquence clôturée |
| RG-IMP-03 | Le lot n'a pas déjà été consommé | Rejet, avec renvoi vers la procédure de correction (Mode B/C ou nouvelle génération autorisée par le censeur) |
| RG-IMP-04 | L'empreinte de la liste d'élèves correspond (aucune ligne ajoutée, supprimée ou réordonnée) | Passage en mode **rapprochement par matricule** ; les matricules inconnus sont isolés et non importés |
| RG-IMP-05 | Chaque note est numérique, `0 ≤ note ≤ bareme` (20 par défaut), maximum 2 décimales | Ligne marquée en anomalie, note non importée, motif affiché |
| RG-IMP-06 | Les valeurs non numériques autorisées sont limitées à `ABS` (absent non justifié), `ABJ` (absent justifié), `DISP` (dispensé), vide (non noté) | Toute autre valeur → anomalie |
| RG-IMP-07 | Aucun doublon de matricule dans le classeur | Rejet du fichier |
| RG-IMP-08 | Détection d'anomalies statistiques (colonne entièrement identique, > 40 % de notes identiques, moyenne de classe < 4 ou > 18, écart-type nul) | **Avertissement non bloquant**, signalé au censeur pour contrôle (voir `docs/04` §4.3) |
| RG-IMP-09 | Cohérence du taux de remplissage : si < 50 % des élèves sont notés, demande de confirmation explicite | Confirmation requise |

#### Exigences techniques Mode A

| Réf | Exigence |
|---|---|
| EN-MA-01 | Compatibilité de lecture : `.xlsx` (Excel 2007+), `.xls` (legacy), `.csv` UTF-8 et Windows-1252, séparateurs `,` `;` et tabulation, détectés automatiquement. |
| EN-MA-02 | Tolérance de robustesse : l'import fonctionne même si l'enseignant a renommé le fichier, l'a converti en CSV, ou a ajouté des couleurs / commentaires. Seules l'altération des matricules et la suppression de la feuille technique sont bloquantes. |
| EN-MA-03 | Le dossier exporté contient un fichier `LISEZ-MOI.txt` d'une page, en français, expliquant la procédure de saisie en 6 étapes, plus un fichier `LISTE_LOTS.csv` récapitulatif pour le secrétariat. |
| EN-MA-04 | Un **bordereau de remise** imprimable (thermique ou A4) accompagne chaque remise de clé : liste des lots confiés, date, signature de l'enseignant. Il constitue la preuve de transmission. |
| EN-MA-05 | Le même mécanisme s'applique aux **quotas horaires** : export d'un classeur d'émargement hebdomadaire pré-rempli d'après l'emploi du temps, réimport avec contrôle des heures déclarées contre les heures planifiées. |
| EN-MA-06 | Durée cible d'un import complet de 12 classeurs (≈ 700 notes) : **≤ 30 secondes**, rapport inclus. |

### 2.3.3 Mode B — Hotspot direct du PC (point d'accès Windows)

**Cas d'usage** : journée de saisie collective organisée au collège ; 5 à 15 enseignants saisissent simultanément depuis leurs téléphones ou un PC portable, sans aucun routeur et sans Internet.

#### Mise en œuvre technique

| Réf | Exigence |
|---|---|
| EN-MB-01 | L'activation du point d'accès est déclenchée **depuis l'application** (bouton « Ouvrir la session de saisie »), qui pilote le partage de connexion Windows (`Windows.Networking.NetworkOperators.NetworkOperatorTetheringManager`), avec repli documenté sur `netsh wlan set hostednetwork` selon la carte Wi-Fi. |
| EN-MB-02 | Le SSID et la clé WPA2 sont générés/paramétrables (ex. SSID `CPB-NSANDAMOUN`, clé tournante par session), **affichés en grand à l'écran et imprimables** pour affichage en salle des professeurs. |
| EN-MB-03 | Le serveur local écoute sur l'IP de l'interface hébergée, port **8443 (HTTPS)** avec certificat auto-signé embarqué + port **8080 (HTTP)** pour compatibilité maximale des vieux navigateurs. |
| EN-MB-04 | Accès par une **adresse mémorisable** : mise en place d'un résolveur DNS local minimal + réponse *captive portal*, afin que `http://notes.cpb` ou `http://192.168.137.1:8080` aboutisse. Un **QR Code de connexion** (SSID + clé, puis URL) est imprimé pour éviter toute saisie manuelle. |
| EN-MB-05 | L'interface de saisie est une **PWA légère** : ≤ 400 Ko au premier chargement, mise en cache offline ; une fois chargée, l'enseignant peut saisir même si le Wi-Fi décroche, et la synchronisation locale reprend au retour. |
| EN-MB-06 | Concurrence : 20 connexions simultanées supportées ; verrou optimiste par cellule (classe × matière × séquence × élève × évaluation) ; en cas de conflit, la dernière écriture d'un même auteur gagne, une écriture d'un autre auteur déclenche un avertissement explicite. |
| EN-MB-07 | Session de saisie **bornée dans le temps** : ouverture/fermeture explicites par le censeur, avec heure de fin par défaut. À la fermeture, le point d'accès est désactivé et le serveur cesse d'écouter. |
| EN-MB-08 | Journal de session : liste horodatée des connexions (matricule enseignant, appareil, IP, notes saisies, durée). Imprimable comme **feuille de présence de la session de saisie**. |
| EN-MB-09 | Isolation : l'interface Mode B n'expose **que** les points d'API de saisie de notes, d'émargement et de consultation de ses propres classes. Aucune route de caisse, de paie ou d'administration n'est routable depuis le hotspot (séparation par pipeline d'autorisation distinct + liste blanche d'endpoints). |
| EN-MB-10 | Aucun accès Internet n'est fourni aux appareils connectés (pas de routage NAT sortant), afin de préserver le forfait de données et d'éviter tout usage détourné. |

#### Ergonomie de l'écran de saisie enseignant (Mode B)

- Liste verticale des élèves, une ligne par élève : **matricule · nom · champ note**.
- **Pavé numérique natif** appelé automatiquement (`inputmode="decimal"`), validation à la volée, passage au suivant par `Entrée` / bouton « Suivant ».
- Boutons rapides `ABS`, `ABJ`, `DISP` sous le champ.
- Compteur permanent en tête : « 34 / 58 notes saisies · moyenne provisoire 11,42 · reste 24 ».
- Enregistrement **automatique** à chaque note (pas de bouton « Enregistrer » global à risque).
- Bandeau de fin : « Toutes les notes sont saisies » + bouton « **Je clôture et je soumets** » → passe la fiche au statut `SOUMISE`, la rendant non modifiable par l'enseignant (mais toujours corrigible par le censeur).
- Mode « grande police » et fort contraste (usage en extérieur / vieux écrans).

### 2.3.4 Mode C — Poste dédié / session restreinte

**Cas d'usage** : l'enseignant passe au secrétariat 10 minutes et saisit directement sur une machine de l'établissement.

| Réf | Exigence |
|---|---|
| EN-MC-01 | Mode **kiosque** : ouverture d'une fenêtre plein écran verrouillée, sans accès au système d'exploitation, sans navigation vers d'autres écrans applicatifs. |
| EN-MC-02 | Authentification simplifiée : matricule enseignant + code d'accès à 6 caractères (ou badge QR de l'enseignant scanné/présenté à la webcam). |
| EN-MC-03 | Le périmètre affiché est strictement limité aux affectations de l'enseignant, pour la séquence ouverte. |
| EN-MC-04 | **Déconnexion automatique après 3 minutes d'inactivité** et à la clôture de la fiche, pour éviter qu'un enseignant saisisse sous l'identité du précédent. |
| EN-MC-05 | À la sortie, proposition d'impression immédiate d'un **récépissé de saisie** (thermique) : classe, matière, séquence, nombre de notes, moyenne de classe, horodatage, empreinte courte de contrôle. Preuve matérielle pour l'enseignant. |
| EN-MC-06 | Le Mode C est utilisable sur le PC d'administration lui-même (session applicative restreinte) ou sur un second PC connecté au hotspot, sans différence fonctionnelle. |

### 2.3.5 Tableau comparatif et politique d'usage

| Critère | Mode A (USB) | Mode B (Hotspot) | Mode C (Poste dédié) |
|---|---|---|---|
| Matériel requis côté enseignant | Aucun (PC personnel ou cybercafé) | Téléphone ou PC | Aucun |
| Connectivité requise | Aucune | Wi-Fi local, sans Internet | Aucune |
| Latence de mise à disposition des notes | Différée (retour de la clé) | Immédiate | Immédiate |
| Risque d'erreur de saisie | Moyen (hors contrôle temps réel) | Faible (contrôle à la volée) | Faible |
| Risque de perte de support | Réel (clé USB) | Nul | Nul |
| Charge pour le secrétariat | Élevée (imports à traiter) | Faible | Moyenne (accueil) |
| Effort de développement | Moyen | Élevé | Faible (réutilise B) |
| **Usage recommandé** | Enseignants éloignés / vacataires occasionnels | **Canal principal** : journée de saisie organisée en fin de séquence | Retardataires, corrections ponctuelles, rattrapages |

> **Recommandation de conduite du changement** : institutionnaliser une « **Journée de saisie** » en fin de chaque séquence (Mode B) et limiter le Mode A aux cas justifiés. Cela réduit la charge du secrétariat et supprime le risque de clé USB perdue.

---

## 2.4 Portails mobiles (PWA) et notifications

### 2.4.1 PWA Promoteur — tableau de bord décisionnel

| Réf | Exigence |
|---|---|
| EN-PWP-01 | Indicateurs financiers du jour et cumulés : encaissements du jour (par poste : pension, APEE, frais annexes), solde théorique de caisse, écart de caisse constaté au dernier arrêté, encaissements des 7 et 30 derniers jours (courbe). |
| EN-PWP-02 | Indicateurs de recouvrement : total facturé / encaissé / restant dû par niveau et par classe, taux de recouvrement, liste des 20 plus gros impayés, nombre d'élèves à jour vs en retard, projection de trésorerie à 30/60/90 jours. |
| EN-PWP-03 | Indicateurs pédagogiques et RH : volume d'heures dispensées par enseignant sur le mois, heures planifiées vs réalisées, taux de couverture du programme, coût horaire moyen, masse salariale prévisionnelle du mois. |
| EN-PWP-04 | Indicateurs de vie scolaire : effectif présent du jour, taux d'absentéisme par classe, élèves en alerte de décrochage, sanctions du mois. |
| EN-PWP-05 | **Validations à distance** : approbation ou refus d'un cycle de paie, d'une contre-passation, d'une remise de frais, d'une dépense exceptionnelle — avec justification obligatoire, confirmation par code PIN, et notification en retour au demandeur. |
| EN-PWP-06 | Fonctionnement hors ligne : dernier instantané consulté disponible sans réseau, avec **affichage explicite de la fraîcheur** (« Données arrêtées au 14/09 à 18h07 »). Aucune donnée présentée comme temps réel si elle ne l'est pas. |
| EN-PWP-07 | Export de tout tableau en PDF ou en image partageable (usage WhatsApp du promoteur). |
| EN-PWP-08 | Alertes poussées configurables : encaissement du jour hors plage attendue, écart de caisse non nul, chute du taux de présence, absence de synchronisation depuis plus de 48 h. |

### 2.4.2 PWA Parents — espace famille

| Réf | Exigence |
|---|---|
| EN-PWA-01 | Un compte tuteur regroupe **tous ses enfants** de l'établissement ; bascule d'un enfant à l'autre en un geste. |
| EN-PWA-02 | Écran « Scolarité » : montant total dû pour l'année, ventilation par poste, total versé, **solde restant**, échéancier avec dates et statut (réglé / à venir / en retard). |
| EN-PWA-03 | Écran « Versements » : historique chronologique, chaque ligne ouvrant le **reçu numérique** (PDF) réimprimable, avec son numéro et son QR Code. |
| EN-PWA-04 | Écran « Bulletins » : bulletins des séquences et trimestres publiés, téléchargeables en PDF officiel avec QR Code. Un bulletin n'apparaît **qu'après publication explicite** par le censeur. |
| EN-PWA-05 | Écran « Vie scolaire » : absences, retards, sanctions, avec motif et justification, et relevé des observations du professeur titulaire. |
| EN-PWA-06 | Écran « Établissement » : contacts, calendrier scolaire, dates des séquences, communiqués de la direction, devise et informations pratiques. |
| EN-PWA-07 | Règle de confidentialité stricte : **aucun rang, aucune note d'un autre élève, aucune moyenne nominative d'autrui n'est accessible**. Les statistiques de classe sont anonymes (moyenne, min, max de la classe). |
| EN-PWA-08 | Poids maximal du premier chargement : **≤ 500 Ko** ; consultation d'un solde : **≤ 1 requête, ≤ 15 Ko**. Contrainte forte pour les forfaits de données limités. |
| EN-PWA-09 | Accessibilité : interface utilisable sur écran de 4,5 pouces, contrastes conformes WCAG AA, libellés explicites pour parents peu alphabétisés en français technique, icônes doublées de texte. |
| EN-PWA-10 | Option « demande de rendez-vous » et « signalement d'un versement non pris en compte » : crée une tâche à traiter par le secrétariat au prochain cycle de synchronisation. |

### 2.4.3 Vérification d'authenticité par QR Code

| Réf | Exigence |
|---|---|
| EN-QR-01 | Chaque document officiel (reçu, bulletin, certificat) porte un QR Code contenant une URL courte du type `https://verif.cpb-nsandamoun.cm/v/{type}/{id}/{signature_tronquée}`. |
| EN-QR-02 | La signature est une **signature numérique Ed25519** produite par la clé privée du nœud de l'établissement, calculée sur un condensé canonique des données essentielles du document (type, numéro, élève, montant ou moyennes, date). |
| EN-QR-03 | **Vérification en ligne** : la page publique affiche un verdict clair — document authentique (avec les données essentielles), document non trouvé, ou données ne correspondant pas. Elle n'expose aucune donnée personnelle superflue. |
| EN-QR-04 | **Vérification hors ligne** : l'application Desktop peut vérifier un QR Code présenté (webcam ou saisie du code court) en validant la signature avec la clé publique locale, sans réseau. Indispensable pour contrôler un reçu présenté par un parent lorsque Internet est absent. |
| EN-QR-05 | La clé privée de signature est stockée chiffrée, protégée par le secret du nœud, et n'est **jamais** transmise au Cloud. Procédure de rotation documentée avec conservation des clés publiques historiques pour vérifier les documents anciens. |

### 2.4.4 Notifications SMS / WhatsApp

| Réf | Exigence |
|---|---|
| EN-NOT-01 | Déclencheurs automatiques : (a) encaissement enregistré, (b) absence non justifiée du jour, (c) publication des bulletins, (d) échéance de pension à J-5 puis J+3 de retard, (e) sanction disciplinaire, (f) communiqué de la direction, (g) paie validée (au personnel). |
| EN-NOT-02 | Architecture en file d'attente : les notifications sont produites **hors ligne** dans une file locale, puis expédiées lors de la fenêtre de synchronisation par `NG.Notify`. Aucune notification n'est perdue pour absence de réseau. |
| EN-NOT-03 | Gabarits paramétrables par la direction, bilingues, avec variables (`{nom_eleve}`, `{montant}`, `{solde}`, `{classe}`, `{date}`, `{numero_recu}`). Prévisualisation avant activation ; comptage des caractères et du nombre de SMS facturés. |
| EN-NOT-04 | Anti-doublon et regroupement : une seule notification par tuteur et par type et par jour ; les absences de plusieurs enfants sont regroupées en un message. |
| EN-NOT-05 | **Plafond de coût** : budget mensuel paramétrable en FCFA ; à 80 % du plafond, alerte au promoteur ; à 100 %, seules les notifications marquées `CRITIQUE` sont expédiées. |
| EN-NOT-06 | Heures de silence paramétrables (par défaut 21 h → 06 h) ; les messages produits dans cette plage sont différés. |
| EN-NOT-07 | Priorité de canal configurable : WhatsApp d'abord (coût réduit, accusé de lecture) avec repli automatique en SMS si non délivré sous 30 minutes ou si le numéro n'est pas sur WhatsApp. |
| EN-NOT-08 | Journal de notification : état (`EN_FILE`, `ENVOYE`, `DELIVRE`, `ECHEC`, `ABANDONNE`), horodatages, coût unitaire, motif d'échec, nombre de tentatives (3 maximum avec temporisation exponentielle). |
| EN-NOT-09 | Désinscription : un tuteur peut refuser les notifications non critiques (mot-clé `STOP`) ; le refus est respecté et journalisé. Les notifications de nature financière et de sécurité restent envoyées. |
| EN-NOT-10 | Abstraction du fournisseur : interface `IPasserelleMessage` avec implémentations interchangeables (agrégateur SMS camerounais, opérateur, WhatsApp Business Cloud API). Aucun verrouillage fournisseur ; bascule par paramétrage. |

---

## 2.5 Moteur de synchronisation

### 2.5.1 Modèle de synchronisation retenu

**Maître autoritaire unique avec réplication par journal d'événements et diffusion descendante restreinte.**

| Direction | Contenu | Autorité |
|---|---|---|
| **Montante** (Nœud → Cloud) | Élèves, inscriptions, écritures financières, notes, bulletins publiés, absences, sanctions, heures, paies, journal d'audit | **Le Nœud Maître détient toujours la vérité** |
| **Descendante** (Cloud → Nœud) | Demandes de validation traitées par le promoteur, messages et demandes des parents, mises à jour de paramétrage autorisées, accusés de livraison des notifications, commandes de maintenance signées | Le Cloud ne crée **jamais** d'écriture financière ni de note |

Ce choix élimine par conception la classe de conflits la plus dangereuse : **aucun encaissement et aucune note ne peuvent naître ailleurs que sur le Nœud Maître**.

### 2.5.2 Mécanique de synchronisation

| Réf | Exigence |
|---|---|
| EN-SYN-01 | **Journal de sortie (outbox)** : chaque écriture métier produit, dans la même transaction, un événement immuable (`id`, `type`, `entité`, `charge_utile`, `horodatage`, `numéro_de_séquence` monotone). La synchronisation ne fait que rejouer ce journal. |
| EN-SYN-02 | **Transport** : HTTPS (TLS 1.2+), corps JSON compressé (Brotli/Gzip), lots de 500 événements maximum, envoi séquentiel avec accusé par lot. |
| EN-SYN-03 | **Idempotence** : chaque événement porte un identifiant unique global ; le Cloud ignore silencieusement un événement déjà reçu. Une coupure en plein envoi ne provoque jamais de doublon. |
| EN-SYN-04 | **Reprise au point d'arrêt** : la synchronisation reprend au dernier numéro de séquence acquitté. Une session interrompue à 70 % ne recommence pas à zéro. |
| EN-SYN-05 | **Détection de connectivité** : sonde légère (requête `HEAD` sur un point de santé) toutes les 5 minutes en tâche de fond, plus déclenchement manuel (`F9`) et déclenchement sur événement système de changement d'interface réseau. |
| EN-SYN-06 | **Économie de données** : budget de données mensuel paramétrable ; compteur d'octets consommés affiché ; les pièces lourdes (PDF archivés, sauvegardes) ne sont transmises que si l'option « connexion non limitée » est cochée pour la session. |
| EN-SYN-07 | **Priorisation** : ordre d'expédition = (1) validations en attente et notifications critiques, (2) données financières, (3) notes et bulletins publiés, (4) journal d'audit, (5) pièces jointes. Si la fenêtre réseau est courte, l'essentiel passe d'abord. |
| EN-SYN-08 | **Gestion des conflits** : pour les entités à autorité Nœud, le Nœud écrase le Cloud sans discussion. Pour les entités à écriture partagée (paramétrage, demandes de validation), résolution par horodatage logique + marquage `CONFLIT_RESOLU` et mention dans le journal d'audit, avec écran de revue des conflits pour le Principal. |
| EN-SYN-09 | **Multi-nœuds (extensibilité)** : le schéma prévoit un `code_site` intégré aux identifiants et aux séries de numérotation, de sorte qu'un second poste (ou un second établissement du promoteur) puisse être ajouté sans collision ni refonte. |
| EN-SYN-10 | **Observabilité** : écran « État de la synchronisation » montrant le nombre d'événements en attente, la date de la dernière réussite, le volume échangé, les erreurs des 10 dernières tentatives en langage clair (« le serveur n'a pas répondu », « le forfait de données est épuisé »), et un bouton « Diagnostiquer ». |
| EN-SYN-11 | **Authentification du nœud** : certificat/jeton de nœud (mTLS ou jeton signé à durée de vie courte) délivré à l'installation, révocable en cas de vol du PC. Un nœud révoqué ne peut plus ni pousser ni tirer de données. |
| EN-SYN-12 | **Objectif de performance** : synchronisation d'une journée d'activité normale (≈ 2 000 événements) en **moins de 3 minutes** sur une connexion 3G à 200 kbit/s. |

### 2.5.3 Cycle de vie d'une opération, de la caisse au téléphone du parent

```
  t0  Économe valide un encaissement de 25 000 FCFA
      └─ transaction locale unique :
         · écriture financière immuable + numéro de reçu + chaînage SHA-256
         · mise à jour de l'échéancier de l'élève
         · événement outbox #14 872
         · notification en file (gabarit « reçu »)
  t0+2s  Reçu imprimé sur l'imprimante thermique (aucun réseau requis)
  ...    Le parent repart avec son reçu papier vérifiable par QR
  t+4h   Une clé 4G est branchée → l'agent détecte la connectivité
         · envoi des événements 14 500 → 14 900 (compressés, 38 Ko)
         · Cloud acquitte, met à jour le miroir PostgreSQL
         · NG.Notify expédie le SMS/WhatsApp « Reçu n°000412 : 25 000 FCFA reçus, solde 45 000 FCFA »
  t+4h5m Le promoteur voit l'encaissement dans sa PWA ; le parent voit son solde à jour
         · accusés de livraison redescendent au Nœud à la synchronisation suivante
```

### 2.5.4 Matrice de disponibilité des fonctions selon la connectivité

| Fonction | Hors ligne total | Hotspot local seul | Internet disponible |
|---|---|---|---|
| Inscrire un élève | ✅ | ✅ | ✅ |
| Encaisser et imprimer un reçu | ✅ | ✅ | ✅ |
| Saisir des notes (Mode A / C) | ✅ | ✅ | ✅ |
| Saisir des notes (Mode B) | ❌ (hotspot requis) | ✅ | ✅ |
| Calculer et imprimer des bulletins | ✅ | ✅ | ✅ |
| Calculer et éditer la paie | ✅ | ✅ | ✅ |
| Vérifier un QR Code présenté | ✅ (signature locale) | ✅ | ✅ |
| Consulter la PWA Parents | ⚠️ données en cache | ⚠️ données en cache | ✅ |
| Valider une paie à distance | ❌ | ❌ | ✅ |
| Expédier SMS / WhatsApp | ❌ (mise en file) | ❌ (mise en file) | ✅ |
| Sauvegarde locale | ✅ | ✅ | ✅ |
| Sauvegarde hors site | ❌ (différée) | ❌ (différée) | ✅ |

---

## 2.6 Exigences non fonctionnelles d'architecture

| Réf | Exigence | Cible mesurable |
|---|---|---|
| EN-PERF-01 | Démarrage à froid de l'application Desktop | ≤ 5 s (SSD, 8 Go RAM) |
| EN-PERF-02 | Recherche d'un élève parmi 3 000 | ≤ 300 ms |
| EN-PERF-03 | Enregistrement d'un encaissement (transaction complète) | ≤ 500 ms |
| EN-PERF-04 | Calcul complet des bulletins d'une classe de 80 élèves (moyennes, rangs, mentions) | ≤ 10 s |
| EN-PERF-05 | Génération du PDF de 80 bulletins | ≤ 60 s |
| EN-PERF-06 | Calcul d'un cycle de paie de 30 agents | ≤ 15 s |
| EN-PERF-07 | Empreinte mémoire de l'application Desktop au repos | ≤ 400 Mo |
| EN-PERF-08 | Taille de la base locale après 5 années scolaires (≈ 2 500 élèves-années) | ≤ 500 Mo hors PDF archivés |
| EN-SCAL-01 | Capacité nominale sans dégradation | 1 500 élèves · 60 agents · 40 classes · 10 années historisées |
| EN-MAINT-01 | Migrations de schéma automatiques, versionnées, réversibles, exécutées à l'ouverture après sauvegarde préalable obligatoire | 0 intervention utilisateur |
| EN-MAINT-02 | Mise à jour applicative par fichier unique déposé sur clé USB (aucune connexion requise), avec vérification de signature de l'éditeur et retour arrière possible | ≤ 10 min |
| EN-MAINT-03 | Journalisation technique locale avec rotation (7 jours détaillés, 90 jours synthétiques), exportable en un clic pour le support | — |
| EN-PORT-01 | Windows 10 21H2 et Windows 11 (x64) obligatoires ; conception préservant une portabilité Linux ultérieure (noyau métier sans dépendance Windows) | — |
| EN-UX-01 | Toute fonction métier atteignable en **3 clics maximum** depuis le tableau de bord | — |
| EN-UX-02 | Aucun message d'erreur technique visible par l'utilisateur final : chaque erreur est traduite en langage métier avec une action corrective proposée | 100 % des erreurs mappées |
| EN-I18N-01 | Externalisation complète des libellés (aucune chaîne codée en dur), français et anglais complets au livrable | 100 % |

---

**Suite** → [Chapitre 3 : Spécifications fonctionnelles modulaires](03-specifications-fonctionnelles.md)
