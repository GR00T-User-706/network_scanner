import subprocess

PING_TIMEOUT = 1


def ping_host(ip):
    """
    Ping a single IP address.

    Returns the IP address if alive,
    otherwise None.
    """

    try:
        result = subprocess.run(
            [
                "ping",
                "-c", "1",
                "-W", str(PING_TIMEOUT),
                str(ip),
            ],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )

        if result.returncode == 0:
            return str(ip)

    except Exception:
        pass

    return None
