import functools
import threading

from textual.app import ComposeResult
from textual.containers import Vertical
from textual.screen import Screen
from textual.widgets import Footer, Header

from src.backend.scanner import get_hostname, scan_network

from tui.widgets.host_table import HostTable
from tui.widgets.network_info import NetworkInfo
from tui.widgets.scan_progress import ScanProgress
from tui.widgets.scan_status import ScanStatus


class ScanScreen(Screen):
    """
    Main network scanning screen.
    """

    def __init__(self, **kwargs):
        super().__init__(**kwargs)

        self.stop_event = threading.Event()
        self.scan_running = False
        self.scan_id = 0
        self.hostname_workers = set()

    def compose(self) -> ComposeResult:
        yield Header()

        with Vertical():
            yield NetworkInfo()
            yield ScanProgress()
            yield ScanStatus()
            yield HostTable()

        yield Footer()

    def on_mount(self) -> None:
        self.start_scan()

    def start_scan(self) -> None:
        """
        Start a new network scan.
        """

        if self.scan_running:
            return

        self.stop_event = threading.Event()
        self.scan_running = True
        self.scan_id += 1

        current_scan_id = self.scan_id

        self.hostname_workers.clear()

        self.query_one(HostTable).clear_hosts()

        self.query_one(ScanStatus).show_message(
            "Starting network scan..."
        )

        worker = functools.partial(
            self.run_scan,
            current_scan_id,
            self.stop_event,
        )

        self.app.run_worker(
            worker,
            name="network_scan",
            group="scan",
            description="Scanning the local network",
            exit_on_error=False,
            exclusive=True,
            thread=True,
        )

    def run_scan(
        self,
        scan_id: int,
        stop_event: threading.Event,
    ) -> None:
        """
        Run the synchronous network scanner in a background thread.
        """

        try:
            for update in scan_network(stop_event):

                self.app.call_from_thread(
                    self.handle_scan_update,
                    scan_id,
                    update,
                )

                if update.get("complete"):
                    break

                if update.get("cancelled"):
                    break

        except Exception as error:

            self.app.call_from_thread(
                self.handle_scan_error,
                scan_id,
                str(error),
            )

    def handle_scan_update(
        self,
        scan_id: int,
        data: dict,
    ) -> None:
        """
        Process scanner updates on the Textual event loop.
        """

        if scan_id != self.scan_id:
            return

        if not self.is_attached:
            return

        if "error" in data:

            self.scan_running = False

            self.query_one(ScanStatus).show_error(
                data["error"]
            )

            return

        self.query_one(NetworkInfo).update_info(
            data["local_ip"],
            data["network"],
        )

        self.query_one(ScanProgress).update_progress(
            data["scanned"],
            data["total"],
        )

        self.query_one(ScanStatus).update_status(
            data
        )

        alive_hosts = data["alive_hosts"]

        host_table = self.query_one(HostTable)

        host_table.update_hosts(
            alive_hosts
        )

        for ip in alive_hosts:

            if ip in self.hostname_workers:
                continue

            self.hostname_workers.add(ip)

            worker = functools.partial(
                self.resolve_hostname,
                ip,
            )

            self.app.run_worker(
                worker,
                name=f"hostname_{ip}",
                group="hostname",
                description=f"Resolving hostname for {ip}",
                exit_on_error=False,
                thread=True,
            )

        if data.get("cancelled"):

            self.scan_running = False

            self.query_one(ScanStatus).show_message(
                "Scan cancelled."
            )

            return

        if data.get("complete"):

            self.scan_running = False

    def handle_scan_error(
        self,
        scan_id: int,
        error: str,
    ) -> None:
        """
        Display a scanner error on the Textual event loop.
        """

        if scan_id != self.scan_id:
            return

        if not self.is_attached:
            return

        self.scan_running = False

        self.query_one(ScanStatus).show_error(
            error
        )

    def resolve_hostname(self, ip: str) -> None:
        """
        Resolve a discovered host's hostname in a background thread.
        """

        hostname = get_hostname(ip)

        self.app.call_from_thread(
            self.update_hostname,
            ip,
            hostname,
        )

    def update_hostname(
        self,
        ip: str,
        hostname: str | None,
    ) -> None:
        """
        Update a host row with its resolved hostname.
        """

        if not self.is_attached:
            return

        self.query_one(HostTable).update_hostname(
            ip,
            hostname,
        )

    def cancel_scan(self) -> None:
        """
        Request cancellation of the current scan.
        """

        if not self.scan_running:
            return

        self.stop_event.set()

        self.query_one(ScanStatus).show_message(
            "Cancelling scan..."
        )

    def restart_scan(self) -> None:
        """
        Cancel the current scan and start a new one.
        """

        if self.scan_running:
            self.stop_event.set()
            self.scan_running = False

        self.start_scan()

    def on_unmount(self) -> None:
        """
        Request cancellation when leaving the screen.
        """

        self.stop_event.set()
        self.scan_running = False
