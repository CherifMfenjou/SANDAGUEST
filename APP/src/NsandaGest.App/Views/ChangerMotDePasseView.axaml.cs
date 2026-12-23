using Avalonia.Controls;

namespace NsandaGest.App.Views;

public partial class ChangerMotDePasseView : UserControl
{
    public ChangerMotDePasseView()
    {
        InitializeComponent();
        AttachedToVisualTree += (_, _) => TxtAncienMdp.Focus();
    }
}
