import concurrent.futures
import ipaddress
import socket
import threading
import time

from .get_ip import get_local_ip
from .ping_host import ping_host


MAX_WORKERS = 64


def get_hostname(ip):
    """
    Attempt reverse DNS lookup.

    Returns:
        Hostname string if available
        None if lookup fails
    """

    try:
        hostname, _, _ = socket.gethostbyaddr(ip)
        return hostname

    except Exception:
        return None


def scan_network(stop_event=None):
    """
    Discover the local /24 network and scan for responding hosts.

    Yields scan updates as dictionaries.
    """

    if stop_event is None:
        stop_event = threading.Event()

    local_ip = get_local_ip()

    if not local_ip:
        yield {
            "error": "Could not determine local IP address."
        }
        return

    network = ipaddress.ip_network(
        f"{local_ip}/24",
        strict=False,
    )

    hosts = list(network.hosts())
    total = len(hosts)

    alive_hosts = []
    scanned = 0
    current_ip = "Starting..."
    start_time = time.time()

    executor = concurrent.futures.ThreadPoolExecutor(
        max_workers=MAX_WORKERS
    )

    try:
        futures = {
            executor.submit(ping_host, ip): ip
            for ip in hosts
        }

        while futures:

            if stop_event.is_set():
                for future in futures:
                    future.cancel()
                break

            done, _ = concurrent.futures.wait(
                futures,
                timeout=0.1,
                return_when=concurrent.futures.FIRST_COMPLETED,
            )

            if not done:
                continue

            for future in done:

                ip = futures.pop(future)

                scanned += 1
                current_ip = str(ip)

                try:
                    result = future.result()

                    if result and result not in alive_hosts:
                        alive_hosts.append(result)

                except Exception:
                    pass

                alive_hosts.sort(
                    key=lambda address: int(
                        ipaddress.ip_address(address)
                    )
                )

                yield {
                    "local_ip": local_ip,
                    "network": network,
                    "total": total,
                    "scanned": scanned,
                    "current_ip": current_ip,
                    "alive_hosts": alive_hosts.copy(),
                    "elapsed": time.time() - start_time,
                    "complete": False,
                }

        if stop_event.is_set():

            yield {
                "local_ip": local_ip,
                "network": network,
                "total": total,
                "scanned": scanned,
                "current_ip": "Cancelled",
                "alive_hosts": alive_hosts.copy(),
                "elapsed": time.time() - start_time,
                "complete": False,
                "cancelled": True,
            }

            return

        yield {
            "local_ip": local_ip,
            "network": network,
            "total": total,
            "scanned": scanned,
            "current_ip": "Complete",
            "alive_hosts": alive_hosts.copy(),
            "elapsed": time.time() - start_time,
            "complete": True,
        }

    finally:
        executor.shutdown(
            wait=False,
            cancel_futures=True,
        )
