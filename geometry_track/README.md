# Geometry track (v13–v18, December 2026)

This folder holds the second line of IndetBench research: **how logical indeterminacy is represented inside language models**, studied on syllogistic chains with three answers (YES, NO, UNKNOWN). It is separate from the B/C determinability benchmark described in the main [README](../README.md).

The scientific status, point by point, with what is new, partly new or already known and the sources, is in [docs/GEOMETRY_TRACK_STATUS_2026-12-20.md](../docs/GEOMETRY_TRACK_STATUS_2026-12-20.md).

Models: Qwen3-8B, Llama-3.1-8B-Instruct, Mistral-Nemo-Instruct-2407, at the revisions pinned in each run's `revisioni.json`. All runs were executed by the owner on Google Colab (A100); every notebook was first tested on CPU with small stand-in models.

## Contents

| Folder | What it is | Type |
|---|---|---|
| [`v13_pilot/`](v13_pilot/) | Behavioural pilot: "C unknown" vs "C false"; plan, protocol, notebook, outputs | exploratory |
| [`v14_geometry/`](v14_geometry/) | First geometric test on 36 new families with a distractor-swap control; plan, protocol, notebook, figure | preregistered; signal confounded by a structural shortcut |
| [`v15_blockA_plan/`](v15_blockA_plan/) | Block A: 576 texts with identical words in each pair (P/Q design); generator and CPU audit | dataset |
| [`v15_extended/`](v15_extended/) | Block B: 3,888 texts (6 forms, depth 1–3, 3 orders, question first or last); generator, audit, protocol H0–H4, Colab notebook; `run/` = results of the run; `token_check/` = post-hoc token-length control | preregistered |
| [`v16_H1b_confirmation/`](v16_H1b_confirmation/) | Confirmation of H1b with new sentence pairs (1,944 texts); `run/` = results | preregistered; primary test failed |
| [`v16_belief_check/`](v16_belief_check/) | Does the probe follow the model's own answer or the logic? Notebook and outputs | post-hoc, exploratory |
| [`v17_phase6/`](v17_phase6/) | Causal push along the "unknown" direction, 59 random directions, YES−NO direction; protocol, notebook, `run/` results, `drive/` per-text probabilities and directions | preregistered |
| [`v18_phase6b/`](v18_phase6b/) | Push along the part of the "unknown" direction orthogonal to YES−NO, and along unknown−YES and unknown−NO; `run/` results | confirmatory, decided after v17 |
| [`audit_v15_cpu/`](audit_v15_cpu/) | Independent CPU audit of the v15 activations: integrity, replication, new frozen-probe H4 test | post-hoc audit |
| [`posthoc/`](posthoc/) | Script that recomputes every post-hoc number in the status report from the files above | post-hoc, exploratory |

## What is not here

- **Activation vectors** (about 6.4 GB for v15, plus v16): they stay on the owner's Google Drive. Their SHA-256 values are in each run's `SHA256.json`, and the CPU audit verified all 72 v15 blocks against them.
- **Model weights**: not distributed; the revisions are pinned.
- **Earlier versions (v10–v12)** and the composition, stability and resonance studies cited in the status report: their files are not in this folder. Those results are reported from earlier records and were not re-run for this release.

## How to verify

- `python geometry_track/posthoc/posthoc_analyses.py` (CPU, a few minutes) recomputes the post-hoc numbers into `posthoc/posthoc_results.json`.
- Each Colab notebook checks the SHA-256 of its plan and protocol before running; plans are frozen in the CSV files listed above.
- The CPU audit notebook re-reads the original vectors from Drive and compares 198 statistics with the original run (194 within 0.002; the other 4 are at chance level).

## Language

Most protocols, plans and notebooks are in Italian, as they were written and frozen; they are kept unchanged so that their SHA-256 values still match.

## Licence

Original material: GNU Affero General Public License v3.0 or later, © 2026 Simona Vargiu ([LICENSE](../LICENSE), [NOTICE](../NOTICE)). Model outputs (probabilities, answers, scores) are not original IndetBench material and follow the terms of the models that produced them ([THIRD_PARTY.md](../docs/THIRD_PARTY.md)).
