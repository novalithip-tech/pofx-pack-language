# Changelog

## 1.0.3 (30 November 2026)
- Changed: the speed table now gives measured figures with their raw records (files speed_*.txt): kernel gate process
  median 1.573 ms on the platform server, 48.1 ms on an office VM, public API check_rules median 944.5 ms.
- Corrected: the API median of 484 ms stated in section 15 of the language text was not reproduced (recorded 944.5 ms).
  The language text itself is unchanged.
- Added: two sealed maritime packs (eu_sulphur_at_berth 1.1.0, fueleu_2025 3.1.0) as sealed files.
- Verified after 1.0.2: replicate_pofx.py 1.0.2 was re-run against the public API (twice, deterministic, no HTTP 403), and
  example 2 with its replay step was re-run (replay verified, byte-identical).
- README: the language file is described as the copy served on 28 November 2026.

## 1.0.2 (28 November 2026)
- Fixed: replicate_pofx.py now sends a named User-Agent header; version 1.0.1 was refused (HTTP 403) by the public API's
  firewall for Python's default User-Agent. Its list of per-call fields ignored in the determinism check now includes
  runs_left_today and gate_and_barriers_ms. The header was tested with example 1; replicate_pofx.py itself was not
  re-run after the change.
- Added: INTEGRATION_GUIDE.md and tested examples of three complete systems; ABSTRACT.md; LICENSE-CC-BY-4.0.txt.
- Changed: the two speed figures are now labelled as statements of the language text (no raw run record is published);
  the note states that PoF-X is a deterministic C++17 program, not an AI system.

## 1.0.1 (28 November 2026)
- Corrections to 1.0.0 (file paths, SHA256SUMS, wording). Version 1.0.0 was withdrawn by the author.
