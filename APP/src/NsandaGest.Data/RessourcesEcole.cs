namespace NsandaGest.Data;

/// <summary>
/// Gestionnaire centralisé des ressources graphiques et institutionnelles de l'établissement (Logo officiel CSPBN, cartes, armoiries).
/// </summary>
public static class RessourcesEcole
{
    private static JpegInfo? _logoJpeg;
    private static byte[]? _logoPng;

    public static JpegInfo? LogoJpeg()
    {
        if (_logoJpeg is not null) return _logoJpeg;

        foreach (var chemin in new[]
                 {
                     Path.Combine(AppContext.BaseDirectory, "ressources", "logo-ecole.jpg"),
                     Path.Combine(AppContext.BaseDirectory, "logo-ecole.jpg")
                 })
        {
            var jpeg = PdfJpeg.Lire(chemin);
            if (jpeg is not null)
            {
                _logoJpeg = jpeg;
                return jpeg;
            }
        }

        using var flux = typeof(RessourcesEcole).Assembly
            .GetManifestResourceStream("NsandaGest.Data.ressources.logo-ecole.jpg");
        if (flux is null) return null;

        using var mem = new MemoryStream();
        flux.CopyTo(mem);
        var octets = mem.ToArray();
        var lu = PdfJpeg.LireOctets(octets);
        if (lu is JpegInfo info)
            _logoJpeg = info;

        return _logoJpeg;
    }

    public static byte[]? LogoPng()
    {
        if (_logoPng is not null) return _logoPng;

        foreach (var chemin in new[]
                 {
                     Path.Combine(AppContext.BaseDirectory, "ressources", "logo-ecole.png"),
                     Path.Combine(AppContext.BaseDirectory, "logo-ecole.png")
                 })
        {
            if (File.Exists(chemin))
            {
                try
                {
                    _logoPng = File.ReadAllBytes(chemin);
                    return _logoPng;
                }
                catch
                {
                    // Échec silencieux
                }
            }
        }

        using var flux = typeof(RessourcesEcole).Assembly
            .GetManifestResourceStream("NsandaGest.Data.ressources.logo-ecole.png");
        if (flux is null) return null;

        using var mem = new MemoryStream();
        flux.CopyTo(mem);
        _logoPng = mem.ToArray();
        return _logoPng;
    }

    private static readonly Dictionary<string, JpegInfo?> _cacheOfficiel = new(StringComparer.OrdinalIgnoreCase);

    public static JpegInfo? ChargerOfficielJpeg(string nomFichier)
    {
        lock (_cacheOfficiel)
        {
            if (_cacheOfficiel.TryGetValue(nomFichier, out var cached))
                return cached;

            foreach (var chemin in new[]
                     {
                         Path.Combine(AppContext.BaseDirectory, "ressources", "officiel", nomFichier),
                         Path.Combine(AppContext.BaseDirectory, "ressources", nomFichier),
                         Path.Combine(AppContext.BaseDirectory, nomFichier)
                     })
            {
                var jpeg = PdfJpeg.Lire(chemin);
                if (jpeg is not null)
                {
                    _cacheOfficiel[nomFichier] = jpeg;
                    return jpeg;
                }
            }

            using var flux = typeof(RessourcesEcole).Assembly
                .GetManifestResourceStream($"NsandaGest.Data.ressources.officiel.{nomFichier}");
            if (flux is not null)
            {
                using var mem = new MemoryStream();
                flux.CopyTo(mem);
                var octets = mem.ToArray();
                var lu = PdfJpeg.LireOctets(octets);
                if (lu is JpegInfo info)
                {
                    _cacheOfficiel[nomFichier] = info;
                    return info;
                }
            }

            _cacheOfficiel[nomFichier] = null;
            return null;
        }
    }

    public static JpegInfo? CampusSecondaireJpeg() => ChargerOfficielJpeg("campus-secondaire.jpg");
    public static JpegInfo? LogoCspbnJpeg() => ChargerOfficielJpeg("logo-cspbn.jpg") ?? LogoJpeg();
    public static JpegInfo? ArmoiriesCamerounJpeg() => ChargerOfficielJpeg("armoiries-cameroun.jpg");
    public static JpegInfo? MaternelleMaitresseElevesJpeg() => ChargerOfficielJpeg("maternelle-maitresse-eleves.jpg");
    public static JpegInfo? MaternelleAlphabetChiffresJpeg() => ChargerOfficielJpeg("maternelle-alphabet-chiffres.jpg");
    public static JpegInfo? MaternelleGrilleP5GaucheJpeg() => ChargerOfficielJpeg("maternelle-grille-p5-gauche.jpg");
    public static JpegInfo? MaternelleGrilleP5DroiteJpeg() => ChargerOfficielJpeg("maternelle-grille-p5-droite.jpg");
    public static JpegInfo? MaternelleGrilleP4Jpeg() => ChargerOfficielJpeg("maternelle-grille-p4.jpg");
    public static JpegInfo? MaternelleObservationsJpeg() => ChargerOfficielJpeg("maternelle-observations.jpg");
    public static JpegInfo? SmileyAVertJpeg() => ChargerOfficielJpeg("smiley-a-vert.jpg");
    public static JpegInfo? SmileyEcaOrangeJpeg() => ChargerOfficielJpeg("smiley-eca-orange.jpg");
    public static JpegInfo? SmileyNaRougeJpeg() => ChargerOfficielJpeg("smiley-na-rouge.jpg");
}
