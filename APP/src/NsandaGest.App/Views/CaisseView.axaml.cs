using Avalonia.Controls;
using NsandaGest.App.ViewModels;

namespace NsandaGest.App.Views;

public partial class CaisseView : UserControl
{
    public CaisseView()
    {
        InitializeComponent();
    }

    private void SurRechercheChangee(object? sender, TextChangedEventArgs e)
    {
        if (sender is TextBox zone && DataContext is CaisseViewModel vm)
            vm.TexteRecherche = zone.Text ?? string.Empty;
    }

    private void SurMontantChangee(object? sender, TextChangedEventArgs e)
    {
        if (sender is TextBox zone && DataContext is CaisseViewModel vm)
            vm.MontantSaisi = zone.Text ?? string.Empty;
    }
}
