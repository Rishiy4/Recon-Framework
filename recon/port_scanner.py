import nmap


def scan_ports(target):

    scanner = nmap.PortScanner()

    print(f"\n[+] Scanning {target} (services + versions)...")

    try:
        scanner.scan(target, arguments="-sV -T4 -F")

        hosts = scanner.all_hosts()

        if not hosts:
            print(f"[!] No hosts found for {target}")
            return []

        open_ports = []

        for host in hosts:
            print(f"[+] Host detected: {host}")

            for proto in scanner[host].all_protocols():
                ports = scanner[host][proto].keys()

                for port in ports:
                    port_data = scanner[host][proto][port]

                    if port_data["state"] == "open":
                        service = port_data.get("name", "")
                        product = port_data.get("product", "")
                        version = port_data.get("version", "")

                        print(
                            f"[🔥] {host}:{port} OPEN → {service} {product} {version}"
                        )

                        open_ports.append(
                            {
                                "port": port,
                                "service": service,
                                "product": product,
                                "version": version,
                            }
                        )

        if not open_ports:
            print(f"[-] No open ports found on {target}")

        return open_ports

    except nmap.PortScannerError as e:
        print(f"[!] Error scanning {target}: {e}")
        return []
