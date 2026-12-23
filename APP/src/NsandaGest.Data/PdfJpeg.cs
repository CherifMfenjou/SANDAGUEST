namespace NsandaGest.Data;

public readonly record struct JpegInfo(int Largeur, int Hauteur, byte[] Octets);

public static class PdfJpeg
{
    public static JpegInfo? Lire(string? chemin)
    {
        if (string.IsNullOrWhiteSpace(chemin) || !File.Exists(chemin))
            return null;

        byte[] data;
        try { data = File.ReadAllBytes(chemin); }
        catch { return null; }

        return LireOctets(data);
    }

    public static JpegInfo? LireOctets(byte[] data)
    {
        if (data.Length < 10 || data[0] != 0xFF || data[1] != 0xD8)
            return null;

        var i = 2;
        while (i < data.Length - 8)
        {
            if (data[i] != 0xFF)
            {
                i++;
                continue;
            }

            var marker = data[i + 1];
            if (marker is 0xD9 or 0xDA)
                break;
            if (marker is 0x00 or 0xFF)
            {
                i++;
                continue;
            }
            if (i + 3 >= data.Length)
                break;

            var len = (data[i + 2] << 8) | data[i + 3];
            if (marker is 0xC0 or 0xC1 or 0xC2)
            {
                if (i + 8 >= data.Length)
                    return null;
                var h = (data[i + 5] << 8) | data[i + 6];
                var w = (data[i + 7] << 8) | data[i + 8];
                if (w > 0 && h > 0)
                    return new JpegInfo(w, h, data);
                return null;
            }

            i += 2 + Math.Max(len, 0);
        }

        return null;
    }
}

public static class PhotosEleves
{
    public static string Dossier => Path.Combine(
        Environment.GetFolderPath(Environment.SpecialFolder.LocalApplicationData),
        "NsandaGest",
        "photos");

    public static string? Copier(string? source, string eleveId)
    {
        if (string.IsNullOrWhiteSpace(source) || string.IsNullOrWhiteSpace(eleveId) || !File.Exists(source))
            return null;

        Directory.CreateDirectory(Dossier);
        var ext = Path.GetExtension(source);
        if (string.IsNullOrWhiteSpace(ext))
            ext = ".jpg";
        var dest = Path.Combine(Dossier, eleveId + ext.ToLowerInvariant());
        File.Copy(source, dest, overwrite: true);
        return dest;
    }
}
