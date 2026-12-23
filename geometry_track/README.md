# Geometry track (v10–v19, December 2026)

This folder holds the second line of IndetBench research: **how logical indeterminacy is represented inside language models**, studied on syllogistic chains with three answers (YES, NO, UNKNOWN). It is separate from the B/C determinability benchmark described in the main [README](../README.md).

The scientific status, point by point, with what is new, partly new or already known and the sources, is in [docs/GEOMETRY_TRACK_STATUS_2026-12-20.md](../docs/GEOMETRY_TRACK_STATUS_2026-12-20.md).

Models: Qwen3-8B, Llama-3.1-8B-Instruct, Mistral-Nemo-Instruct-2407, at the revisions pinned in each run's `revisioni.json` (v11–v12.1 used Qwen3-8B only). The v19 pilot adds Phi-4 and Qwen3-32B. All runs were executed by the owner on Google Colab (A100). The v13–v19 notebooks were first tested on CPU with small stand-in models.

**Preregistration.** In the table below, "preregistered" means that the protocol was fixed before the run according to the project's own records. The protocols of v10–v18 were added to this repository on 20 December 2026, after the runs, without a git tag or a public registry entry, so their timing cannot be verified externally. **v19 is the exception:** its protocol, texts and code were published (commit `257b591`) and tagged (`v19-protocollo`) on 23 December 2026, before the pilot; the notebook refuses to start unless the same files are published on `main` (it does not check the tag). The date rests on GitHub, in a repository managed by the author, which is weaker evidence than an independent registry.

The files of each run keep their original wording. Where they differ from the status page, the status page prevails (for example, the v18 files call the experiment confirmatory; it is exploratory).

## Contents

| Folder | What it is | Type |
|---|---|---|
| [`v10_forms/`](v10_forms/) | "C unknown" vs "C true/false" and logical forms, layer by layer; notebook and outputs of the test run (Qwen3-1.7B, Qwen3-8B, Mistral-Nemo); `podstack_runs_2026-12-09/` = the earlier Podstack attempts (a Qwen3-1.7B smoke run, and a v10 run that stopped with a model-loading error) | exploratory |
| [`v11_context/`](v11_context/) | Same answer, different vectors? A question alone and inside a set; notebook, exploration outputs, and the retrospective specificity check of 19 December (textual cue) | exploratory; confounded by a textual cue |
| [`v11_1_fifty_pairs/`](v11_1_fifty_pairs/) | Fifty pairs alone and in the same text; notebook with its printed results (the results ZIP stayed on Drive) | exploratory |
| [`v11_2_calibration/`](v11_2_calibration/), [`v11_3_B_C_diagnosis/`](v11_3_B_C_diagnosis/) | Answer-format calibration and whether Qwen understands B and C separately; notebooks and outputs | exploratory; calibration checks not passed |
| [`v11_4_fingerprint/`](v11_4_fingerprint/), [`v11_5_fingerprint_confirmation/`](v11_5_fingerprint_confirmation/), [`v11_6_v11_7_invariance/`](v11_6_v11_7_invariance/) | Geometric fingerprint of NO when B is false, its confirmation on 150 reserved stories, the 33 sign changes, placebo and invariance analyses on CPU | exploratory and preregistered steps |
| [`v11_8_resonance/`](v11_8_resonance/) | Resonance: the signature of one problem among k = 1–20 others; notebook, results, pilot, audit | preregistered; primary test negative |
| [`v11_9_composition/`](v11_9_composition/) | Composition of five syllogisms in 325 orders, with a logically irrelevant control; notebook, results, audit, interactive pages | descriptive |
| [`v12_0_single_signature/`](v12_0_single_signature/) | Signature of a single syllogism under reordering, paraphrase and renaming; notebook, results, audit | preregistered; small effects, textual cue found |
| [`v12_1_relations/`](v12_1_relations/) | Does the signal follow the logic of the question? Transfer of the frozen v12.0 axis to 72 new families; notebook, results, the 12.1.1 verification | preregistered; T1 and T2 passed, T3 failed |
| [`v13_pilot/`](v13_pilot/) | Behavioural pilot: "C unknown" vs "C false"; plan, protocol, notebook, outputs | exploratory |
| [`v14_geometry/`](v14_geometry/) | First geometric test on 36 new families with a distractor-swap control; plan, protocol, notebook, figure; `independent_check/` = independent recomputation of 19 December (audit report and scripts) | preregistered; signal confounded by a structural shortcut |
| [`v15_blockA_plan/`](v15_blockA_plan/) | Block A: 576 texts with identical words in each pair (P/Q design); generator and CPU audit | dataset |
| [`v15_extended/`](v15_extended/) | Block B: 3,888 texts (6 forms, depth 1–3, 3 orders, question first or last); generator, audit, protocol H0–H4, Colab notebook; `run/` = results of the run; `token_check/` = post-hoc token-length control | preregistered |
| [`v16_H1b_confirmation/`](v16_H1b_confirmation/) | Confirmation of H1b with new sentence pairs (1,944 texts); `run/` = results | preregistered; primary test failed |
| [`v16_belief_check/`](v16_belief_check/) | Does the probe follow the model's own answer or the logic? Notebook and outputs | post-hoc, exploratory |
| [`v17_phase6/`](v17_phase6/) | Causal push along the "unknown" direction, 59 random directions, YES−NO direction; protocol, notebook, `run/` results, `drive/` per-text probabilities and directions | preregistered |
| [`v18_phase6b/`](v18_phase6b/) | Push along the part of the "unknown" direction orthogonal to YES−NO, and along unknown−YES and unknown−NO; `run/` results | exploratory, designed after v17 on the same texts |
| [`v19_ago/`](v19_ago/) | Does the YES/NO axis encode "proven vs not proven"? Protocol, texts, audit, simulations, decision code, notebook (in Italian); `run/` = answers and results of the pilot (8 families, 768 texts, 5 models) | preregistered and tagged before the run; **5 of 5 models not evaluable, main test not run, hypothesis untested** |
| [`audit_v15_cpu/`](audit_v15_cpu/) | Independent CPU audit of the v15 activations: integrity, replication, new frozen-probe H4 test | post-hoc audit |
| [`a1_behaviour_proposal/`](a1_behaviour_proposal/) | A1: behavioural pilot on the conjunction with B false (12 families, 2 instructions, 3 models), with an audit of v10–v11.9; prepared and tested on CPU with simulated answers; no run results in these files | proposal |
| [`data_archive/`](data_archive/) | Colab notebooks that archive the Drive folders (vectors, blocks, complete ZIPs) to a Hugging Face dataset (created private, public since 21 December 2026), or to a Zenodo draft | tool |
| [`posthoc/`](posthoc/) | Scripts that recompute the post-hoc numbers of v10–v18 in the status report from the files above; `v15_identical_premises.py` compares UNKNOWN with YES and with NO at identical premises | post-hoc, exploratory |

## What is not here

- **Activation vectors and per-item blocks** of all runs are **not in this repository**: they are archived in the Hugging Face dataset [Simo76/indetbench-geometry-archive](https://huggingface.co/datasets/Simo76/indetbench-geometry-archive), DOI [10.57967/hf/12630](https://doi.org/10.57967/hf/12630) (revision `a738aee`, 21 December 2026; CC-BY-4.0 for the author's material). It holds 34 ZIP archives (26.1 GB compressed; 36.2 GB of original files: every Drive folder of v10–v18 and of the November 2026 runs, with v11.9 and v12.1 split into parts) and `MANIFEST_SHA256.json`, which gives for each archive its SHA-256, size, original Drive folder and contents. They were uploaded by [`data_archive/IndetBench_HF_Archivio_Colab.ipynb`](data_archive/IndetBench_HF_Archivio_Colab.ipynb), which checked every archive against the SHA-256 reported by the Hub. A Zenodo version of the notebook is kept in the same folder: Zenodo refused uploads from Colab (HTTP 403, "unusual traffic"), so it can only be used from another machine. The per-file SHA-256 values are also in each run's `SHA256.json`, and the CPU audit verified all 72 v15 blocks against them.
- **v19:** no activation vectors exist, because the pilot reads only answers. Its probability blocks (`.npz`) repeat `risposte.csv` and are not included; v19 is not in the Hugging Face dataset.
- **Model weights**: not distributed; the revisions are pinned.
- **v11.1 and v11.6 result archives:** not in this repository. The complete v11.1 folder is in the Hugging Face dataset (`archives/IndetBench_v11_1.zip`, DOI [10.57967/hf/12630](https://doi.org/10.57967/hf/12630)); no separate v11.6 archive was found on Drive, and its notebook keeps the printed results.
- **Exploratory notebooks without results** (`Sillogismi_Geometria_Layer` v1–v2, `IndetBench_SVD_Colab`): left out by the owner's decision.

## How to verify

- `python geometry_track/posthoc/posthoc_analyses.py` (CPU, a few minutes) recomputes the post-hoc numbers into `posthoc/posthoc_results.json`; `python geometry_track/posthoc/v15_identical_premises.py` (a few seconds) writes `posthoc/v15_identical_premises.json`.
- Each Colab notebook checks the SHA-256 of its plan and protocol before running; plans are frozen in the CSV files listed above.
- The v11.8, v11.9, v12.0 and v12.1 audit packages each contain a verification script (`verifica.py`; v11.8: `verifica_v118.py`; v12.1: `verifica_cpu.py` and `riesame.py`) that recomputes the tables from the original ZIP on CPU; see the `LEGGIMI.txt` in each package.
- The CPU audit notebook re-reads the original vectors from Drive and compares 198 statistics with the original run (194 within 0.002; the other 4 are at chance level).

## Language

Most protocols, plans and notebooks are in Italian, as they were written and frozen; they are kept unchanged so that their SHA-256 values still match.

## Licence

Original material: GNU Affero General Public License v3.0 or later, © 2026 Simona Vargiu ([LICENSE](../LICENSE), [NOTICE](../NOTICE)). Model outputs (probabilities, answers, scores) are not original IndetBench material and follow the terms of the models that produced them ([THIRD_PARTY.md](../docs/THIRD_PARTY.md)).
