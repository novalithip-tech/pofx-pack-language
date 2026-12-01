# PoF-X: sealed rule packs and a deterministic verdict kernel. A technical note for researchers

Version 1.0.3, 30 November 2026.
Author: I. A. E. Hani (ORCID 0009-0000-0607-2089), Novalith Holdings OÜ, Tallinn, Estonia. Contact: hani@novalithip.com.
Licence of this note, the language text and the example pack: CC BY 4.0. Licence of the replication script: MIT. Patent and
trademark rights are not licensed.

---

## Read this first: status and responsibility

1. **Experimental.** PoF-X is an experimental research system. It is offered so that researchers can test it, check its
   outputs and tell the author what is wrong or missing. It must not be relied on for any decision about safety, law, money,
   health or any other matter with real consequences. This note, the packs, the script, the API and the tools are provided "as
   is", with no warranty of any kind, express or implied. To the extent permitted by applicable law, the author and Novalith
   Holdings OÜ accept no liability for any loss or damage arising from their use. In this note "we" means the author and
   Novalith Holdings OÜ.
2. **A verdict is a supporting result on the values you give.** It is not an approval, a certification by any authority, or
   legal or engineering advice. The kernel does not check that your values are true, and it does not read laws. The words
   certify, certified and certifier in this note name a kernel command and its output; they do not mean certification by any
   body.
3. **The sealed pack is the only reference.** The kernel judges a record against your sealed pack and against nothing else. It
   knows nothing about your domain except what the pack states. Anything missing from the pack is missing from the verdict.
4. **You are responsible for the pack and the data.** The person or organisation that writes a pack, supplies its numbers and
   citations, and sends the records is responsible for their completeness and correctness. If a limit is wrong, a rule is
   missing, a unit is mixed up or a citation does not say what the pack says, the verdict will follow the pack faithfully and
   will be wrong for your purpose. That error is the author's, not the kernel's.
5. **All responsibility for trials lies with the user.** Whoever uses the API, the tools or a private build, and whoever runs
   experiments with them, bears, to the extent permitted by applicable law, all responsibility for that use and its consequences.
6. **A time stamp** shows that a hash existed at a time. It does not show who made the content or that the content is true, and
   it is not a qualified eIDAS time stamp.
7. **What is not published:** the kernel's source code, its internal mathematics and its implementation. The methods the kernel
   applies are the subject of three pending international (PCT) patent applications. For two of them the written opinion of the
   International Searching Authority found all claims novel, inventive and industrially applicable, while noting formal points to correct; the third awaits its search
   report and written opinion. A written opinion is not a grant, and no patent has been granted.

---

## 1. What the kernel does, in one paragraph

PoF-X is not an AI or machine-learning system. The kernel is a deterministic program written in C++17, built so that the
same input always gives the same verdict and fast enough for the applications it targets. The pack language is specific to
the kernel; the kernel reads no other language.


You describe a rule set as a pack: the measured fields with their units and permitted ranges, optional derived quantities built
from a fixed set of forms (no expressions, no program), and barriers, which are thresholds such as "at least", "below" or
"between". The kernel checks the pack (`certify`), freezes it (`seal`), and then judges records against it (`gate`). For every
record it returns ADMIT, REJECT or NOVERDICT, the normalised margin B of every barrier, the binding barrier, the citation of
each rule, and a chain that anyone can replay to obtain the same verdicts (`replay`). With the same kernel build, the same sealed pack
and the same records give byte-identical output. A record that cannot be judged honestly (a value outside its declared range, a missing
column, a non-finite value) gets NOVERDICT, never a guessed verdict.

## 2. Why a sealed pack

A deterministic verdict is only as good as the rule it applies. Sealing makes the rule itself a fixed, identifiable object:

- The sealed pack carries a `sealed_freeze` line, a digest of its canonical declaration. Any later change of a number, a form, a
  range, a unit, a role, a class or a citation text makes the pack refuse to load ("freeze lock mismatch").
- The file is also identified by the sha256 of its bytes in the API and in every chain header.
- So a verdict can always be traced to exactly one rule text, and two parties who hold the same sealed pack, the same records
  and the same chain can each confirm the verdicts without trusting the other.

Because the sealed pack is the only reference, **put everything that matters about your domain into it**: every rule, every
limit, every unit, every scope condition, the period it applies to and the source of every number. What is not in the pack does
not exist for the kernel.

## 3. Writing a sealed pack, step by step

The full language is in `pack_language_v1_public_20261128.txt` in this record (also served at
https://platform.ethtopology.com/pack-language.txt). Where that text and the kernel's `certify` disagree, `certify` is right.
This section is a working guide built on that text.

### 3.1 Before you write anything: gather the domain

Collect, in writing, from the people who own the rules:
1. Every rule sentence that decides a verdict, word for word, with its source (law, standard, guideline, test plan, or your own
   choice).
2. For each rule: the quantity it constrains, the comparison word ("at least", "more than", "at most", "less than",
   "between ... and ...", "equal to ... within ..."), the number, and its unit.
3. The scope conditions: when the rule applies at all (vessel size, vehicle class, test phase, time period).
4. Every measured input: its name, unit, the physically or legally possible range, and how it is measured.
5. Any quantity the rules use that is computed from inputs (a ratio, a sum, a weighted sum, a power, a minimum or maximum).
6. The period of validity and the date on which the citations were last checked.

If any of this is unknown, stop and find it. A pack built on a guess gives a precise verdict on the guess.

### 3.2 The file

- UTF-8 text, extension `.pofxpack`, at most 1,048,576 bytes; no invisible or direction-changing characters.
- Lines are `[section]` or `key = value`; `#` or `;` starts a comment.
- Names (ids, quantities, inputs, record columns) are printable ASCII without `=` or `,`.
- Numbers are plain decimals with a point (never a comma), optional exponent.

### 3.3 The `[pack]` header

```
[pack]
id = my_rule_set
version = 1.0.0
format = pofx11.2
period = 2026 to 2026
citation_audit_date = 2026-11-28
```
Never write `sealed_freeze` yourself; `seal` writes it.

### 3.4 One `[field]` per measured input

```
[field]
id = gap
unit = m
range = 0, 500
```
The range is the honest envelope of valid measurements. A record outside it gets NOVERDICT. Do not widen a range to "make
records pass"; a value outside the physical range is a sensor or data error, and NOVERDICT is the right answer.

### 3.5 `[derived]` quantities, only from the fixed forms

Forms: `direct`, `ratio`, `difference`, `power`, `sum`, `product`, `weighted_sum`, `min`, `max`. `ratio`, `product` and `power`
need a `scale`; `power` needs an integer `power`; `weighted_sum` needs one weight per input. An expression is refused. A zero
denominator or a non-finite result gives NOVERDICT for that record.

### 3.6 One `[barrier]` per rule sentence

Copy the comparison word exactly:

| rule says | form |
|---|---|
| at least, not less than | `minimum` |
| more than, above, exceeding | `minimum_strict` |
| at most, not more than, up to | `ceiling` |
| less than, below | `ceiling_strict` |
| between ... and ... (inclusive) | `band` (with `upper`) |
| equal to ... within ... | `equality` (with `tolerance`) |

"Above 5 000 GT" is `minimum_strict`; writing `minimum` would admit a ship of exactly 5 000 GT. This single word is the most
common source of wrong verdicts.

Every barrier states:
- `scale`: a positive number, or the word `limit` (the magnitude of the limit). The margin is B = slack / scale, so the scale
  decides what "a margin of 0.1" means. Choose it so that B is meaningful to your reviewers.
- `role`: `scope` (decides whether the rule applies) or `requirement` (decides the verdict).
- `unit`: must equal the unit of the quantity.
- `citation_class` and `citation`:

| class | use it when | the citation must |
|---|---|---|
| `statutory` | a numbered provision of binding law states the number | name the instrument and the article, paragraph, point or annex that carries the number |
| `supervisory` | a published supervisory guideline | the same |
| `public_domain` | an established engineering or scientific result | give the source |
| `derived` | arithmetic from another cited number | carry a `derivation` line |
| `operator` | you chose the number; nothing published | say so (`operator-chosen`, `no published source` or `internal`) |

The kernel checks that a citation has the form of a checkable reference. It does not check that the cited text says that
number. A pack that names a real article with a wrong number will certify. Checking the number against the source is the
author's job and the reviewer's.

### 3.7 Certify, inspect, seal, gate, keep

1. `certify` (tool `lint_pack`) until it exits 0 (Tier A) or 3 (Tier B, loaded knowingly with the reason recorded). Exit 4 means
   the pack will not load; the line and the reason are printed.
2. Read `pack-facts` and compare with what you intended, rule by rule.
3. `seal` (tool `seal_pack`). Keep the unsealed source; the sealed text is the one you publish and use.
4. `gate` your records (tool `check_own_pack`, which seals and gates in one call and returns the sealed pack and the chain).
5. Keep three things together: the sealed pack, the records, the chain. With them anyone can `replay` every verdict
   (tool `replay_verify`). Stamp their sha256 with `stamp_batch` if you want proof of when they existed.

Tier A means the certifier proved properties of the pack's mathematics over the declared ranges, so a certified radius is stated
per record. `band` and `equality` are Tier B by design because they reject on both sides; a `ratio` is Tier B because concavity
is not proved. Tier B packs load and gate.

### 3.8 Records

A CSV whose header names the pack's fields, one record per row, plain decimals, no quoting. A missing column gives every record
NOVERDICT. An empty cell or a malformed row makes the whole file refused. A blank line is skipped, so never use an empty line
for a missing measurement. Through the API, records are JSON objects with the same field names, values as strings.

### 3.9 Common mistakes to avoid

- Strict and non-strict comparison swapped (section 3.6).
- Units mixed (km/h in the rule, m/s in the data). The kernel compares numbers; it does not convert units.
- A range copied from a datasheet maximum instead of the valid measurement envelope.
- A scope condition written as a requirement, so out-of-scope records are rejected instead of being left out of scope.
- A rule left out because it "always passes"; when the data changes, it will not.
- A citation that names the right instrument but the wrong paragraph.

### 3.10 A worked example

Section 14 of the language text gives `av_following_demo`, a three-rule test for an automated vehicle: a speed cap of 36.1 m/s
(`ceiling`), a minimum gap of 25 m (`minimum`) and a lane-keeping band of plus or minus 0.5 m (`band`), all operator-chosen.
Observed with the kernel on 28 November 2026 (section 14 of the language text): certify exit 3, grade B2, Tier B (because of the band); records
(speed, gap, lateral_offset) = (30, 40, 0.1), (38, 40, 0.1), (30, 20, 0.1), (30, 40, 0.7) give admit; reject on speed_cap;
reject on minimum_gap; reject on lane_keeping. The pack file in this record has sha256
86ad5ee6928c67d0762b19fdcea1ae3a3362f856828a03fcc6cad4a1c71a3766. The replication script sends this pack with the first record through the API.

---

## 4. Building a complete system: kernel, API, packs, AI and other nodes

PoF-X is one component. A working system around it has six parts. Only part 3 is ours; the rest is yours.

```
 [1 data sources] -> [2 adapter] -> [3 PoF-X kernel + your sealed pack] -> [4 verdict consumers]
   sensors, logs,     names, units,     API now (trials),                      AI agent, control
   databases,         ranges, CSV/JSON  private build by agreement            node, dashboard
   simulators                                   |
                                                v
                                    [5 evidence store] -> [6 independent replay / audit]
                                    sealed pack, records,   anyone with the three files
                                    chain, stamps
```

1. **Data sources.** Sensors, simulators, logs, databases. Their values must be trustworthy before they reach the kernel; the
   kernel does not check truth.
2. **Adapter.** Your code that maps each source value to a pack field name, converts it to the pack's unit, and sends it as a
   record. This is where most integration errors live; test it separately.
3. **Kernel with your sealed pack.** Today: through the API (`POST /api/tools/check_own_pack` for your own pack,
   `/api/tools/check_rules` for the public packs) or the MCP server at https://platform.ethtopology.com/mcp. For real-time or
   commercial use: a private build under a written agreement (section 5).
4. **Verdict consumers.**
   - **AI programs.** Connect an AI agent to the MCP server (in most MCP clients: add a remote server with the URL above; a free
     key is optional and raises the daily limit). A pattern for experiments is "the AI proposes, the kernel decides": the agent
     drafts an action or a value, asks the kernel for a verdict against the sealed pack, and acts only on ADMIT, reporting the
     margin B and the citation. The agent must never edit a sealed pack; a changed pack is a new pack with a new identity, and a
     human should approve it.
   - **Control and other nodes.** A robot or vehicle node (for example a ROS 2 node), a PLC, a message-bus consumer (MQTT,
     Kafka) or a service can call the same endpoint. Treat the verdict as advisory only: keep your own certified
     safety layer in charge of any actuator. PoF-X is not a certified safety component.
   - **People.** Dashboards and reports should show the verdict, the binding barrier, B and the citation, never the verdict alone.
5. **Evidence store.** Keep the sealed pack, the records and the chain for every run; stamp their hashes if timing matters.
6. **Independent replay.** Anyone holding the three files can replay and must get the same verdicts.

Complete, tested examples of the three systems (through the API, with the kernel inside your system, with the kernel in
your silicon) are in `INTEGRATION_GUIDE.md` of this record. A minimal call from any language (Python shown, standard library
only; send a named User-Agent header, the public API refuses Python's default one):
```
import json, urllib.request
body = {"pack_text": open("my_rule_set.pofxpack").read(),
        "records": [{"speed": "30", "gap": "40", "lateral_offset": "0.1"}]}
req = urllib.request.Request("https://platform.ethtopology.com/api/tools/check_own_pack",
        data=json.dumps(body).encode(), headers={"Content-Type": "application/json", "User-Agent": "my-node/1.0"})
print(urllib.request.urlopen(req).read().decode())
```

**Data you send.** Send only the fields the pack needs. The public API is not a confidential channel: packs and records
sent to it may be recorded. Do not send personal data, secrets or confidential measurements; use synthetic or anonymised values
for trials.

---

## 5. Speed: what was measured, what we estimate, and how to use each route

Every number below is either measured, with its raw record in this record, or an estimate, labelled as such. Estimates are the
author's engineering judgement, not measurements; the real figure is known only by a trial on your hardware. No estimate here is a performance commitment. Every check_own_pack response also reports
the kernel's own time for that call in the field `gate_and_barriers_ms`, so users can measure it themselves.

**Correction in 1.0.3.** Section 15 of the language text (unchanged in this record) states about 2.6 ms for a whole kernel
gate process and a median of 484 ms for check_rules. Neither had a published raw record. The kernel figure is now measured
at a median of 1.573 ms on the platform server (lower than stated). The API figure was not reproduced: the recorded median
is 944.5 ms, about twice the stated 484 ms, so 484 ms should not be relied on. The three raw records are the files
`speed_*.txt` of this record.

| route | figure | status | intended use |
|---|---|---|---|
| Whole kernel gate process on the platform server, build cd6f59b3 (start, load sealed pack, judge four records, write chain, exit) | median 1.573 ms (min 1.542, max 2.033), 20 runs, 30 Nov 2026 | MEASURED; raw record `speed_kernel_gate_20runs_server.txt` | reference point |
| Same build and pack on a 2-cpu Linux VM on an office PC, started through a runtime loader | median 48.1 ms (min 41.2, max 109.1), 20 runs, 28 Nov 2026 | MEASURED; raw record `speed_kernel_gate_20runs_local.txt`; process start on this machine dominates | shows how much the host matters |
| Public API, check_rules, two records, called from the server's own network through the public address | median 944.5 ms (min 858.7, max 1173.6), 20 calls, all HTTP 200, 28 Nov 2026 | MEASURED; raw record `speed_public_api_check_rules_20calls.txt` | reference point |
| Public API from your location | about 1 to 2 s per call, varying with distance, load and queue (the measured median from the server's own network is 944.5 ms, so expect no less); daily limits at the time of writing: 50 without a key, 1000 with a free key | ESTIMATE | education, research, trials only |
| Private build running inside your own server or system | from about a few microseconds to about a hundred microseconds per record for packs of tens of barriers; no network | ESTIMATE, not measured, not a commitment | real-time research and integration trials, only under a written agreement |
| Private build inside the user's silicon | not measured; no figure is given in this note | NOT MEASURED | research into hard real-time use, only under a written agreement |

Why the routes differ: through the API most of the time is the internet and the queue, not the kernel. Inside your own system
the process start and the network disappear.

**The API is for learning, research and experiments only.** Its speed, limits and availability make it unsuitable for
real-time or commercial use; it comes with no service commitment and may be changed, limited or withdrawn at any time.
**Commercial use of the kernel, through the API or in any other way, requires a written agreement** for a private build
installed at the user's site: on premises, embedded, or inside the user's silicon where real time requires it. This does not
limit the CC BY 4.0 and MIT licences of the texts, packs and script in this record. Requests: the `request_kernel` tool or
hani@novalithip.com. We ask requesters to try the API first, so that the request starts from real results.

---

## 6. What PoF-X does not do

- It does not prove that a system is safe or lawful. It gives a replayable verdict on given values against a given pack.
- It does not check that values or citations are true.
- It does not reason over time series or temporal logic in the published language; each record is judged on its own.
- It does not convert units, fill gaps or guess; it refuses or gives NOVERDICT.
- Its kernel source and internal methods are not open, so they cannot be audited by reading code. What can be checked openly
  is the behaviour: determinism, replay and the language rules.

## 7. Related work (fair comparison)

- **Catala** (Merigoux, Chataing, Protzenko, ICFP 2021) is an open language for statutory law with a formal semantics and a
  compiler whose core compilation steps are reported as proved correct with the F* proof assistant. It is more general and more
  open than PoF-X; PoF-X differs by sealed packs, a margin per rule, a replayable chain and time stamps, and keeps its engine
  closed.
- **Policy engines** (for example Cedar) give authorisation decisions from declarative policies; Cedar publishes a formal model
  in Lean with machine-checked proofs of properties of that model and tests its production code against the model.
- **Runtime monitors**, including encodings of Responsibility-Sensitive Safety rules for automated vehicles in signal temporal
  logic (Hekmatnejad et al.), check temporal properties over streams; PoF-X judges each record on its own.
- **Formal verification** of driving models (for example RSS in differential dynamic logic with KeYmaera X) proves safety of a
  model; PoF-X proves nothing about a model.

## 8. How to take part

We are publishing this so that the work can be tested and improved in the open. The most useful contributions are:
- a verdict you doubt, with the sealed pack, the records and the chain;
- a rule from your field that the language cannot express;
- a speed, scale or integration need the current routes do not meet;
- a pack for a new domain, written carefully and offered for publication;
- a correction to this note.
Send them by e-mail to hani@novalithip.com (subject: PoF-X feedback). Items are kept as a record of the project and are published only if you agree.
Do not put personal data in an item beyond the contact details you choose to give. Sending an item creates no obligation on
either side.

**Early, substantive collaborators.** The kernel will move from experiment to real use only through people who put it to real
work. Individuals and organisations who propose a formal and substantive collaboration early may be invited to discuss a closer
working relationship, in a form agreed case by case. "Substantive" means a contribution that changes what the kernel can do or
where it is used: a first real deployment, an early strategic partnership, genuine growth of its use, or significant help in a
fundamental development of the kernel or of the system around it. This is an invitation to talk and nothing more. It is not an
offer, a promise or a commitment, and it is not an offer of, or an invitation to acquire, shares, securities, an investment,
employment or payment. Being early or contributing creates no right and no expectation. Any relationship exists only if, and
as, set out in an agreement signed by both sides.

## 9. Files in this record

| file | content |
|---|---|
| TECHNICAL_NOTE_v1.0.3.md, ABSTRACT.md | this note; the overview published as the record description |
| INTEGRATION_GUIDE.md, ex1_api_node.py, ex2_local_kernel_node.py, mcp_config_example.json, mcp_client_example.py, records.csv | three complete systems, tested |
| pack_language_v1_public_20261128.txt | the language text as served on 28 Nov 2026 (the served copy has since gained one header line with this record's DOI) |
| av_following_demo.pofxpack | section 14 example |
| eu_sulphur_at_berth.sealed.pofxpack, fueleu_2025.sealed.pofxpack | two public maritime packs, sealed, byte-equal with the files the public service loads; every threshold carries its legal citation |
| speed_*.txt | raw speed records (section 5) |
| replicate_pofx.py | replication script (MIT) |
| README.md, CITATION.cff, CHANGELOG.md, LICENSE, LICENSE-TEXTS.md, LICENSE-CC-BY-4.0.txt | record files |

The sha256 of every file is in SHA256SUMS.

## 10. How to cite

Hani, I. A. E. (2026). PoF-X: sealed rule packs and a deterministic verdict kernel. A technical note for researchers
(version 1.0.3). Zenodo. https://doi.org/10.5281/zenodo.24623441 (all versions)
