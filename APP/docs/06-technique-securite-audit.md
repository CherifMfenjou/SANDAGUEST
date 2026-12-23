# Chapitre 6 — Spécifications techniques, sécurité, piste d'audit et sauvegardes

## 6.1 Pile technique de référence

### 6.1.1 Composition détaillée

| Couche | Brique | Version cible | Rôle |
|---|---|---|---|
| Runtime Desktop | .NET | 8 LTS | Exécution, publication *self-contained single-file* |
| Coquille Desktop | WPF + WebView2 | — | Fenêtre native, menus, raccourcis, hébergement des écrans web |
| Écrans riches | React 18 + TypeScript 5 + Vite | — | Écrans partagés Desktop / Mode B / Mode C (écrits une seule fois) |
| Serveur local | ASP.NET Core Kestrel (embarqué) | 8 | API locale + service de l'interface Mode B |
| Base locale | SQLite + SQLCipher | 3.45+ | Persistance chiffrée, mode WAL |
| Accès données | EF Core 8 + Dapper | 8 | CRUD modélisé + requêtes de reporting optimisées |
| PDF | QuestPDF | 2024+ | Bulletins, fiches de paie, états — rendu vectoriel |
| Impression thermique | Écriture RAW ESC/POS (P/Invoke `winspool`) | — | Reçus sans boîte de dialogue |
| Cryptographie | `System.Security.Cryptography` + libsodium (Ed25519) | — | Argon2id, SHA-256, HMAC, signatures QR |
| Codes-barres | ZXing.Net | — | Génération et lecture de QR Codes |
| Tableur | ClosedXML | — | Génération et lecture des classeurs Mode A |
| Ordonnanceur | Quartz.NET (hébergé) | — | Tâches nocturnes, sondes, sauvegardes |
| Journalisation | Serilog (fichier, rotation) | — | Journal technique local |
| Solveur (IN-06) | Google OR-Tools CP-SAT | — | Génération d'emploi du temps, en local |
| Front mobile | React + Vite + Workbox | — | PWA Promoteur et PWA Parents |
| API Cloud | ASP.NET Core | 8 | Synchronisation, diffusion, vérification QR |
| Base Cloud | PostgreSQL | 16 | Miroir de diffusion |
| Stockage objets | Compatible S3 (MinIO ou fournisseur) | — | PDF publiés, sauvegardes chiffrées hors site |
| Tests | xUnit, FluentAssertions, Testcontainers, Playwright | — | Unitaire, intégration, bout en bout |
| Intégration continue | GitHub Actions ou GitLab CI | — | Build, tests, publication des artefacts signés |

### 6.1.2 Découpage en projets (arborescence recommandée)

```
NsandaGest/
├── src/
│   ├── NG.Core.Domain/          # Entités, règles RG-xxx, calculs — AUCUNE dépendance infra
│   ├── NG.Core.Application/     # Cas d'usage, services, validateurs, ports
│   ├── NG.Core.Data/            # EF Core, migrations, dépôts, transactions, outbox
│   ├── NG.Desktop.Shell/        # WPF, WebView2, raccourcis clavier, mode kiosque
│   ├── NG.Desktop.Ui/           # React : écrans Desktop + Mode B + Mode C (build unique)
│   ├── NG.LocalServer/          # Kestrel, endpoints Mode B, pipeline d'autorisation isolé
│   ├── NG.Print/                # ESC/POS, QuestPDF, file d'impression
│   ├── NG.Exchange/             # Classeurs scellés Mode A : génération, sceau, import
│   ├── NG.Sync/                 # Agent de synchronisation, outbox, conflits, transport USB
│   ├── NG.Backup/               # Sauvegardes, chiffrement, vérification de restaurabilité
│   ├── NG.Analytics/            # Scores, détecteurs d'anomalies, indicateurs, alertes
│   ├── NG.Crypto/               # Chaînage, signatures Ed25519, HMAC, Argon2id
│   ├── NG.Cloud.Api/            # API de synchronisation et de diffusion
│   ├── NG.Cloud.Notify/         # Passerelles SMS / WhatsApp, file, plafond de coût
│   ├── NG.Pwa.Promoteur/        # PWA décisionnelle
│   └── NG.Pwa.Parent/           # PWA familles
├── tests/
│   ├── NG.Core.Domain.Tests/    # 1 test minimum par règle RG-xxx (obligation contractuelle)
│   ├── NG.Integration.Tests/    # Transactions, triggers, outbox, imports
│   ├── NG.Chaos.Tests/          # Injection de pannes (RT-13)
│   └── NG.E2E.Tests/            # Playwright : parcours Mode B et PWA
├── sql/                         # schema.sql, seed_parametrage.sql
├── templates/                   # Gabarits d'import/export Mode A
└── docs/                        # Le présent CdCFT
```

**Règle d'architecture opposable** : `NG.Core.Domain` ne référence aucun paquet d'infrastructure (ni EF Core, ni ASP.NET, ni système de fichiers). Cette contrainte est vérifiée automatiquement en intégration continue par un test d'architecture. Elle garantit que les calculs financiers et pédagogiques sont testables sans base de données et qu'ils donnent un résultat identique côté Desktop et côté Cloud (RT-10).

### 6.1.3 Configuration obligatoire de la base locale

```sql
PRAGMA journal_mode  = WAL;      -- lectures concurrentes pendant l'écriture
PRAGMA synchronous   = FULL;     -- durabilité en cas de coupure brutale (non négociable)
PRAGMA foreign_keys  = ON;       -- intégrité référentielle réellement appliquée
PRAGMA busy_timeout  = 5000;     -- tolérance à la concurrence du Mode B
PRAGMA temp_store    = MEMORY;
PRAGMA cache_size    = -20000;   -- ~20 Mo de cache
PRAGMA auto_vacuum   = INCREMENTAL;
PRAGMA cipher_memory_security = ON;   -- SQLCipher
```

> `synchronous = FULL` coûte quelques millisecondes par transaction. Dans un contexte de coupures électriques fréquentes, c'est le prix de la garantie P3. Tout passage à `NORMAL` pour gagner en performance doit faire l'objet d'une dérogation écrite du promoteur, car il réintroduit un risque de corruption.

---

## 6.2 Exigences non fonctionnelles consolidées

### 6.2.1 Performance (rappel et complément du chapitre 2)

| Réf | Opération | Cible | Méthode de mesure |
|---|---|---|---|
| EN-PERF-01 | Démarrage à froid | ≤ 5 s | Chronométrage sur machine de référence |
| EN-PERF-02 | Recherche d'élève (3 000 fiches) | ≤ 300 ms | Test automatisé sur jeu de données volumétrique |
| EN-PERF-03 | Enregistrement d'un encaissement | ≤ 500 ms | Test d'intégration chronométré |
| EN-PERF-04 | Calcul des bulletins d'une classe de 80 | ≤ 10 s | Test de performance |
| EN-PERF-05 | Génération de 80 PDF de bulletins | ≤ 60 s | Test de performance |
| EN-PERF-06 | Calcul d'un cycle de paie de 30 agents | ≤ 15 s | Test de performance |
| EN-PERF-09 | Impression d'un reçu thermique | ≤ 2 s après validation | Mesure sur matériel réel |
| EN-PERF-10 | Import Mode A de 12 classeurs (≈ 700 notes) | ≤ 30 s, rapport inclus | Test d'intégration |
| EN-PERF-11 | Recalcul complet de toutes les données dérivées d'une année | ≤ 5 min | Test de performance |
| EN-PERF-12 | Réponse d'un point d'API Mode B sous 20 clients simultanés | ≤ 400 ms au 95ᵉ centile | Test de charge |
| EN-PERF-13 | Synchronisation de 2 000 événements sur lien 200 kbit/s | ≤ 3 min | Test avec limitation de bande passante |

### 6.2.2 Fiabilité et disponibilité

| Réf | Exigence | Cible |
|---|---|---|
| EN-FIA-01 | Disponibilité de l'application en heures ouvrées | ≥ 99 % (hors panne matérielle) |
| EN-FIA-02 | Perte de données maximale tolérée (**RPO**) | ≤ 15 minutes |
| EN-FIA-03 | Temps de reprise après sinistre du poste (**RTO**) | ≤ 2 heures avec le poste de secours (IN-10) |
| EN-FIA-04 | Corruption de base après coupure brutale | **0 occurrence tolérée** sur 200 coupures simulées |
| EN-FIA-05 | Transaction partiellement appliquée | **0 occurrence** (atomicité stricte) |
| EN-FIA-06 | Perte d'un reçu pour cause d'imprimante indisponible | **0 occurrence** (file d'impression, EN-PRN-05) |
| EN-FIA-07 | Perte d'une notification pour absence de réseau | **0 occurrence** (file persistante, EN-NOT-02) |

### 6.2.3 Ergonomie et accessibilité

| Réf | Exigence |
|---|---|
| EN-UX-01 | Toute fonction métier atteignable en 3 clics maximum depuis le tableau de bord. |
| EN-UX-02 | Aucun message d'erreur technique visible : chaque erreur est traduite en langage métier avec une action corrective. Table de correspondance exhaustive maintenue et testée. |
| EN-UX-03 | Tous les parcours critiques (encaissement, inscription, saisie de notes, appel) réalisables **au clavier seul**. |
| EN-UX-04 | Taille de police de base ≥ 14 px, mode « grande police » (×1,25 et ×1,5), contrastes conformes WCAG AA. |
| EN-UX-05 | Toute action destructrice ou irréversible exige une confirmation explicite **nommant l'objet** (« Contre-passer le reçu n°26-A-000412 de 25 000 FCFA ? ») — jamais un « Êtes-vous sûr ? » anonyme. |
| EN-UX-06 | Les formulaires longs conservent la saisie en cas de coupure (reprise de brouillon, EN-RES-05). |
| EN-UX-07 | Vocabulaire strictement métier camerounais. Interdiction de termes techniques dans l'interface (pas de « synchroniser la base », mais « envoyer les informations au promoteur »). |
| EN-UX-08 | Aide contextuelle `F1` hors ligne sur chaque écran, imprimable comme mode opératoire. |

### 6.2.4 Maintenabilité et qualité de code

| Réf | Exigence |
|---|---|
| EN-QUAL-01 | Couverture de tests unitaires du noyau métier (`NG.Core.Domain`) : **≥ 90 %**, avec au moins un test nommé par règle `RG-xxx`. |
| EN-QUAL-02 | Couverture globale de la solution : ≥ 70 %. |
| EN-QUAL-03 | Aucun avertissement de compilation en configuration `Release` ; analyseurs statiques activés en mode erreur. |
| EN-QUAL-04 | Toute règle de gestion est implémentée **une seule fois**, dans le noyau métier. Duplication d'une règle dans l'interface = rejet en revue de code. |
| EN-QUAL-05 | Documentation technique : schéma d'architecture, guide de démarrage développeur, registre des décisions d'architecture (ADR) pour tout choix structurant. |
| EN-QUAL-06 | Migrations de schéma versionnées, testées à la fois sur base vierge et sur base de production anonymisée. |
| EN-QUAL-07 | Revue de code obligatoire par un second développeur sur tout ce qui touche la caisse, la paie et les calculs de bulletins. |

---

## 6.3 Stratégie de sécurité

### 6.3.1 Analyse des risques et contre-mesures

| Réf | Risque | Probabilité | Impact | Contre-mesures |
|---|---|---|---|---|
| RS-01 | **Vol du PC d'administration** (données de 400 familles + paie du personnel) | Moyenne | Très élevé | Base chiffrée SQLCipher AES-256 ; sauvegardes chiffrées ; révocation du jeton de nœud côté Cloud ; poste de secours permettant la reprise (IN-10) ; verrouillage d'écran automatique |
| RS-02 | **Détournement de recettes** par un caissier (encaissement non enregistré, reçu falsifié) | Moyenne | Très élevé | Reçu numéroté sans trou ; interdiction technique de suppression ; chaînage cryptographique ; arrêté de caisse quotidien avec écart justifié ; contrôle de continuité automatique ; QR de vérification sur chaque reçu ; séparation des tâches |
| RS-03 | **Manipulation directe de la base** avec un outil SQL tiers | Faible | Très élevé | Chiffrement de la base (clé non stockée en clair) ; triggers de rejet ; chaînage détectant toute réécriture ; sceau quotidien publié au Cloud (IN-05) |
| RS-04 | **Falsification d'un bulletin** par un tiers (élève, famille) | Moyenne | Moyen | Signature Ed25519 + QR de vérification en ligne et hors ligne ; archivage du PDF officiel avec empreinte ; numéro d'édition |
| RS-05 | **Altération de notes** par un enseignant après verrouillage | Faible | Élevé | Verrouillage de séquence ; déverrouillage par un tiers habilité avec motif ; historique complet des valeurs ; rectificatif numéroté |
| RS-06 | **Fuite de données personnelles de mineurs** (liste d'élèves, coordonnées) | Moyenne | Élevé | Chiffrement au repos et en transit ; journalisation de tout export ; cloisonnement strict de la PWA Parents (portée PROPRE) ; minimisation des données |
| RS-07 | **Intrusion via le hotspot** en Mode B (un enseignant tente d'accéder à la caisse) | Moyenne | Élevé | Pipeline d'autorisation distinct et liste blanche d'endpoints (EN-MB-09) ; sessions courtes à codes renouvelés ; aucune route d'administration routable ; absence de routage Internet |
| RS-08 | **Usurpation d'identité** en Mode C (saisie sous le compte du précédent) | Élevée | Moyen | Déconnexion après 3 min d'inactivité ; déconnexion à la clôture de fiche ; récépissé de saisie nominatif |
| RS-09 | **Perte totale des données** (incendie, disque défaillant, rançongiciel) | Faible | Critique | Règle 3-2-1 ; sauvegarde hors site chiffrée ; exercice de restauration semestriel ; sauvegardes en lecture seule après écriture |
| RS-10 | **Rançongiciel** sur le poste Windows | Moyenne | Critique | Sauvegardes hors ligne (disque débranché) et hors site ; compte utilisateur Windows non administrateur pour l'exploitation quotidienne ; mises à jour système |
| RS-11 | **Abus du compte du prestataire** (administrateur technique) | Faible | Élevé | RG-SOD-05 : aucun droit métier ; mode maintenance avec motif obligatoire et notification au promoteur ; journal d'audit inaltérable |
| RS-12 | **Divulgation de la paie** entre agents | Moyenne | Moyen | RG-432 : cloisonnement strict ; aucun accès du censeur aux montants ; impression individuelle sécurisée |
| RS-13 | **Perte d'une clé USB** contenant des notes ou une sauvegarde | Élevée | Moyen | Sceau HMAC (fichier inexploitable modifié) ; chiffrement des paquets de sauvegarde et de synchronisation USB ; bordereau de remise nominatif |
| RS-14 | **Mot de passe faible ou partagé** | Élevée | Élevé | Politique de complexité, changement à la première connexion, comptes nominatifs obligatoires, détection de connexions simultanées suspectes, sensibilisation en formation |

### 6.3.2 Authentification et gestion des identités

| Réf | Exigence |
|---|---|
| EN-SEC-01 | Mots de passe hachés en **Argon2id** (m = 64 Mio, t = 3, p = 2, sel de 16 octets aléatoire par utilisateur). Aucun stockage réversible, aucun chiffrement symétrique de mot de passe. |
| EN-SEC-02 | Politique : 8 caractères minimum pour les comptes personnels, 10 pour les comptes à enjeu financier, avec au moins trois classes de caractères. Refus des mots de passe figurant dans une liste embarquée des 10 000 plus courants. |
| EN-SEC-03 | Code PIN à 6 chiffres pour les validations sensibles, haché séparément, non identique au mot de passe, avec blocage après 3 échecs. |
| EN-SEC-04 | Verrouillage progressif (RG-AUTH-04) et journalisation de chaque échec avec l'adresse du poste. |
| EN-SEC-05 | Comptes **strictement nominatifs**. Les comptes génériques (« caisse », « secretariat ») sont techniquement interdits : le contrôle de nommage rejette les identifiants figurant dans une liste noire. Sans nominativité, la piste d'audit ne vaut rien. |
| EN-SEC-06 | Codes d'accès enseignants (Mode B/C) : 6 caractères alphanumériques sans ambiguïté visuelle (exclusion de O/0, I/l/1), à validité limitée à la séquence, renouvelables en masse et imprimables en bordereau individuel. |
| EN-SEC-07 | Comptes Parents PWA : identifiant = numéro de téléphone du tuteur déclaré ; mot de passe initial à usage unique envoyé par SMS ; changement obligatoire à la première connexion ; jamais de mot de passe en clair dans un message. |
| EN-SEC-08 | Sessions : jetons signés à durée de vie courte (60 min Desktop, 15 min Mode B, 30 min PWA) avec renouvellement silencieux ; révocation immédiate possible par le Principal. |

### 6.3.3 Chiffrement

| Réf | Périmètre | Mécanisme |
|---|---|---|
| EN-CHF-01 | Base locale au repos | SQLCipher, AES-256-CBC, clé de 256 bits dérivée par PBKDF2 (256 000 itérations) d'un secret de nœud |
| EN-CHF-02 | Secret de nœud | Protégé par l'API de protection de données du système d'exploitation (DPAPI), lié à la machine et au compte ; **jamais** en clair dans un fichier de configuration ni dans le dépôt de code |
| EN-CHF-03 | Sauvegardes | AES-256-GCM avec clé distincte de celle de la base ; la clé de sauvegarde est **également conservée hors ligne** (enveloppe scellée au coffre) — sans quoi une sauvegarde chiffrée est une perte de données déguisée |
| EN-CHF-04 | Paquets de synchronisation USB | AES-256-GCM + signature du nœud émetteur |
| EN-CHF-05 | Transit réseau | TLS 1.2 minimum (1.3 préféré), suites modernes uniquement, épinglage du certificat du serveur de synchronisation |
| EN-CHF-06 | Signature des documents officiels | Ed25519, clé privée chiffrée localement, clé publique diffusée au Cloud et embarquée pour vérification hors ligne |
| EN-CHF-07 | Sceau des classeurs Mode A | HMAC-SHA-256 avec une clé de sceau propre à l'établissement, distincte des autres clés |
| EN-CHF-08 | Rotation des clés | Procédure documentée pour les clés de signature et de sceau, avec conservation des clés publiques historiques afin de pouvoir vérifier les documents anciens |
| EN-CHF-09 | Certificat du serveur local (Mode B) | Auto-signé, régénéré à l'installation, empreinte affichée dans les paramètres pour vérification par l'utilisateur |

### 6.3.4 Sécurité applicative

| Réf | Exigence |
|---|---|
| EN-SEC-10 | **Toute** entrée est validée côté serveur, indépendamment de la validation côté interface. La validation d'interface est un confort, jamais une sécurité. |
| EN-SEC-11 | Requêtes exclusivement paramétrées ; interdiction absolue de concaténation de SQL, vérifiée par analyseur statique en intégration continue. |
| EN-SEC-12 | Autorisation vérifiée **au niveau du cas d'usage** (et non de l'écran), avec application systématique de la portée (`GLOBAL`, `CLASSE`, `AFFECTATION`, `PROPRE`). Un test d'autorisation existe pour chaque cas d'usage sensible. |
| EN-SEC-13 | Le pipeline d'autorisation du Mode B est **physiquement distinct** de celui du Desktop, avec liste blanche explicite d'endpoints. Un nouvel endpoint n'est jamais exposé au Mode B par défaut. |
| EN-SEC-14 | En-têtes de sécurité HTTP sur le serveur local et le Cloud : `Content-Security-Policy`, `X-Content-Type-Options`, `Referrer-Policy`, `X-Frame-Options`. |
| EN-SEC-15 | Limitation de débit sur les points d'authentification (local et Cloud) : 10 tentatives par minute et par adresse. |
| EN-SEC-16 | Contrôle des fichiers importés : extension, type réel, taille maximale, analyse de structure avant traitement ; aucun classeur n'est ouvert avec exécution de macros. |
| EN-SEC-17 | Les dépendances sont auditées automatiquement (vulnérabilités connues) à chaque build ; toute vulnérabilité critique bloque la publication. |
| EN-SEC-18 | Aucun secret dans le dépôt de code. Vérification automatisée par détection de secrets en pré-commit et en intégration continue. |
| EN-SEC-19 | Les binaires livrés sont **signés numériquement** par l'éditeur ; l'application vérifie la signature des paquets de mise à jour avant application (EN-MAINT-02). |

---

## 6.4 Piste d'audit

### 6.4.1 Périmètre de journalisation

| Catégorie | Événements journalisés |
|---|---|
| **Authentification** | Connexion réussie, échec, blocage de compte, déblocage, déconnexion, changement de mot de passe ou de PIN, réinitialisation |
| **Habilitations** | Création/modification de compte, attribution et retrait de rôle, délégation temporaire, violation de règle de séparation des tâches tentée |
| **Finance** | Création d'écriture, demande et validation de contre-passation, demande et validation de remise, sortie de caisse, ouverture et arrêté de session, impression et réimpression de reçu |
| **Pédagogie** | Saisie et modification de note (avec valeur avant/après), soumission, validation, verrouillage, **déverrouillage avec motif**, calcul et édition de bulletin, publication, décision de conseil |
| **Scolarité** | Inscription, annulation, mutation de classe, changement de statut, attribution d'un rang de dotation, remise de dotation, fusion de doublons |
| **Ressources humaines** | Création de contrat, modification de taux, visa d'heures, calcul et validation de paie, enregistrement de paiement, avance ou prêt accordé |
| **Vie scolaire** | Saisie d'absence, justification, sanction prononcée et validée, annulation de sanction |
| **Système** | Sauvegarde, restauration, migration de schéma, synchronisation, mise à jour applicative, **entrée et sortie du mode maintenance avec motif**, modification de paramètre à effet métier |
| **Données sensibles** | Tout export de données, toute impression de liste nominative, toute consultation de la paie d'un tiers |

### 6.4.2 Caractéristiques de la piste d'audit

| Réf | Exigence |
|---|---|
| EN-AUD-01 | Journal en **ajout seul**, protégé par triggers interdisant `UPDATE` et `DELETE` (voir `sql/schema.sql`). |
| EN-AUD-02 | **Chaînage cryptographique** : chaque entrée contient l'empreinte de la précédente. Une entrée supprimée ou modifiée rompt la chaîne de manière détectable. |
| EN-AUD-03 | Contenu minimal d'une entrée : horodatage UTC, utilisateur, rôle actif, canal, action, entité, identifiant d'entité, valeurs avant/après (champs modifiés uniquement), motif le cas échéant, adresse du poste. |
| EN-AUD-04 | Motif **obligatoire** pour : contre-passation, remise, déverrouillage de note, mutation de classe, changement de statut d'élève, modification de taux de paie, restauration, entrée en mode maintenance. |
| EN-AUD-05 | Conservation : 24 mois en détail, puis synthèse permanente. La purge est **elle-même journalisée** et ne peut être déclenchée que par le Principal. |
| EN-AUD-06 | Consultation : écran de recherche multicritère (période, utilisateur, action, entité) accessible au Promoteur, au Principal et au comptable externe ; chaque utilisateur peut consulter **ses propres** actions. |
| EN-AUD-07 | Export d'audit horodaté et signé, remis à un auditeur externe sans exposer les données métier détaillées. |
| EN-AUD-08 | **Reconstitution complète** : la piste d'audit permet de répondre, pour tout document émis, à qui l'a produit, quand, depuis quel canal, et sur la base de quelles valeurs. C'est le critère d'acceptation de ce chapitre. |
| EN-AUD-09 | Le journal d'audit est synchronisé vers le Cloud (priorité 4) : une destruction du poste ne fait pas disparaître la preuve. |

### 6.4.3 Contrôles d'intégrité automatiques

| Contrôle | Déclenchement | Action en cas d'anomalie |
|---|---|---|
| Intégrité physique de la base (`PRAGMA quick_check`) | Démarrage | Écran de diagnostic guidé, proposition de restauration, blocage des écritures |
| Continuité du chaînage des écritures financières | Démarrage, arrêté de caisse, nocturne | Rapport d'alerte critique, notification au Promoteur à la synchronisation |
| Continuité du chaînage du journal d'audit | Démarrage, nocturne | Idem |
| Continuité des numéros de pièces par série | Arrêté de caisse | Rapport d'anomalie critique, arrêté possible mais signalé |
| Équilibre `montant d'écriture = somme des imputations` | Chaque transaction + nocturne | Blocage de la transaction fautive ; anomalie historique signalée |
| Cohérence `montant réglé de l'échéancier = somme des imputations` | Nocturne | Proposition de recalcul du cache |
| Cohérence des moyennes, rangs et mentions publiés | Verrouillage de séquence | Blocage du verrouillage jusqu'à recalcul |
| Détecteurs d'anomalies de notes (IN-03) | Soumission, import, verrouillage | Rapport visé par le censeur avant verrouillage |
| Chevauchement de séances (CI-08) | Saisie d'émargement + avant paie | Arbitrage du censeur requis |
| Espace disque et santé du support | Démarrage + quotidien | Alerte dès 85 % d'occupation |
| Succès des sauvegardes | Quotidien | Alerte au Principal et au Promoteur après un seul échec |
| Ancienneté de la dernière synchronisation | Quotidien | Alerte au-delà de 48 h |

Chaque exécution est consignée dans `controle_integrite` avec son résultat, ce qui produit l'historique de santé du système et alimente le **rapport hebdomadaire au promoteur** (IN-05).

---

## 6.5 Stratégie de sauvegarde et de continuité d'activité

### 6.5.1 Règle 3-2-1 appliquée au contexte

> **3** copies des données · **2** supports différents · **1** copie hors site.

| Niveau | Support | Fréquence | Rétention | Chiffrement |
|---|---|---|---|---|
| N1 — Instantané local | Disque du PC (dossier dédié) | À chaque fermeture de session, à chaque arrêté de caisse, toutes les 30 min si activité | 30 jours glissants | Oui |
| N2 — Support amovible | Disque externe USB ou clé dédiée | Quotidienne en fin de journée (procédure du référent, rappel à 17 h) | 4 semaines en rotation | Oui |
| N3 — Hors site | Domicile du promoteur (support physique) **et** Cloud | Hebdomadaire physique / à chaque fenêtre de synchronisation pour le Cloud | 12 mois + archives annuelles permanentes | Oui |
| N4 — Archive annuelle | Paquet scellé de clôture d'année | Annuelle | **Permanente** | Oui |

### 6.5.2 Exigences de sauvegarde

| Réf | Exigence |
|---|---|
| EN-SAV-01 | La sauvegarde locale est **non bloquante** (`VACUUM INTO` sur une copie cohérente) : l'utilisateur continue de travailler pendant son exécution. |
| EN-SAV-02 | Chaque sauvegarde est accompagnée de son empreinte SHA-256 et d'un manifeste (date, version applicative, version de schéma, volumétrie, périmètre). Une sauvegarde sans manifeste n'est pas considérée comme valide. |
| EN-SAV-03 | **Vérification automatique de restaurabilité** : chaque semaine, la dernière sauvegarde est ouverte dans une instance temporaire, son intégrité et son chaînage sont contrôlés, et le résultat est consigné. Une sauvegarde jamais testée n'est pas une sauvegarde. |
| EN-SAV-04 | La restauration est une procédure **guidée, tracée et réversible** : sauvegarde préalable de l'état courant, choix du point de restauration avec date et contenu résumé, motif obligatoire, journalisation, rapport post-restauration listant les écarts (écritures ou notes perdues entre le point de restauration et l'incident). |
| EN-SAV-05 | La restauration exige le rôle Principal ou Administrateur technique **et** la validation du Promoteur si elle entraîne la perte d'écritures financières. |
| EN-SAV-06 | Les PDF officiels archivés (bulletins, reçus, fiches de paie) sont sauvegardés selon le même dispositif, et leur empreinte est stockée en base afin de détecter toute altération du dépôt de fichiers. |
| EN-SAV-07 | **Alerte de sauvegarde manquée** : dès le premier échec ou la première journée sans sauvegarde N2, alerte visuelle persistante dans l'application et notification au Principal et au Promoteur. |
| EN-SAV-08 | Les supports de sauvegarde sont **débranchés** hors des créneaux de sauvegarde (protection contre le rançongiciel, RS-10). Cette consigne figure dans la procédure d'exploitation affichée près du poste. |

### 6.5.3 Plan de continuité et de reprise d'activité

| Scénario | Détection | Procédure | RTO | RPO |
|---|---|---|---|---|
| Coupure de courant en pleine opération | Au redémarrage | Contrôle d'intégrité automatique, reprise de brouillon | ≤ 10 min | 0 (transaction atomique) |
| Base corrompue | Contrôle au démarrage | Restauration depuis N1, rejeu manuel des opérations de la fenêtre perdue depuis les souches papier | ≤ 1 h | ≤ 15 min |
| Panne de disque du PC | Impossibilité de démarrer | Promotion du poste de secours (IN-10) avec nouveau `code_site`, restauration N2 | ≤ 2 h | ≤ 24 h |
| Vol du PC | Constat | Révocation du jeton de nœud au Cloud, promotion du poste de secours, restauration N2/N3, changement de tous les mots de passe, déclaration | ≤ 4 h | ≤ 24 h |
| Sinistre total du site (incendie) | Constat | Restauration N3 sur un poste neuf, reconstitution depuis le miroir Cloud | ≤ 3 jours | ≤ 7 jours |
| Panne de l'imprimante thermique | Témoin d'imprimante + file d'impression | Repli sur reçu A5 bureautique en conservant la numérotation (EN-PRN-08) | Immédiat | 0 |
| Indisponibilité prolongée du Cloud | Alerte de synchronisation | Aucun impact sur l'exploitation locale ; les files s'accumulent et repartent au rétablissement | 0 (aucun arrêt) | 0 |
| Absence du référent applicatif | — | Procédures imprimées, deuxième personne formée, contrat de support du prestataire | — | — |

### 6.5.4 Exercices obligatoires

| Exercice | Fréquence | Livrable |
|---|---|---|
| Restauration complète sur poste de test | **Semestrielle** | Procès-verbal d'exercice signé, avec chronométrage du RTO réel |
| Promotion du poste de secours en Nœud Maître | Semestrielle | Procès-verbal, mise à jour de la procédure |
| Coupure électrique simulée en pleine transaction | À chaque livraison majeure | Rapport de test de résilience |
| Vérification de la lisibilité des supports de sauvegarde | Trimestrielle | Consignation dans le registre d'exploitation |

> Un plan de reprise jamais testé est une fiction rassurante. Ces exercices sont **contractuellement exigibles** et conditionnent la recette du lot correspondant (chapitre 7).

---

## 6.6 Exploitation et supervision

### 6.6.1 Journalisation technique

| Réf | Exigence |
|---|---|
| EN-EXP-01 | Journal technique local avec rotation : 7 jours en niveau détaillé, 90 jours en niveau synthétique. |
| EN-EXP-02 | Séparation stricte entre journal technique (diagnostic, destiné au prestataire) et piste d'audit (métier et légale, destinée à la direction). Les deux ne se substituent pas l'un à l'autre. |
| EN-EXP-03 | **Aucune donnée personnelle ni secret** dans le journal technique : les identifiants d'élèves sont journalisés, pas leurs noms ; aucun mot de passe, jeton ni montant nominatif. |
| EN-EXP-04 | Bouton « Générer un paquet de diagnostic » produisant une archive (journaux, version, configuration anonymisée, résultats des contrôles d'intégrité, volumétrie) à transmettre au support par n'importe quel canal. |

### 6.6.2 Tableau de bord d'exploitation

Écran réservé au Principal et à l'Administrateur technique, affichant en permanence : état d'intégrité de la base, date et résultat de la dernière sauvegarde de chaque niveau, date de la dernière synchronisation réussie et nombre d'événements en attente, espace disque disponible, état des imprimantes et taille de la file d'impression, nombre de notifications en attente et budget consommé du mois, version applicative et version de schéma, anomalies ouvertes.

### 6.6.3 Mises à jour

| Réf | Exigence |
|---|---|
| EN-MAJ-01 | Mise à jour par **fichier unique** déposé sur clé USB, sans connexion Internet requise : c'est le mode nominal de mise à jour dans ce contexte. |
| EN-MAJ-02 | Séquence imposée : vérification de la signature de l'éditeur → sauvegarde complète automatique → application des migrations de schéma → contrôle d'intégrité → démarrage. Tout échec déclenche un **retour arrière automatique**. |
| EN-MAJ-03 | Notes de version rédigées en français métier, lisibles par le Principal (« les bulletins affichent désormais le rang par matière »), affichées au premier démarrage. |
| EN-MAJ-04 | **Aucune mise à jour automatique silencieuse** : la mise à jour est un acte décidé, planifié hors période critique (jamais pendant la semaine de rentrée ni pendant la production des bulletins). |
| EN-MAJ-05 | Compatibilité descendante des paquets de synchronisation sur au moins deux versions, pour que le Cloud et le Nœud ne soient jamais bloqués par un décalage de version. |

---

## 6.7 Conformité et protection des données personnelles

| Réf | Exigence |
|---|---|
| EN-CNF-01 | **Minimisation** : aucune donnée collectée sans usage identifié dans le présent CdCFT. En particulier, aucune donnée de santé détaillée, aucune donnée religieuse ou ethnique, aucune donnée biométrique. |
| EN-CNF-02 | **Finalité** : les données servent la gestion scolaire de l'établissement. Aucune cession, aucune revente, aucun usage publicitaire, aucun transfert à un tiers non contractuel. |
| EN-CNF-03 | **Consentement** aux notifications recueilli du tuteur à l'inscription et révocable (mot-clé `STOP`), avec conservation de la trace du consentement et de la révocation. |
| EN-CNF-04 | **Droit d'accès** : un tuteur peut obtenir un extrait complet des données concernant son enfant, produit en un clic par le secrétariat. |
| EN-CNF-05 | **Rectification** : toute correction de donnée personnelle est possible et journalisée. |
| EN-CNF-06 | **Conservation** : dossier de scolarité conservé pendant la durée légale d'archivage scolaire ; les données de contact des familles d'élèves sortis sont purgées ou anonymisées après une durée paramétrable (5 ans par défaut). |
| EN-CNF-07 | **Sous-traitants** : les prestataires de messagerie (agrégateur SMS, WhatsApp) ne reçoivent que le numéro de téléphone et le corps du message, jamais le dossier de l'élève. L'hébergeur Cloud est soumis à un engagement de confidentialité. |
| EN-CNF-08 | **Registre des traitements** tenu par l'établissement, dont un modèle pré-rempli est livré avec le progiciel. |
| EN-CNF-09 | **Photos d'élèves** : usage strictement interne (identification au guichet, carte scolaire, bulletin). Aucune publication sans autorisation écrite du tuteur. |
| EN-CNF-10 | **Notification d'incident** : en cas de violation de données (vol du PC, fuite), procédure documentée d'information de la direction et des familles concernées. |

---

**Suite** → [Chapitre 7 : Feuille de route, planning et critères de recette](07-roadmap-recette.md)
