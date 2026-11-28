# PoF-X integration guide: three complete systems (version 1.0.2)

Tested on 28 November 2026: example 1 (CSV mode) against the public API, twice, with the four records of `records.csv`;
example 2 against a frozen kernel build, twice, byte-identical outputs; the MCP client with the official Python SDK `mcp`
2.3.0 (server pofx-tools 1.7.0, 20 tools). All gave admit; reject speed_cap; reject minimum_gap; reject lane_keeping
(section 14 of the language text). The MQTT mode of example 1 was not run. The replay step of example 2 was added after that test, using the expect-file
format verified by hand with the same build (replay exit 0 verified, 5 after one changed pin, 4 for a refused expect file);
the script with that step was not re-run.

Every system below has the same six parts: (1) data sources, (2) an adapter that maps values to the pack's field names and
units, (3) the PoF-X kernel with your sealed pack, (4) verdict consumers (an AI agent, a control node, a dashboard),
(5) an evidence store (sealed pack, records, kernel output, sha256), (6) independent replay. Only part 3 changes between the
three systems. The pack, the records and the verdicts are the same in all three: a pack sealed and tried through the API is
the same pack that a private build judges.

## System A: through the public API (trials, development, feedback)

```
sensor / simulator / log --> adapter --> HTTPS --> PoF-X API --> kernel + your pack
                                                      |
            AI agent (MCP) <-- verdict, margin B, citation, sealed pack, chain --> evidence store --> replay
```
- Run: `python3 ex1_api_node.py --pack av_following_demo.pofxpack --csv records.csv --out evidence/`
- Streaming variant: the same script with `--mqtt-host`, `--in-topic`, `--out-topic` reads one JSON record per message and
  publishes the verdict on the output topic, so any node on the bus (a ROS 2 bridge, a PLC gateway, a dashboard) can use it.
- AI agent: add the MCP server (`mcp_config_example.json`) to an MCP-capable assistant (a scripted client is in
  `mcp_client_example.py`); the pattern for experiments is "the AI
  proposes a value or an action, asks the kernel for a verdict against the sealed pack, and acts only on ADMIT, reporting the
  margin and the citation". The AI never edits a sealed pack.
- Output: verdicts are printed in lower case (admit, reject, noverdict). The script sends a named User-Agent header; the
  public API refuses requests that carry Python's default one.
- Limits: network latency and daily limits; no service commitment; for learning, research and experiments only.

## System B: the kernel installed inside the user's system (private build, written agreement)

```
sensor / bus --> adapter --> local kernel (certify, seal, gate, replay) + your sealed pack --> control node / AI / dashboard
                                                   |
                                             evidence store --> replay (local, or by a third party with the same files)
```
- Run: `PFX_KERNEL=<path to the delivered binary> python3 ex2_local_kernel_node.py --pack av_following_demo.pofxpack --csv records.csv --out evidence/`
- The node uses only the published commands and exit codes (pack language sections 9 and 11). No network is in the decision
  path; the verdicts are byte-identical to the API's for the same sealed pack and records with the same kernel build.
- The control node reads the gate exit code (0 all admitted, 1 a reject, 2 a record without verdict, 4 file refused) and the
  per-record output: header lines starting with `#` (the first one carries the pack id, version and digest), then a CSV with
  the columns row, verdict, B_min, binding, binding_slack, radius_l2, chain (one 64-hex chain value per row).
- Independent replay: the node pins the sealed pack, the records and the gate output by sha256, and the pack digest, in an
  expect file (first line `pofx.expect.v1`, then `sha256 pack|records|chain <hex>` and `digest pack <hex>`), and runs
  `replay <sealed> <records> <gate output> --expect <file>`: 0 verified, 5 mismatch, 4 expect file refused.
- Keep your own certified safety layer in charge of any actuator.

## System C: the kernel inside the user's silicon (private build, written agreement)

```
sensors --> adapter (on chip or in firmware) --> PoF-X block holding the sealed pack --> verdict signals --> safety controller
                                                          |
                                             verdict log --> offline replay with the same sealed pack (System A or B)
```
- What stays the same: the pack language, the sealed pack, the verdict for a given record, and offline replay of logged
  records with System A or B.
- What is agreed per project: the hardware target, the input and output interface, timing requirements, and the
  qualification evidence. No interface, latency or resource figure is published for this system.

## What these examples do not show
They show integration, not system safety. A verdict is a supporting result on the values given. See "Read this first" in the
technical note.
