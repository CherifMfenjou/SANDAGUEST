using Avalonia;
using Avalonia.Controls;
using Avalonia.Threading;

namespace NsandaGest.App.Views;

public partial class ConnexionView : UserControl
{
    public ConnexionView()
    {
        InitializeComponent();
        AttachedToVisualTree += SurAttache;
    }

    private void SurAttache(object? sender, VisualTreeAttachmentEventArgs e)
    {
        TxtIdentifiant.Focus();
        PreparerEntree(BlocIdentite, BlocMetiers, PiedGauche, CarteConnexion);
        Dispatcher.UIThread.Post(AnimerEntree, DispatcherPriority.Loaded);
    }

    private static void PreparerEntree(params Control[] controles)
    {
        foreach (var controle in controles)
            controle.Opacity = 0;
    }

    private async void AnimerEntree()
    {
        await Animer(BlocIdentite, 30);
        await Animer(BlocMetiers, 80);
        await Animer(PiedGauche, 60);
        await Animer(CarteConnexion, 40);
    }

    private static async Task Animer(Control controle, int attenteMs)
    {
        if (attenteMs > 0)
            await Task.Delay(attenteMs);

        controle.Opacity = 1;
    }
}
