from concurrent.futures import ThreadPoolExecutor

import requests

from recon.target import Target

# Extensions to test
EXTENSIONS = ["", ".php", ".html", ".json", ".txt", ".bak", ".zip"]

HEADERS = {"User-Agent": "Mozilla/5.0"}


def check_path(target: Target, word: str, ext: str):

    url = f"{target.base_url}/{word}{ext}"

    try:
        response = requests.get(url, headers=HEADERS, timeout=3)

        if response.status_code in [200, 301, 302, 403]:
            print(f"[🔥] FOUND → {url} ({response.status_code})")
            return {"url": url, "status": response.status_code}

    except requests.exceptions.RequestException:
        pass

    return None


def fuzz_directories(target: Target, wordlist_file, threads=40):

    print(f"\n[+] Directory fuzzing on {target.base_url}  (smart + threaded)...\n")

    found_paths = []

    try:
        with open(wordlist_file, "r") as f:
            words = f.read().splitlines()
    except FileNotFoundError:
        print("[!] Wordlist file not found")
        return []

    # Generate tasks (word + extension)
    tasks = [(word, ext) for word in words for ext in EXTENSIONS]

    # Threaded execution
    with ThreadPoolExecutor(max_workers=threads) as executor:
        results = executor.map(lambda t: check_path(target, t[0], t[1]), tasks)

        for result in results:
            if result:
                found_paths.append(result)

    if not found_paths:
        print("[-] No interesting directories found")

    return found_paths
