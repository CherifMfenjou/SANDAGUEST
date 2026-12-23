namespace NsandaGest.Core.Langue;

public static class LangueUi
{
    public const string Francais = "fr";
    public const string Anglais = "en";

    public static string Code { get; private set; } = Francais;

    public static bool EstAnglais => Code == Anglais;

    public static event Action? Changee;

    public static void Definir(string code)
    {
        var normalise = string.Equals(code, Anglais, StringComparison.OrdinalIgnoreCase) ? Anglais : Francais;
        if (Code == normalise) return;
        Code = normalise;
        var handlers = Changee;
        if (handlers is null) return;
        foreach (Action handler in handlers.GetInvocationList())
        {
            try { handler(); }
            catch { }
        }
    }

    public static void Basculer() => Definir(EstAnglais ? Francais : Anglais);

    public static string T(string cle) => Textes.Obtenir(Code, cle);

    public static string T(string cle, string fallback) => Textes.Obtenir(Code, cle, fallback);
}
