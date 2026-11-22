import socket

def get_local_ip():
    """
    Determine the local LAN IP address.
    """

    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)

    try:
        sock.connect(("8.8.8.8", 80))
        return sock.getsockname()[0]

    except OSError:
        return None

    finally:
        sock.close()
