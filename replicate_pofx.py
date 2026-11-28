#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
# PoF-X public API replication script (version 1.0.2, 2026-11-28).
# Calls the public PoF-X API, sends each request twice, checks that verdict content is byte-equal,
# writes raw responses with sha256, and compares with a recorded SHA256SUMS file if one is given.
# Standard library only. The API key is read from the environment and is never printed or written.
#
# Usage:
#   PFX_KEY=pfk_... python3 replicate_pofx.py --out out_run1 [--av-pack av_following_demo.pofxpack] [--expected recorded/SHA256SUMS]
#
# Exit code: 0 all checks pass, 1 a determinism or expected-hash mismatch, 2 a call failed.

import argparse
import hashlib
import json
import os
import sys
import urllib.request

BASE = "https://platform.ethtopology.com"

# Keys whose values may differ between two identical calls (times, ids, quota counters).
VOLATILE = {"runs_left_today", "gate_and_barriers_ms",  # observed per-call fields of check_own_pack
            "time", "timestamp", "served_at", "request_id", "latency_ms", "elapsed_ms",
            "remaining", "quota", "limit_remaining", "server_time"}


def call(path, body, key):
    data = json.dumps(body, sort_keys=True).encode("utf-8")
    req = urllib.request.Request(BASE + path, data=data, method="POST",
                                 headers={"Content-Type": "application/json",
                                          "User-Agent": "pofx-replicate/1.0.2 (+https://doi.org/10.5281/zenodo.24623441)"})
    if key:
        req.add_header("Authorization", "Bearer " + key)
    with urllib.request.urlopen(req, timeout=60) as resp:
        return resp.read()


def strip_volatile(obj):
    if isinstance(obj, dict):
        return {k: strip_volatile(v) for k, v in obj.items() if k not in VOLATILE}
    if isinstance(obj, list):
        return [strip_volatile(v) for v in obj]
    return obj


def canon(raw):
    return json.dumps(strip_volatile(json.loads(raw)), sort_keys=True,
                      separators=(",", ":"), ensure_ascii=False).encode("utf-8")


def sha(b):
    return hashlib.sha256(b).hexdigest()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    ap.add_argument("--av-pack", help="text file holding the section 14 example pack")
    ap.add_argument("--expected", help="SHA256SUMS of the canonical outputs of a recorded run")
    a = ap.parse_args()
    key = os.environ.get("PFX_KEY", "")
    os.makedirs(a.out, exist_ok=True)

    cases = [
        ("check_rules_marpol_sulphur", "/api/tools/check_rules",
         {"pack": "marpol_vi_sulphur_global",
          "records": [{"sulphur_content": "0.41"}, {"sulphur_content": "0.62"}]}),
    ]
    if a.av_pack:
        with open(a.av_pack, encoding="utf-8") as f:
            cases.append(("check_own_pack_av_following_demo", "/api/tools/check_own_pack",
                          {"pack_text": f.read(),
                           "records": [{"speed": "30", "gap": "40", "lateral_offset": "0.1"}]}))

    sums, ok = {}, True
    for name, path, body in cases:
        try:
            r1 = call(path, body, key)
            r2 = call(path, body, key)
        except Exception as e:  # report the failure without any secret
            print(json.dumps({"case": name, "error": type(e).__name__}))
            return 2
        for i, r in ((1, r1), (2, r2)):
            with open(os.path.join(a.out, f"{name}_raw{i}.json"), "wb") as f:
                f.write(r)
        c1, c2 = canon(r1), canon(r2)
        with open(os.path.join(a.out, f"{name}_canonical.json"), "wb") as f:
            f.write(c1)
        same = c1 == c2
        ok = ok and same
        sums[f"{name}_canonical.json"] = sha(c1)
        print(json.dumps({"case": name, "raw1_sha256": sha(r1), "raw2_sha256": sha(r2),
                          "canonical_sha256": sha(c1), "deterministic": same}))

    with open(os.path.join(a.out, "SHA256SUMS"), "w") as f:
        for n in sorted(sums):
            f.write(f"{sums[n]}  {n}\n")

    if a.expected:
        exp = {}
        with open(a.expected) as f:
            for line in f:
                h, n = line.split()
                exp[n] = h
        for n in sorted(set(exp) | set(sums)):
            match = exp.get(n) is not None and exp.get(n) == sums.get(n)
            ok = ok and match
            print(json.dumps({"file": n, "matches_recorded": match}))

    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
