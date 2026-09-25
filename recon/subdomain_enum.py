import dns.resolver
import requests


def is_alive(domain):

    try:
        requests.get(f"http://{domain}", timeout=2)
        return True
    except requests.RequestException:
        try:
            requests.get(f"https://{domain}", timeout=2)
            return True
        except requests.RequestException:
            return False


def enumerate_subdomains(domain, wordlist_file):

    discovered = []
    live_subdomains = []
    dead_count = 0

    with open(wordlist_file, "r") as f:
        subdomains = f.read().splitlines()

    for sub in subdomains:
        full_domain = f"{sub}.{domain}"

        try:
            dns.resolver.resolve(full_domain, "A")

            print(f"[+] FOUND: {full_domain}")
            discovered.append(full_domain)

            if is_alive(full_domain):
                print(f"[🔥] LIVE: {full_domain}")
                live_subdomains.append(full_domain)
            else:
                print(f"[!] NO RESPONSE: {full_domain}")
                dead_count += 1

        except dns.exception.DNSException:
            print(f"[-] DEAD (DNS FAIL): {full_domain}")
            dead_count += 1

    return discovered, live_subdomains, dead_count
