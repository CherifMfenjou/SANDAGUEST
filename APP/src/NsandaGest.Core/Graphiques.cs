using System.Globalization;
using System.Text;
using NsandaGest.Core.Langue;

namespace NsandaGest.Core;

public sealed record PartCamembert(string Libelle, string Detail, string Couleur, string PathData);

public sealed record BandeVerticale(string Libelle, string ValeurTexte, double Hauteur, string Couleur);

public sealed record MarqueurCourbe(string Libelle, string ValeurTexte, double X, double Y);

public static class Graphiques
{
    public const double CourbeLargeur = 520;
    public const double CourbeHauteur = 176;

    public static IReadOnlyList<PartCamembert> Camembert(
        IReadOnlyList<(string Libelle, int Valeur, string Couleur)> parts,
        double cx = 100,
        double cy = 100,
        double r = 88)
    {
        var total = parts.Sum(p => Math.Max(0, p.Valeur));
        if (total <= 0)
            return new[] { new PartCamembert(LangueUi.EstAnglais ? "No data" : "Aucune donnée", "0", "#E5E7EB", Cercle(cx, cy, r)) };

        var nonNuls = parts.Where(p => p.Valeur > 0).ToList();
        if (nonNuls.Count == 1)
        {
            var seul = nonNuls[0];
            return new[]
            {
                new PartCamembert(seul.Libelle, TextePart(seul.Valeur, total), seul.Couleur, Cercle(cx, cy, r))
            };
        }

        var liste = new List<PartCamembert>();
        var angle = 0.0;
        foreach (var part in parts)
        {
            if (part.Valeur <= 0) continue;
            var balayage = 360.0 * part.Valeur / total;
            liste.Add(new PartCamembert(
                part.Libelle,
                TextePart(part.Valeur, total),
                part.Couleur,
                Secteur(cx, cy, r, angle, balayage)));
            angle += balayage;
        }

        return liste;
    }

    public static (string Ligne, string Aire, IReadOnlyList<MarqueurCourbe> Points) Courbe(
        IReadOnlyList<(string Libelle, int Valeur)> series)
    {
        if (series.Count == 0)
            return ("", "", Array.Empty<MarqueurCourbe>());

        const double padG = 10;
        const double padD = 10;
        const double padH = 14;
        const double padB = 10;
        var max = Math.Max(1, series.Max(s => s.Valeur));
        var largeurUtile = CourbeLargeur - padG - padD;
        var hauteurUtile = CourbeHauteur - padH - padB;
        var points = new List<MarqueurCourbe>(series.Count);
        var ligne = new StringBuilder();

        for (var i = 0; i < series.Count; i++)
        {
            var x = padG + (series.Count == 1 ? largeurUtile / 2 : largeurUtile * i / (series.Count - 1));
            var y = padH + hauteurUtile * (1 - series[i].Valeur / (double)max);
            points.Add(new MarqueurCourbe(series[i].Libelle, FormaterCourt(series[i].Valeur), x - 4, y - 4));
            ligne.Append(i == 0 ? $"M {N(x)},{N(y)}" : $" L {N(x)},{N(y)}");
        }

        var yBas = CourbeHauteur - padB;
        var aire = new StringBuilder();
        aire.Append($"M {N(points[0].X + 4)},{N(yBas)}");
        foreach (var p in points)
            aire.Append($" L {N(p.X + 4)},{N(p.Y + 4)}");
        aire.Append($" L {N(points[^1].X + 4)},{N(yBas)} Z");

        return (ligne.ToString(), aire.ToString(), points);
    }

    public static IReadOnlyList<BandeVerticale> Bandes(
        IReadOnlyList<(string Libelle, int Valeur, string Couleur)> items,
        double hauteurMax = 132)
    {
        var max = Math.Max(1, items.Count == 0 ? 1 : items.Max(i => i.Valeur));
        return items
            .Select(i => new BandeVerticale(
                i.Libelle,
                i.Valeur.ToString(CultureInfo.InvariantCulture),
                Math.Max(8, Math.Round(hauteurMax * i.Valeur / max, 1)),
                i.Couleur))
            .ToList();
    }

    public static string SvgCourbe(IReadOnlyList<(string Libelle, int Valeur)> series, string stroke = "#2F5CFF")
    {
        var (ligne, aire, _) = Courbe(series);
        if (string.IsNullOrEmpty(ligne))
            return "<svg viewBox='0 0 520 176' width='100%' height='176'></svg>";

        var labels = string.Join("", series.Select((s, i) =>
        {
            var x = 10 + (series.Count == 1 ? 250 : 500.0 * i / (series.Count - 1));
            return $"<text x='{N(x)}' y='172' text-anchor='middle' font-size='10' fill='#9CA3AF'>{Esc(s.Libelle)}</text>";
        }));

        return $"""
            <svg viewBox="0 0 520 176" width="100%" height="176" preserveAspectRatio="none">
              <path d="{aire}" fill="{stroke}33"/>
              <path d="{ligne}" fill="none" stroke="{stroke}" stroke-width="2.6" stroke-linejoin="round" stroke-linecap="round"/>
              {labels}
            </svg>
            """;
    }

    public static string SvgCamembert(IReadOnlyList<(string Libelle, int Valeur, string Couleur)> parts)
    {
        var slices = Camembert(parts);
        var paths = string.Join("", slices.Select(s =>
            $"<path d=\"{s.PathData}\" fill=\"{s.Couleur}\"/>"));
        return $"""<svg viewBox="0 0 200 200" width="200" height="200">{paths}</svg>""";
    }

    public static string SvgBandes(IReadOnlyList<(string Libelle, int Valeur, string Couleur)> items)
    {
        if (items.Count == 0)
            return "";

        var max = Math.Max(1, items.Max(i => i.Valeur));
        var largeur = Math.Max(280, items.Count * 56);
        var sb = new StringBuilder();
        sb.Append($"<svg viewBox='0 0 {largeur} 180' width='100%' height='180'>");
        for (var i = 0; i < items.Count; i++)
        {
            var h = Math.Max(8, 120.0 * items[i].Valeur / max);
            var x = 16 + i * 56;
            var y = 140 - h;
            sb.Append($"<rect x='{N(x)}' y='{N(y)}' width='36' height='{N(h)}' rx='8' fill='{items[i].Couleur}'/>");
            sb.Append($"<text x='{N(x + 18)}' y='{N(y - 6)}' text-anchor='middle' font-size='11' font-weight='700' fill='#111111'>{items[i].Valeur}</text>");
            sb.Append($"<text x='{N(x + 18)}' y='168' text-anchor='middle' font-size='10' fill='#6B7280'>{Esc(items[i].Libelle)}</text>");
        }

        sb.Append("</svg>");
        return sb.ToString();
    }

    private static string Secteur(double cx, double cy, double r, double debutDeg, double balayageDeg)
    {
        var a0 = (debutDeg - 90) * Math.PI / 180;
        var a1 = (debutDeg + balayageDeg - 90) * Math.PI / 180;
        var x0 = cx + r * Math.Cos(a0);
        var y0 = cy + r * Math.Sin(a0);
        var x1 = cx + r * Math.Cos(a1);
        var y1 = cy + r * Math.Sin(a1);
        var large = balayageDeg > 180 ? 1 : 0;
        return $"M {N(cx)},{N(cy)} L {N(x0)},{N(y0)} A {N(r)},{N(r)} 0 {large} 1 {N(x1)},{N(y1)} Z";
    }

    private static string Cercle(double cx, double cy, double r)
        => $"M {N(cx + r)},{N(cy)} A {N(r)},{N(r)} 0 1 1 {N(cx - r)},{N(cy)} A {N(r)},{N(r)} 0 1 1 {N(cx + r)},{N(cy)} Z";

    private static string TextePart(int valeur, int total)
        => $"{valeur} · {Math.Round(100.0 * valeur / total)} %";

    private static string FormaterCourt(int valeur)
        => valeur >= 1000
            ? (valeur / 1000.0).ToString("0.#", CultureInfo.InvariantCulture) + "k"
            : valeur.ToString(CultureInfo.InvariantCulture);

    private static string N(double v) => v.ToString("0.##", CultureInfo.InvariantCulture);

    private static string Esc(string texte)
        => texte.Replace("&", "&amp;").Replace("<", "&lt;").Replace(">", "&gt;");
}
