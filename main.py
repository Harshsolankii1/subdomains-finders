import dns.resolver
from concurrent.futures import ThreadPoolExecutor
import threading

domain = input("Enter Domain: ").strip()

# Fast DNS resolvers
resolver = dns.resolver.Resolver()
resolver.nameservers = [
    "1.1.1.1",  # Cloudflare
    "8.8.8.8"   # Google
]
resolver.timeout = 2
resolver.lifetime = 2

lock = threading.Lock()

live_count = 0


def scan_subdomain(sub):
    global live_count

    sub = sub.strip()

    if not sub:
        return

    full_domain = f"{sub}.{domain}"

    try:
        answers = resolver.resolve(full_domain, "A")

        ip = answers[0].to_text()

        with lock:
            live_count += 1
            print(f"[+] {full_domain} -> {ip}")

            with open("live.txt", "a", encoding="utf-8") as f:
                f.write(f"{full_domain}\n")

    except Exception:
        pass


with open("wordlists/subdomains.txt", "r", encoding="utf-8", errors="ignore") as file:
    subdomains = file.readlines()

# Clear previous results
open("live.txt", "w").close()

print(f"\n[*] Loaded {len(subdomains)} subdomains")
print("[*] Starting scan...\n")

with ThreadPoolExecutor(max_workers=200) as executor:
    executor.map(scan_subdomain, subdomains)

print("\n" + "=" * 50)
print(f"[+] Total Live Subdomains Found: {live_count}")
print("[+] Results saved in live.txt")
print("=" * 50)