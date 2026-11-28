#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
# Example 1 (version 1.0.2): a complete system through the public PoF-X API (for trials, development and feedback only).
# data source (CSV file or MQTT topic) -> adapter (field names, units) -> PoF-X API (your own pack)
# -> verdict consumer (prints, or publishes to MQTT) -> evidence store (sealed pack, records, response, sha256).
# Standard library only, except the optional MQTT mode (pip install paho-mqtt).
#
#   python3 ex1_api_node.py --pack av_following_demo.pofxpack --csv records.csv --out evidence/
#   python3 ex1_api_node.py --pack av_following_demo.pofxpack --mqtt-host localhost --in-topic av/state --out-topic av/verdict --out evidence/
# The key, if any, is read from PFX_KEY and never printed.

import argparse, csv, hashlib, json, os, sys, time, urllib.request

API = "https://platform.ethtopology.com/api/tools/check_own_pack"


def sha(b):
    return hashlib.sha256(b).hexdigest()


def check(pack_text, records, key):
    body = json.dumps({"pack_text": pack_text, "records": records}).encode()
    req = urllib.request.Request(API, data=body, method="POST", headers={"Content-Type": "application/json",
                                 "User-Agent": "pofx-ex1-node/1.0.2 (+https://doi.org/10.5281/zenodo.24623441)"})
    if key:
        req.add_header("Authorization", "Bearer " + key)
    with urllib.request.urlopen(req, timeout=60) as r:
        return r.read()


def verdicts(obj, out=None):
    # collect every "verdict" value in the response, whatever its nesting
    out = [] if out is None else out
    if isinstance(obj, dict):
        for k, v in obj.items():
            if k == "verdict" and isinstance(v, str):
                out.append(v)
            else:
                verdicts(v, out)
    elif isinstance(obj, list):
        for v in obj:
            verdicts(v, out)
    return out


def store(outdir, pack_text, records, raw):
    os.makedirs(outdir, exist_ok=True)
    stamp = time.strftime("%Y%m%dT%H%M%SZ", time.gmtime())
    files = {f"{stamp}_records.json": json.dumps(records, sort_keys=True).encode(),
             f"{stamp}_response.json": raw}
    for name, data in files.items():
        with open(os.path.join(outdir, name), "wb") as f:
            f.write(data)
    with open(os.path.join(outdir, "SHA256SUMS"), "a") as f:
        f.write(f"{sha(pack_text.encode())}  pack\n")
        for name, data in files.items():
            f.write(f"{sha(data)}  {name}\n")


def adapter(row, fields):
    # map source names to pack field names and keep values as plain decimal strings
    return {fields.get(k, k): str(v).strip() for k, v in row.items() if fields.get(k, k)}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--pack", required=True)
    ap.add_argument("--csv")
    ap.add_argument("--mqtt-host"); ap.add_argument("--in-topic"); ap.add_argument("--out-topic")
    ap.add_argument("--map", default="{}", help='JSON map source name -> pack field, e.g. {"v":"speed"}')
    ap.add_argument("--out", default="evidence")
    a = ap.parse_args()
    pack_text = open(a.pack, encoding="utf-8").read()
    fields = json.loads(a.map)
    key = os.environ.get("PFX_KEY", "")

    if a.csv:
        with open(a.csv, newline="") as f:
            records = [adapter(r, fields) for r in csv.DictReader(f)]
        raw = check(pack_text, records, key)
        store(a.out, pack_text, records, raw)
        for rec, v in zip(records, verdicts(json.loads(raw))):
            print(json.dumps({"record": rec, "verdict": v}))
        return 0

    if a.mqtt_host:
        import paho.mqtt.client as mqtt
        def on_message(client, _u, msg):
            rec = adapter(json.loads(msg.payload), fields)
            raw = check(pack_text, [rec], key)
            store(a.out, pack_text, [rec], raw)
            v = (verdicts(json.loads(raw)) or ["NOVERDICT"])[0]
            client.publish(a.out_topic, json.dumps({"record": rec, "verdict": v}))
        c = mqtt.Client(); c.on_message = on_message
        c.connect(a.mqtt_host); c.subscribe(a.in_topic); c.loop_forever()
    ap.error("give --csv or --mqtt-host")


if __name__ == "__main__":
    sys.exit(main())
