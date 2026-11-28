#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
# Example 2 (version 1.0.2): a complete system with the PoF-X kernel installed inside the user's own system (private build,
# under a written agreement). Same pack, same records, same verdicts as the API, with no network in the path.
# It uses only the commands and exit codes published in the pack language (sections 9 and 11):
#   certify <pack>                       0 Tier A, 3 Tier B, 4 will not load
#   seal <pack> -o <sealed>              0 sealed file written, 4 the pack does not load
#   gate <sealed pack> <records.csv>     0 all admitted, 1 a reject, 2 a record without verdict, 4 file refused
#   replay <sealed> <records> <gate output> --expect <expect file>   0 verified, 5 mismatch, 4 expect file refused
# The kernel binary path is given by PFX_KERNEL. Command options beyond those listed are taken from the
# kernel's own help text of the build delivered to you.
#
#   PFX_KERNEL=/opt/pofx/bin/pofx python3 ex2_local_kernel_node.py --pack av_following_demo.pofxpack --csv records.csv --out evidence/

import argparse, hashlib, os, subprocess, sys

GATE = {0: "all admitted", 1: "at least one REJECT", 2: "at least one NOVERDICT or no records", 4: "record file refused"}


def run(*args):
    p = subprocess.run([os.environ["PFX_KERNEL"], *args], capture_output=True, text=True)
    return p.returncode, p.stdout, p.stderr


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--pack", required=True); ap.add_argument("--csv", required=True); ap.add_argument("--out", default="evidence")
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    sealed = os.path.join(a.out, "sealed.pofxpack")

    rc, out, err = run("certify", a.pack)
    print("certify exit", rc, "(0 Tier A, 3 Tier B, 4 will not load)")
    if rc == 4:
        print(out or err); return 4

    rc, out, err = run("seal", a.pack, "-o", sealed)   # always -o: without it seal rewrites the pack in place
    print("seal exit", rc)
    if rc != 0:
        print(out or err); return rc

    rc, out, err = run("gate", sealed, a.csv)
    chain = os.path.join(a.out, "gate_output.txt")
    with open(chain, "w") as f:
        f.write(out)
    print("gate exit", rc, GATE.get(rc, "unknown"))
    print(out)

    h = lambda p: hashlib.sha256(open(p, "rb").read()).hexdigest()
    with open(os.path.join(a.out, "SHA256SUMS"), "w") as f:
        for p in (sealed, a.csv, chain):
            f.write(h(p) + "  " + os.path.basename(p) + "\n")

    # Independent replay: pin every input in an expect file (format pofx.expect.v1) and replay.
    digest = out.splitlines()[0].split("digest=")[1].split()[0]
    expect = os.path.join(a.out, "expect.txt")
    with open(expect, "w") as f:
        f.write("pofx.expect.v1\n")
        f.write(f"sha256 pack {h(sealed)}\nsha256 records {h(a.csv)}\nsha256 chain {h(chain)}\ndigest pack {digest}\n")
    rrc, rout, rerr = run("replay", sealed, a.csv, chain, "--expect", expect)
    print("replay exit", rrc, "(0 verified, 5 mismatch, 4 expect file refused)")
    return rc


if __name__ == "__main__":
    sys.exit(main())
