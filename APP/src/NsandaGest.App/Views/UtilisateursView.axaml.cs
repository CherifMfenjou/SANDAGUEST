using Avalonia.Controls;
using NsandaGest.App.ViewModels;

namespace NsandaGest.App.Views;

public partial class UtilisateursView : UserControl
{
    public UtilisateursView()
    {
        InitializeComponent();
    }

    private void SurRechercheChangee(object? sender, TextChangedEventArgs e)
    {
        if (sender is TextBox zone && DataContext is UtilisateursViewModel vm)
            vm.RechercheEleveLien = zone.Text ?? string.Empty;
    }
}
