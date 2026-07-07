#!/usr/bin/env python3
"""
Registry Provenance Validator
Checks package-lock.json for disallowed registry hosts.
Authority: Registry Canon v1.0
Invariant: No hidden dependency authority.
"""
import json
import sys
import re
from pathlib import Path

LOCKFILE = Path("package-lock.json")

ALLOWED_REGISTRIES = {
    "registry.npmjs.org",
}

def extract_hosts(lockfile: dict) -> set[str]:
    hosts = set()
    raw = json.dumps(lockfile)
    urls = re.findall(r'https?://([^/\s"]+)', raw)
    for host in urls:
        # strip trailing slashes, ports
        host = host.split(":")[0].rstrip("/")
        if "." in host:
            hosts.add(host)
    return hosts

def main():
    if not LOCKFILE.exists():
        print("FAIL: package-lock.json not found.")
        sys.exit(1)

    lockfile = json.loads(LOCKFILE.read_text())
    found_hosts = extract_hosts(lockfile)
    disallowed = found_hosts - ALLOWED_REGISTRIES - {
        # known CDN/non-registry hosts that appear in lockfiles
        "nodejs.org", "github.com", "codeload.github.com"
    }

    if not disallowed:
        print(f"OK: all registry hosts are canonical ({', '.join(sorted(found_hosts & ALLOWED_REGISTRIES))}).")
        sys.exit(0)

    print("FAIL: package-lock.json contains disallowed registry hosts.\n")
    print("Found:")
    for host in sorted(disallowed):
        print(f"- {host}")
    print("\nWhy this is blocked:")
    print("- lockfiles are authority objects for dependency resolution")
    print("- private registry hosts make builds non-portable outside the internal network")
    print("- external contributors and CI environments may fail with misleading install errors")
    print("- non-canonical registries break the invariant: no hidden dependency authority")
    print("\nWhat to do instead:")
    print("1. Remove node_modules and package-lock.json")
    print("2. Ensure .npmrc points to https://registry.npmjs.org/")
    print("3. Regenerate the lockfile from a clean environment")
    print("4. Commit the regenerated file")
    sys.exit(1)

if __name__ == "__main__":
    main()
