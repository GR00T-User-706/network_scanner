from textual.widgets import Label


class ScanStatus(Label):
    """
    Displays scan state and timing information.
    """

    DEFAULT_CSS = """
    ScanStatus {
        height: auto;
        padding: 1 2;
    }
    """

    def __init__(self):
        super().__init__("Preparing scan...")

    def update_status(self, data) -> None:
        if data.get("complete"):
            self.update(
                f"SCAN COMPLETE | "
                f"{data['scanned']}/{data['total']} hosts scanned | "
                f"{len(data['alive_hosts'])} hosts found | "
                f"{data['elapsed']:.2f}s"
            )
            return

        self.update(
            f"Scanning {data['scanned']}/{data['total']} | "
            f"Current: {data['current_ip']} | "
            f"Found: {len(data['alive_hosts'])} | "
            f"Elapsed: {data['elapsed']:.1f}s"
        )

    def show_error(self, error: str) -> None:
        self.update(f"[!] {error}")

    def show_message(self, message: str) -> None:
        self.update(message)
