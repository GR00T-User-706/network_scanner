from textual.widgets import DataTable


class HostTable(DataTable):
    """
    Displays discovered hosts.
    """

    DEFAULT_CSS = """
    HostTable {
        height: 1fr;
        margin: 0 2;
    }
    """

    def __init__(self):
        super().__init__(
            id="hosts",
            zebra_stripes=True,
        )

        self.add_columns(
            "IP Address",
            "Hostname",
            "Status",
        )

    def clear_hosts(self) -> None:
        self.clear()

    def update_hosts(self, alive_hosts) -> None:
        existing_ips = {
            str(row_key.value)
            for row_key in self.rows
        }

        for ip in alive_hosts:

            if ip in existing_ips:
                continue

            self.add_row(
                ip,
                "Resolving...",
                "UP",
                key=ip,
            )

    def update_hostname(
        self,
        ip: str,
        hostname: str | None,
    ) -> None:

        try:
            self.update_cell(
                ip,
                "Hostname",
                hostname or "-",
            )

        except Exception:
            pass
