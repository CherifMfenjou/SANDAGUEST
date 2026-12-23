using System.Globalization;
using Avalonia.Data.Converters;

namespace NsandaGest.App.Converters;

/// <summary>
/// Relie un texte de date (JJ/MM/AAAA, AAAA-MM-JJ ou AAAA-MM) à un CalendarDatePicker.
/// </summary>
public sealed class DateTexteConverter : IValueConverter
{
    private static readonly string[] FormatsJour =
    {
        "yyyy-MM-dd", "dd/MM/yyyy", "d/M/yyyy", "dd-MM-yyyy"
    };

    public object? Convert(object? value, Type targetType, object? parameter, CultureInfo culture)
    {
        if (value is not string texte || string.IsNullOrWhiteSpace(texte))
            return null;

        var brut = texte.Trim();
        var format = parameter as string;

        if (format == "yyyy-MM" && DateTime.TryParseExact(
                brut, "yyyy-MM", CultureInfo.InvariantCulture, DateTimeStyles.None, out var mois))
            return mois;

        if (DateTime.TryParseExact(
                brut, FormatsJour, CultureInfo.InvariantCulture, DateTimeStyles.None, out var jour))
            return jour;

        return DateTime.TryParse(brut, culture, DateTimeStyles.None, out var souple) ? souple : null;
    }

    public object? ConvertBack(object? value, Type targetType, object? parameter, CultureInfo culture)
    {
        if (value is not DateTime date)
            return string.Empty;

        var format = parameter as string;
        if (string.IsNullOrWhiteSpace(format))
            format = "yyyy-MM-dd";

        return date.ToString(format, CultureInfo.InvariantCulture);
    }
}
