from textual.widgets import ProgressBar


class ScanProgress(ProgressBar):
    """
    Displays scan completion progress.
    """

    DEFAULT_CSS = """
    ScanProgress {
        margin: 0 2;
    }
    """

    def __init__(self):
        super().__init__(
            total=1,
            show_eta=False,
        )

    def update_progress(
        self,
        scanned: int,
        total: int,
    ) -> None:

        self.update(
            total=total,
            progress=scanned,
        )
