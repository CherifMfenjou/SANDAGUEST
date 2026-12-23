using System.Globalization;
using Avalonia.Data.Converters;
using NsandaGest.Core.Langue;

namespace NsandaGest.App.Converters;

public sealed class TexteUiConverter : IValueConverter
{
    public object? Convert(object? value, Type targetType, object? parameter, CultureInfo culture)
        => parameter is string cle ? LangueUi.T(cle) : value;

    public object? ConvertBack(object? value, Type targetType, object? parameter, CultureInfo culture)
        => throw new NotSupportedException();
}
