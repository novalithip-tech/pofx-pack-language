# PoF-X Pack Language and public verdict API

This record holds the open PoF-X Pack Language (version 1, public edition, 28 November 2026), an example pack, a technical
note, and a
replication script that calls the free PoF-X API. The PoF-X kernel itself (a deterministic program in C++17, not an AI system) is proprietary and is not included;
it is reached through the API at https://platform.ethtopology.com/tools. The API is offered for learning, research and
experiments only, with no service commitment; commercial use of the kernel requires a written agreement.

## What is here
- `pack_language_v1_public_20261128.txt`: the language text, as served at https://platform.ethtopology.com/pack-language.txt on 28 November 2026 (sha256 in SHA256SUMS); the served copy now carries one extra header line with this record's DOI.
- `TECHNICAL_NOTE_v1.0.3.md`: the technical note; read its section "Read this first" before any use.
- `ABSTRACT.md`: the overview, including how PoF-X relates to formal methods.
- `INTEGRATION_GUIDE.md` with `ex1_api_node.py`, `ex2_local_kernel_node.py`, `mcp_client_example.py`,
  `mcp_config_example.json`, `records.csv`: three complete systems (API, kernel in your system, kernel in your silicon).
- `av_following_demo.pofxpack`: an example pack (an automated-vehicle following test, section 14 of the language); the
  public maritime packs, with legal citations, can be listed and checked through the API.
- `eu_sulphur_at_berth.sealed.pofxpack`, `fueleu_2025.sealed.pofxpack`: two of those maritime packs as sealed files (EU sulphur at berth, FuelEU Maritime 2025), byte-equal with the files the service loads.
- `speed_*.txt`: raw speed records for the kernel and the API (see section 5 of the note).
- `replicate_pofx.py`: sends each request twice, checks that the verdict content is identical and writes the raw responses with sha256; with `--expected` it compares with an earlier run's SHA256SUMS.

## Run
```
python3 replicate_pofx.py --out out_run --av-pack av_following_demo.pofxpack
```
At the time of writing the service allows 50 verdicts a day without a key and 1000 with a free key (no e-mail);
these limits may change. Put the key in the environment variable `PFX_KEY`; the script never prints it.

## What this does not show
- A verdict is a supporting result on the values given, not an official approval; the values are not checked for truth.
- No kernel source and no proof of kernel correctness are published here.
- A time stamp shows that a hash existed at a time; it is not a qualified eIDAS time stamp.
- Results depend on the service being available.

## Feedback
Notes, doubted verdicts, rules the language cannot express, and speed or scale needs: e-mail to hani@novalithip.com (subject: PoF-X feedback).

## Licences
Note, language text, packs and this README: CC BY 4.0 (see LICENSE-TEXTS.md). Script: MIT (see LICENSE). Patent and trademark rights are not
licensed. The kernel's methods are the subject of three pending
international (PCT) patent applications; for two of them the written opinion of the International Searching Authority
found all claims novel, inventive and industrially applicable, and the third awaits its search report. A written opinion is
not a grant, and no patent has been granted.

## Cite
See CITATION.cff and the Zenodo record.
