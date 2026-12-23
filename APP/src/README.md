# Squelette applicatif NSANDA-GEST

| Projet | Rôle |
|---|---|
| `NsandaGest.Core` | Invariants, calculs, contrats de services — **aucune** I/O |
| `NsandaGest.Data` | SQLite, transactions, `CaisseService` (ébauche) |
| `NsandaGest.App` | Point d’entrée bureau (console pour l’instant) |
| `NsandaGest.LocalWeb` | Mode B : saisie enseignants sur `127.0.0.1:8443` |
| `NsandaGest.Tests` | Formules et bornes — doivent rester verts |

```bash
dotnet test src/NsandaGest.sln
dotnet run --project src/NsandaGest.App
```

Invariants : [`docs/invariants.md`](../docs/invariants.md)  
Prompt pour finir le produit : [`PROMPT-IMPLEMENTATION.md`](../PROMPT-IMPLEMENTATION.md)
