# Third-party components, licences and distribution boundaries

*Checked 15 November 2026; geometry-track uses and the four larger models (terms as recorded in [`results/larger_models_2026-11-15/`](../results/larger_models_2026-11-15/README.md)) added 23 December 2026. Model licences were checked against each model's Hugging Face model card. Library licences were checked against the package metadata or the repository's LICENSE file. Bibliographic references for every component are in [REFERENCES.bib](REFERENCES.bib).*

The GNU Affero General Public License v3.0 or later (AGPL-3.0-or-later) in [`LICENSE`](../LICENSE) and [`NOTICE`](../NOTICE) covers **original IndetBench material only**. It does not relicense, and cannot relicense, any third-party model, tokenizer, probe, dataset, library or publication. Each of those remains under its own terms, listed below.

This page records the terms declared by each provider. It is not legal advice.

## What this repository does and does not contain

**Not distributed:**

- model weights, tokenizers, adapters or probe weights;
- TriviaQA, LongFact or other third-party dataset rows (the TriviaQA rows were removed from the Test M notebook A archive: on 15 November 2026 neither the official page nor the Hugging Face card declares a licence, and the University of Washington states that it does not own the copyright of the questions and documents). The model answers and uncertainty scores on those TriviaQA questions remain in that archive (`uscite/M1_*.json`, identified by `row_id`; some answers repeat words of the question).

SQuAD 2.0 passages and questions **are** distributed since 15 November 2026, under CC BY-SA 4.0 (see below).

All models are downloaded at run time, by whoever runs the code, from the provider's official Hugging Face repository at a pinned revision, with `trust_remote_code=False`. Whoever runs the code accepts the model's licence and use policy; for gated models such as Gemma this happens on the model page before download.

**Distributed:**

- Numeric scores computed from model outputs (probabilities, W, intervals) in `results/` and `research_originals/`.
- Full reasoning texts and answers of up to 16 tokens after `</think>` from Qwen3-8B, Phi-4-reasoning and DeepSeek-R1-Distill-Llama-8B, in `results/reasoning_part_B_2026-11-16/` (`ragionamenti.csv`, `ripetibilita.csv`, `punteggi.csv`). These are model outputs, not original IndetBench material.
- Short generated answers, at most 8 generated tokens (for example "YES", "NO" or "UNKNOWN", sometimes followed by the start of an explanation), in the `generated` column of the `punteggi.csv` files under `results/`. These are model outputs, not original IndetBench material. See [Model outputs](#model-outputs) below.
- The original output archives of Tests U, U2, M and C in [`research_originals/step2/outputs/`](../research_originals/step2/outputs/README.md) (owner's decision, 15 November 2026): per-row scores, generated answers (including LM-Polygraph samples and natural-passage answers, longer than 8 tokens), logs, environment listings and the SIRIN probes trained in this project.
- Text derived from SQuAD 2.0, under **CC BY-SA 4.0** with attribution and a description of the changes: in those archives and in [`research_originals/step2/test_c_selection/righe_C.json.gz`](../research_originals/step2/test_c_selection/righe_C.json.gz). Exact list of files: [`research_originals/step2/outputs/README.md`](../research_originals/step2/outputs/README.md#licences-and-attribution).
- SQuAD 2.0 question IDs and Wikipedia article titles, also in one selection record, [`research_originals/step2/test_c_selection/Chiusura_selezione_DUE-nat_199_C-sel-8.md`](../research_originals/step2/test_c_selection/Chiusura_selezione_DUE-nat_199_C-sel-8.md). Attribution is given in the dataset table below.

## Models

| Model (Hugging Face ID) | Used for | Pinned revision | Licence declared on the model card | Gated |
|---|---|---|---|---|
| `Qwen/Qwen3-8B` | generator, Tests U/U2/M/C; positive control, 14 Nov run; geometry track v10–v19 | `b968826d9c46` | Apache-2.0 | no |
| `Qwen/Qwen3-1.7B` | geometry track, v10 test run | `70d244cc86cc` | Apache-2.0 | no |
| `Qwen/Qwen3-4B` | zero-shot judge (SIRIN M3) | `1cfa9a720891` | Apache-2.0 | no |
| `mistralai/Mistral-Nemo-Instruct-2407` | generator, Tests U/U2/M/C; geometry track v10, v13–v19 | `04d8a90549d2` | Apache-2.0 | no |
| `allenai/OLMo-2-1124-7B-Instruct` | generator, Tests U/U2/M/C | `470b1fba1ae0` | Apache-2.0 | no |
| `meta-llama/Llama-3.1-8B-Instruct` | generator, Tests U/U2/M/C; base model of the Obeso et al. probes; geometry track v13–v19 | `0e9e39f249a1` | Llama 3.1 Community License and Acceptable Use Policy | yes (manual approval) |
| `google/gemma-2-9b-it` | new-model run, 14 Nov 2026 | `11c9b309abf7` | Gemma Terms of Use and Gemma Prohibited Use Policy | yes |
| `01-ai/Yi-1.5-9B-Chat` | new-model run, 14 Nov 2026 | `1a0fc698cf88` | Apache-2.0 (with a NOTICE file from 01.AI) | no |
| `tiiuae/Falcon3-7B-Instruct` | new-model run, 14 Nov 2026 | `1e57a0ecd176` | TII Falcon-LLM License 2.0 (`falcon-llm-license`) | no |
| `microsoft/phi-4` | new-model run, 14 Nov 2026; geometry track v19 (pilot) | `2db69c1c3e91` | MIT | no |
| `Qwen/Qwen3-32B` | larger-model run, 15 Nov 2026; geometry track v19 (pilot) | `9216db5781bf` | Apache-2.0 | no |
| `allenai/OLMo-2-0325-32B-Instruct` | larger-model run, 15 Nov 2026 | `b96024342a77` | Apache-2.0 | no |
| `google/gemma-2-27b-it` | larger-model run, 15 Nov 2026 | `aaf20e6b9f4c` | Gemma Terms of Use and Gemma Prohibited Use Policy | yes |
| `meta-llama/Llama-3.3-70B-Instruct` | larger-model run, 15 Nov 2026 (4-bit nf4) | `6f6073b42301` | Llama 3.3 Community License and Acceptable Use Policy | yes (manual approval) |
| `microsoft/Phi-4-reasoning` | reasoning run (part B), 16 Nov 2026 | `1de18ec97600` | MIT | no |
| `deepseek-ai/DeepSeek-R1-Distill-Llama-8B` | reasoning run (part B), 16 Nov 2026 | `6a6f4aa41979` | MIT; derived from Llama-3.1-8B, so the Llama 3.1 Community License also applies | no |
| `HuggingFaceTB/SmolLM2-360M-Instruct` | CPU smoke test and 240-pair study | `c15f933c7343` | Apache-2.0 | no |
| `HuggingFaceTB/SmolLM2-1.7B-Instruct` | 240-pair study (CPU) | `31b70e2e869a` | Apache-2.0 | no |
| `Qwen/Qwen2.5-0.5B-Instruct` | 240-pair study (CPU) | `7ae557604adf` | Apache-2.0 | no |
| `Qwen/Qwen2.5-1.5B-Instruct` | 240-pair study (CPU) | `989aa7980e4c` | Apache-2.0 | no |
| `allenai/OLMo-2-0425-1B-Instruct` | 240-pair study (CPU) | `48d788eca847` | Apache-2.0 | no |
| `TinyLlama/TinyLlama-1.1B-Chat-v1.0` | 240-pair study (CPU) | `fe8a4ea1ffed` | Apache-2.0 | no |

The full 40-character revisions are in the sources named in [REFERENCES.md](REFERENCES.md#references-and-attribution). Revision checks for the models of the original experiments are logged in [`research_originals/hf_revisions_verified.json`](../research_originals/hf_revisions_verified.json).

### Notes on specific terms

- **Llama 3.1 and 3.3.** Each licence's attribution and naming requirements apply when Llama Materials, or products or models that contain them, are distributed. This repository distributes neither. Anyone running the code must accept the licence of the model used and comply with the Acceptable Use Policy.
- **Gemma 2.** The Gemma Terms of Use impose notice and use-restriction obligations on distributions of Gemma or of Model Derivatives. This repository distributes neither. The Gemma Prohibited Use Policy applies to anyone who runs the model through this code.
- **Falcon 3.** The TII Falcon-LLM License 2.0 and its acceptable use policy apply to anyone who downloads and runs the model: <https://falconllm.tii.ae/falcon-terms-and-conditions.html>.
- **Yi-1.5.** The NOTICE file in the model repository asks for attribution in derivative works of the model. IndetBench does not distribute a derivative model. It acknowledges anyway that the results labelled Yi-1.5-9B-Chat were obtained with Yi-1.5-9B-Chat by 01.AI, used under the Apache License 2.0.
- **Apache-2.0 and MIT models.** No weights are redistributed, so no licence copy is required. The models are acknowledged in this table and cited in [REFERENCES.bib](REFERENCES.bib).

## Model outputs

Some files under `results/` contain text generated by the models above: the `generated` column of `punteggi.csv`, the `parsed` column derived from it and, for the reasoning run, the `ragionamento` columns of `ragionamenti.csv` and `ripetibilita.csv`. The archives in `research_originals/step2/outputs/` contain more model outputs (generated answers, samples, judge and probe scores) from Qwen3-8B, Mistral-Nemo, OLMo-2, Llama-3.1-8B and Qwen3-4B. The run outputs in `geometry_track/` contain answer probabilities, first tokens and short generated answers from Qwen3-8B, Qwen3-1.7B, Mistral-Nemo and Llama-3.1-8B and, for the v19 pilot, Phi-4 and Qwen3-32B (probabilities and first tokens only).

- These outputs are **not original IndetBench material**, and the AGPL licence of this repository does not apply to them.
- They are published only as part of the research record, so that the reported scores can be audited.
- Any use of them must follow the terms and use policies of the model that produced them, listed above.

## Methods and probes

| Component | Use | Licence (checked in the repository) | Redistributed |
|---|---|---|---|
| LM-Polygraph (`lm-polygraph==0.7.0`) | uncertainty estimators, Test M | MIT (Copyright © 2023 MBZUAI) | no, installed from PyPI |
| SIRIN (commit `ef3bed1`) | answerability probe and judges | Apache-2.0 | no, installed from GitHub |
| Hallucination probes, Obeso et al. (code `295450e`, weights `obalcells/hallucination-probes` at `db581ce2166d`) | linear and LoRA probes on Llama-3.1-8B | Apache-2.0 | no, downloaded at run time |

If any of these is ever vendored, its LICENSE and NOTICE files must be copied with it.

## Datasets

| Dataset | Use | Licence | Redistributed |
|---|---|---|---|
| SQuAD 2.0 (`rajpurkar/squad_v2`, revision `3ffb306f725f`) | probe training/positive control (Test M B); natural cases of Test C | CC BY-SA 4.0 | **Yes, since 15 Nov 2026**, adapted rows under CC BY-SA 4.0: the natural Test C cases (including the full selection `righe_C.json`) and the Test M SQuAD rows, inside `research_originals/step2/`. Source: Rajpurkar, Jia & Liang (2018), [SQuAD 2.0](https://rajpurkar.github.io/SQuAD-explorer/), [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/); changes and file list in [`research_originals/step2/outputs/README.md`](../research_originals/step2/outputs/README.md#licences-and-attribution) |
| TriviaQA (`mandarjoshi/trivia_qa`, `rc.nocontext`, validation) | M1 positive control | none declared (checked 15 Nov 2026; card field: unknown) | no |
| `obalcells/longfact-annotations` (revision `949fd2f71b3e`) | M4 positive control | not declared in the dataset card | no |
| `obalcells/triviaqa-balanced` (revision `620117a4967f`) | M4 reserve control | not declared in the dataset card | no |

All benchmark items that the repository does publish were written for IndetBench:

- [`data/smol_stat_v01_frozen.jsonl`](../data/smol_stat_v01_frozen.jsonl);
- the frozen Test M and Test C synthetic sets in `research_originals/step2/frozen/`;
- the examples in `examples/`.

They are covered by the root licence.

The Test C generator ([`gen_testC.py`](../research_originals/step2/scripts/gen_testC.py)) uses three packages: `geonamescache` (MIT; data from [GeoNames](https://www.geonames.org/), CC BY 4.0), `faker` (MIT) and `english-words` (MIT; word lists *web2* and *GCIDE*). They serve **only to build an exclusion list**, so that the invented entity names never coincide with a real place, person or English word. No entry from these lists appears in the published data.

## v2 generator (draft, 18 November 2026)

[`src/indetbench/gen_v2.py`](../src/indetbench/gen_v2.py) uses only the Python standard library. Its vocabulary (entities, predicates, conditions, domains and uncertainty markers) and its templates were written for this project; no third-party dataset, text or model output is used to build v2 prompts. The generator, the prompts it produces and [V2_GENERATOR_SPEC.md](V2_GENERATOR_SPEC.md) are original IndetBench material under AGPL-3.0-or-later. No v2 data file is distributed yet; `results/v2_draft_audit_2026-11-18/` holds only audit statistics of generated text, with the SHA-256 of the files they were computed on. Model answers to v2 prompts, once collected, will be third-party model outputs as described in [Model outputs](#model-outputs).

## Software libraries

| Library | Licence (package metadata) |
|---|---|
| PyTorch (`torch`) | BSD-3-Clause |
| Transformers | Apache-2.0 |
| Accelerate | Apache-2.0 |
| Tokenizers | Apache-2.0 |
| huggingface_hub | Apache-2.0 |
| Datasets | Apache-2.0 |
| NumPy | BSD-3-Clause (with bundled components under 0BSD, MIT, Zlib, CC0-1.0) |
| pandas | BSD-3-Clause |
| loguru | MIT |
| Bandit (CI security scan only) | Apache-2.0 |

All are installed from PyPI and none is vendored. All of these licences permit use alongside the AGPL-3.0-or-later licence of the original code.

## Patents and legal review

The AGPL-3.0 includes a patent licence from contributors for the original IndetBench material only (section 11). It grants nothing for third-party components. Before any commercial use, or any distribution beyond this repository, have the third-party terms above reviewed by a lawyer.
