import socket


def resolve_addresses(target: str) -> list[str]:
    try:
        records = socket.getaddrinfo(
            target,
            0,
            type=socket.SOCK_STREAM,
        )
    except socket.gaierror as exc:
        raise ValueError(
            f"Could not resolve target {target!r}: {exc}"
        ) from exc

    addresses = []
    for record in records:
        address = record[4][0]
        if address not in addresses:        #blya
            addresses.append(address)

    if not addresses:
        raise ValueError(f"No IP addresses found for target {target!r}")

    return addresses