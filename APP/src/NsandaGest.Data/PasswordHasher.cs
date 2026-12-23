using System.Security.Cryptography;

namespace NsandaGest.Data;

public static class PasswordHasher
{
    private const int SaltSize = 16;
    private const int HashSize = 32;
    private const int Iterations = 100_000;

    public static string Hacher(string motDePasse)
    {
        if (string.IsNullOrEmpty(motDePasse))
            throw new ArgumentException("Le mot de passe ne peut pas être vide.", nameof(motDePasse));

        var sel = RandomNumberGenerator.GetBytes(SaltSize);
        var hash = Rfc2898DeriveBytes.Pbkdf2(
            motDePasse,
            sel,
            Iterations,
            HashAlgorithmName.SHA256,
            HashSize);

        return $"PBKDF2$SHA256${Iterations}${Convert.ToBase64String(sel)}${Convert.ToBase64String(hash)}";
    }

    public static bool Verifier(string motDePasse, string motDePasseHache)
    {
        if (string.IsNullOrEmpty(motDePasse) || string.IsNullOrEmpty(motDePasseHache))
            return false;

        var parties = motDePasseHache.Split('$');
        if (parties.Length != 5 || parties[0] != "PBKDF2" || parties[1] != "SHA256")
            return false;

        if (!int.TryParse(parties[2], out var iterations))
            return false;

        byte[] sel;
        byte[] hashAttendu;
        try
        {
            sel = Convert.FromBase64String(parties[3]);
            hashAttendu = Convert.FromBase64String(parties[4]);
        }
        catch
        {
            return false;
        }

        var hashCalcule = Rfc2898DeriveBytes.Pbkdf2(
            motDePasse,
            sel,
            iterations,
            HashAlgorithmName.SHA256,
            hashAttendu.Length);

        return CryptographicOperations.FixedTimeEquals(hashCalcule, hashAttendu);
    }
}
