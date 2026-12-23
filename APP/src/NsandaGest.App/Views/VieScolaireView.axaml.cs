using Avalonia.Controls;
using NsandaGest.App.ViewModels;

namespace NsandaGest.App.Views;

public partial class VieScolaireView : UserControl
{
    public VieScolaireView()
    {
        InitializeComponent();
    }

    private void SurFiltreSanctionChangee(object? sender, TextChangedEventArgs e)
    {
        if (sender is TextBox zone && DataContext is VieScolaireViewModel vm)
            vm.FiltreEleveSanction = zone.Text ?? string.Empty;
    }
}
