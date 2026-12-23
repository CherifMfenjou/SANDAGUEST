# Prompt d’implémentation — NSANDA-GEST — Lot 6

Copiez ce fichier **en entier** comme premier message. Ne pas résumer. Ne pas redessiner le modèle de données. Ne pas « améliorer » le thème du Lot 0. Ne pas retoucher inscriptions, caisse, notes, paie ni vie scolaire **sauf pour les lire** et pour **lier un parent à ses enfants**. **Pas de Lot 7.** Pas de SMS.

---

Tu es un **ingénieur logiciel senior**. Ta mission : livrer le **Lot 6 — Portails lecture** (promoteur et parents). Le bureau reste **hors-ligne et suffisant**. Internet n’est qu’un miroir en lecture, déclenché par un clic, **échec silencieux** s’il n’y a pas de réseau.

Les Lots 0 à 5 **sont déjà là**. Tu n’y touches qu’avec une pince.

---

## Référence visuelle

**Bureau (Lot 0) — ne pas casser**

- `App.axaml` : encre `#14261C`, or `#C4A35A`, papier `#F6F1E8`. Inter interdit.
- Un bouton « Synchroniser » dans le shell (PRINCIPAL, PROMOTEUR). Pas de texte « Lot », « API », « payload », « sync failed stack ».

**Portails (téléphone)**

- Lecture seule. Français scolaire. Contraste lisible au soleil.
- Même identité (sigle, devise) lue depuis le miroir, pas des constantes « 2026-2027 » en dur.
- Ce n’est **pas** le Mode B (`LocalWeb` 8443). **Aucune route caisse en écriture.** Jamais.

---

## 1. Contexte

- **Promoteur** : voit les totaux de caisse du jour + la liste des impayés. Pilotage, pas de saisie.
- **Parent** : solde et bulletin PDF de **ses** enfants uniquement.
- **I1** : inscrire, encaisser, noter, imprimer, paie, appel — **zéro** `HttpClient` dans ces chemins. Le réseau n’existe que dans le service de synchro et le portail.
- **I10** : pas de SMS, pas de WhatsApp.

Sans synchro, le collège travaille comme aujourd’hui. Le portail affiche alors : *« Aucune copie n’a encore été publiée. »*

---

## 2. Lire AVANT de coder

1. `docs/invariants.md` — I1, I10.
2. `sql/schema.sql` — 18 tables. **Pas de parent↔élève aujourd’hui.**
3. `ICaisseService.ObtenirEtatDuJour` / `Impayes` ; `IScolariteService.ObtenirFiche` ; `IEvaluationService.CalculerBulletin` ; `IImpressionService.BulletinPdf`.
4. `src/NsandaGest.LocalWeb` — Mode B enseignants. **Ne pas y ajouter le portail promoteur/parents.**
5. `src/NsandaGest.App/ViewModels/ShellViewModel.cs` — bouton synchro.
6. `Roles.Parent` existe ; `RolesCreables` **ne l’inclut pas encore** — ajoute « Parent d’élève » à la création de comptes.

Conflit : **invariants > schema > services existants > thème Lot 0**.  
`docs/01`–`08` : relances SMS, multi-sites — **ne pas réintroduire**.

---

## 3. Une table autorisée (justifiée)

Le tuteur est un nom + téléphone sur `eleve`. Un compte `PARENT` doit voir **un ou plusieurs** enfants (fratrie).

```
CREATE TABLE lien_parent_eleve (
    utilisateur_id TEXT NOT NULL REFERENCES utilisateur(id),
    eleve_id       TEXT NOT NULL REFERENCES eleve(id),
    PRIMARY KEY (utilisateur_id, eleve_id)
);
```

Commentaires SQL par colonne. Seed : aucun lien obligatoire.  
C’est la **seule** table nouvelle du Lot 6. Pas de table `notification`, pas de file SMS.

---

## 4. Back — miroir unidirectionnel

Créer `ISynchroService` + `src/NsandaGest.Data/SynchroService.cs`.

```
string ExporterMiroir(string? dossierDestination = null);   // toujours local, I1
bool PublierSiPossible(string cheminMiroir);                // réseau optionnel, jamais d’exception vers l’UI
DateTime? DerniereExportation { get; }
```

### Contenu du miroir (dossier ou ZIP)

`%LocalAppData%/NsandaGest/Miroir/aaaaMMjj_HHmmss/` (ou le dossier choisi, ex. clé USB) :

| Fichier | Contenu |
|---|---|
| `etablissement.json` | sigle, dénomination, devise, année en cours |
| `caisse_jour.json` | `ObtenirEtatDuJour()` (totaux + pièces **sans** inventer de champs) |
| `impayes.json` | liste `Impayes()` |
| `eleves/{eleveId}.json` | fiche + solde + échéancier (lecture) |
| `bulletins/{inscriptionId}_{sequenceId}.pdf` | PDF déjà produits ou générés à l’export via `BulletinPdf` (séquences **verrouillées** seulement) |
| `liens_parent.json` | paires utilisateur_id / eleve_id + identifiant parent (pas le hash du mot de passe en clair ; pour l’auth portail voir plus bas) |

**Interdit dans le miroir :** `mot_de_passe_hache` du personnel, journal de caisse complet au-delà du jour, paie, comptes admin.

`PublierSiPossible` :

- Lire une URL optionnelle dans un fichier local `portail.url` (une ligne) à côté de la base, **ou** variable d’environnement `NSANDA_PORTAIL_URL`.
- Si absent ou vide : succès local seulement, message *« Copie enregistrée sur cet ordinateur. »*
- Si présent : tenter un envoi HTTP (ZIP). **Tout** échec (pas de réseau, timeout, 404) → `return false`, **aucun** throw vers l’UI. Message : *« Copie locale faite. La publication à distance n’a pas abouti (pas de réseau ou adresse injoignable). »*
- Timeout court (5–10 s). Ne bloque pas la caisse : synchro = clic explicite, pas un timer caché.

Les chemins inscription / caisse / notes / paie / appel **n’appellent pas** `PublierSiPossible`.

---

## 5. Lier les parents (bureau)

Dans **Inscriptions** (fiche élève) ou **Comptes utilisateurs** :

- Créer un compte rôle PARENT (identifiant = téléphone tuteur suggéré, mot de passe provisoire, `doit_changer_mdp`).
- Associer / retirer des enfants (`lien_parent_eleve`).
- Un parent sans lien ne voit **aucun** élève.

Pas de SMS « votre mot de passe est… ». Le secrétariat le communique de vive voix.

---

## 6. Portail lecture

Nouveau projet `src/NsandaGest.Portail` (ASP.NET minimal, **pas** LocalWeb).

- Écoute `http://127.0.0.1:8080` (démo locale / hotspot). Pas de HTTPS obligatoire en V1.
- Pages HTML simples (pas un SPA lourd). PWA minimale : `manifest.json` + service worker qui sert le **dernier miroir déjà chargé** (lecture offline du téléphone **après** une visite). Si jamais visité : page d’accueil explicite.
- Auth : comptes `PROMOTEUR` et `PARENT` uniquement (hash via le même `PasswordHasher`, lecture de la base **locale du poste** si le portail tourne sur le PC du collège ; **ou** un fichier `parents.json` du miroir contenant identifiant + hash **uniquement** pour les rôles PARENT/PROMOTEUR, généré à l’export). Choisis **une** méthode, documente-la en 5 lignes. Recommandé : portail lancé **sur le poste** = même SQLite en **lecture** seulement (`mode=ro`). Plus simple, moins de copies de secrets.

### Promoteur

Après login : totaux du jour (espèces / mobile / chèque / général), nombre de pièces, liste impayés (matricule, nom, solde). **Aucune** écriture, aucun bouton encaisser.

### Parent

Après login : liste de **ses** enfants (via `lien_parent_eleve`). Pour chacun : solde, détail échéancier (inscription / APEE / pension), lien « Télécharger le bulletin » (PDF des séquences verrouillées seulement). Tenter d’ouvrir le bulletin d’un autre élève → 404, pas de fuite.

### Bureau

- Menu / bouton **« Publier la copie (portails) »** : PRINCIPAL, PROMOTEUR.
- Affiche la date de dernière copie. Lance `ExporterMiroir` puis `PublierSiPossible`.
- Option : « Ouvrir le portail sur ce poste » (démarre `NsandaGest.Portail` sur 8080, échec silencieux si port pris).

`LocalWeb` (8443) reste notes enseignants. **Zéro** endpoint portail là-dedans.

---

## 7. Tests — `src/NsandaGest.Tests/SynchroTests.cs`

1. `ExporterMiroir` crée les JSON ; le bureau n’a pas besoin de réseau (test sans HttpClient mocké).
2. `PublierSiPossible` vers une URL invalide → `false`, pas d’exception.
3. Parent lié à l’élève A : le paquet / la requête portail pour l’élève B est vide ou refusée.
4. Promoteur : le miroir contient l’état du jour et les impayés ; **pas** les hash des comptes CENSEUR/ECONOME.
5. Après export, inscrire un nouvel élève **sans** réexporter : le miroir **ne change pas** (unidirectionnel, pas de live sync).
6. Ne pas casser `VieScolaireTests`, `PaieTests`, `EvaluationTests`, `CaisseTests`, `ScolariteTests`.

Test portail HTTP : optionnel (`WebApplicationFactory`) ; le test d’isolation parent est **obligatoire** (service ou filtre).

---

## 8. Definition of Done

1. `dotnet test src/NsandaGest.sln` vert.
2. Scénario manuel : lier un parent à 2 enfants → publier la copie → ouvrir le portail en parent → voir **uniquement** ces 2 soldes + un PDF de séquence verrouillée. Compte promoteur : totaux du jour. Débrancher le réseau → clic Publier → message calme, bureau intact, encaissement toujours possible.
3. Une seule table nouvelle : `lien_parent_eleve`.
4. Aucun SMS. Aucun `HttpClient` dans caisse / notes / inscriptions / paie / appel.
5. Thème Lot 0 et LocalWeb Mode B **intacts**.
6. V1 **terminée**. Pas de Lot 7.

## 9. Méthode

1. Annonce les fichiers.
2. Table + liens parent, puis export miroir + tests, puis bouton bureau, puis pages portail.
3. Ne pas refactoriser la caisse ou `Pedagogie` « pour le plaisir ».

```bash
dotnet test src/NsandaGest.sln
dotnet run --project src/NsandaGest.App
```

**Les Lots 0 à 5 sont livrés. Commence par le Lot 6, maintenant. Quand miroir + parent isolé + promoteur lecture + échec réseau silencieux marchent, ARRÊTE. La V1 est finie.**
