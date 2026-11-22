from textual.app import App

from tui.screens.scan_screen import ScanScreen


class NetworkScannerApp(App):
    """
    Network discovery terminal user interface.
    """

    TITLE = "NETUI - Network Discovery Scanner"

    BINDINGS = [
        ("q", "quit", "Quit"),
        ("r", "restart", "Restart"),
        ("c", "cancel", "Cancel"),
    ]

    CSS = """
    Screen {
        layout: vertical;
    }
    """

    def on_mount(self) -> None:
        self.push_screen(ScanScreen())

    def action_quit(self) -> None:
        screen = self.screen

        if hasattr(screen, "cancel_scan"):
            screen.cancel_scan()

        self.exit()

    def action_restart(self) -> None:
        screen = self.screen

        if hasattr(screen, "restart_scan"):
            screen.restart_scan()

    def action_cancel(self) -> None:
        screen = self.screen

        if hasattr(screen, "cancel_scan"):
            screen.cancel_scan()


if __name__ == "__main__":
    NetworkScannerApp().run()
