using Avalonia;
using Avalonia.Controls.ApplicationLifetimes;
using Avalonia.Markup.Xaml;
using NsandaGest.App.ViewModels;

namespace NsandaGest.App;

public partial class App : Application
{
    private readonly Func<IClassicDesktopStyleApplicationLifetime, MainViewModel>? _viewModelFactory;

    // Constructeur sans paramètre requis par le designer XAML Avalonia
    public App()
    {
    }

    public App(Func<IClassicDesktopStyleApplicationLifetime, MainViewModel> viewModelFactory)
    {
        _viewModelFactory = viewModelFactory;
    }

    public override void Initialize()
    {
        AvaloniaXamlLoader.Load(this);
    }

    public override void OnFrameworkInitializationCompleted()
    {
        if (ApplicationLifetime is IClassicDesktopStyleApplicationLifetime desktop)
        {
            if (_viewModelFactory is not null)
            {
                var vm = _viewModelFactory(desktop);
                desktop.MainWindow = new MainWindow(vm);
            }
            else
            {
                desktop.MainWindow = new MainWindow();
            }
        }

        base.OnFrameworkInitializationCompleted();
    }
}
