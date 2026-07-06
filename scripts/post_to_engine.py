#!/usr/bin/env python3
import json, sys, os, urllib.request, urllib.error
from datetime import datetime, timezone

ENGINE_URL = os.environ.get("ENFORCEMENT_ENGINE_URL", "").rstrip("/")

def post_block(invariant_id, artifact, why_blocked, axiom_failed=None, found_hosts=None, evidence_paths=None, remediation=None):
    if not ENGINE_URL:
        print("[engine] ENFORCEMENT_ENGINE_URL not set — skipping.")
        return
    payload = {
        "invariantId": invariant_id,
        "artifact": artifact,
        "verdict": "BLOCKED",
        "whyBlocked": why_blocked,
        "axiomFailed": axiom_failed or "",
        "foundHosts": found_hosts or [],
        "evidencePaths": evidence_paths or [],
        "remediation": remediation or [],
        "timestamp": datetime.now(timezone.utc).isoformat(),
    }
    data = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(f"{ENGINE_URL}/api/validator", data=data, headers={"Content-Type": "application/json"}, method="POST")
    try:
        with urllib.request.urlopen(req, timeout=10) as resp:
            print(f"[engine] BLOCKED posted: {json.loads(resp.read())}")
    except Exception as e:
        print(f"[engine] POST failed: {e}")

if __name__ == "__main__":
    if len(sys.argv) < 4:
        print("Usage: post_to_engine.py <invariant_id> <artifact> <why_blocked>")
        sys.exit(1)
    post_block(sys.argv[1], sys.argv[2], sys.argv[3])
