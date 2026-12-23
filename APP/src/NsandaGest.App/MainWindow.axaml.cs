using Avalonia.Controls;
using NsandaGest.App.ViewModels;

namespace NsandaGest.App;

public partial class MainWindow : Window
{
    public MainWindow()
    {
        InitializeComponent();
    }

    public MainWindow(MainViewModel viewModel) : this()
    {
        DataContext = viewModel;
    }
}
