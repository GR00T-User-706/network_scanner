from textual.widgets import Label


class NetworkInfo(Label):
    """
    Displays local network information.
    """

    DEFAULT_CSS = """
    NetworkInfo {
        height: auto;
        padding: 1 2;
    }
    """

    def __init__(self):
        super().__init__(
            "Local IP: discovering...\n"
            "Network:  discovering...\n"
            "Threads: 64"
        )

    def update_info(self, local_ip, network) -> None:
        self.update(
            f"Local IP: {local_ip}\n"
            f"Network:  {network}\n"
            f"Threads: 64"
        )
