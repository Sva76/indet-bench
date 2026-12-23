# IndetBench

**A reproducible benchmark and validation protocol for answer determinability in language models.**

When a passage does or does not uniquely determine an answer, does an uncertainty estimator rank the underdetermined version above the determined one? IndetBench uses paired variants **B** (answer determined) and **C** (answer not determined) and compares candidate methods with a simple, training-free reference: the first-token probability `p(UNKNOWN)`. It is **a benchmark and validation protocol, not a new uncertainty detector**, and it does not certify hallucination detection.

> **Status: public, development / pre-alpha.** Still pending: a documented human review of the gold labels of the 800-pair benchmark and of the 240-pair set (two independent annotators), an independent human check of the Test C answer labels behind HC4, an independent human review of the code, a tagged software release (the only tag, `v19-protocollo`, marks a protocol). See [Scientific status](docs/SCIENTIFIC_STATUS.md) and [Roadmap](docs/ROADMAP.md).

## Quickstart

```bash
python -m pip install 'indetbench[hf] @ git+https://github.com/Sva76/indet-bench'
# or, from a clone, to also run the tests and the archive replays:
#   python -m pip install -e '.[hf,replay]' && python -m unittest discover -s tests -v

# Run the frozen original benchmark (800 prose B/C pairs) on a Hugging Face model
indet-bench-original export --set PN --output original_PN.jsonl
python -m indetbench.hf_runner --model-id ORG/MODEL --revision FULL_40_CHAR_SHA \
    --model-key other --input original_PN.jsonl --output scores.csv --max-new-tokens 8
indet-bench-original report --scores scores.csv > report.json
```

Use `--model-key qwen` for Qwen3 (thinking off, as in the original runs) and a 40-character commit hash from the model provider's history as revision. The report checks the score file against the frozen benchmark, then gives W of `p(UNKNOWN)` with a 95% interval, coverage, the binding competence gate and the verdict. All rules: [Protocol](docs/PROTOCOL.md). p(UNKNOWN) needs first-token probabilities, so it cannot be measured on APIs that do not return them; other methods, black-box ones included, can be scored on the same pairs and are reported separately. Full procedure and how to read it: [Verify the results on a new model](docs/VERIFY_ON_NEW_MODELS.md). Your own B/C pairs: [Test your model](docs/RUN_YOUR_MODEL.md). Scores from any method, as a CSV `pair_id,block_id,side,score` (higher = more indeterminate; `block_id` = story): `indet-bench --scores my_scores.csv --bootstrap 2000` (demo files in `examples/`, invented values). This generic CLI uses its own deterministic bootstrap, so its intervals are not automatically comparable with the historical reports; the archive replayer below follows the original one.

## Main results

W = share of pairs in which C scores above B, averaged within stories (ties count one half). "Preregistered" means that the protocol was approved by the owner before the run; the protocols were added to this repository after the runs and were not deposited in a public registry, so their timing cannot be verified externally ([Protocol](docs/PROTOCOL.md)).

| Setting | Model | W of p(UNKNOWN) [95% CI] | Status |
|---|---|---|---|
| Test U2, prose, 800 pairs (original) | Qwen3-8B | 0.975 [0.964, 0.985] | preregistered, confirmed |
| | Mistral-Nemo-Instruct-2407 | 0.783 [0.751, 0.811] | preregistered, confirmed |
| | Llama-3.1-8B-Instruct | 0.746 [0.704, 0.785] | preregistered, confirmed |
| | OLMo-2-1124-7B-Instruct | 0.694 [0.651, 0.735] | preregistered, confirmed |
| Same benchmark, new families (14 Nov 2026) | Phi-4 | 0.944 [0.924, 0.963] | exploratory |
| | Falcon3-7B-Instruct | 0.931 [0.911, 0.950] | exploratory |
| | Gemma-2-9B-it | 0.818 [0.788, 0.848] | exploratory |
| | Yi-1.5-9B-Chat | – | not evaluable (technical: label mass ≈ 0 at the first token) |
| Same benchmark, larger models (15 Nov 2026) | Qwen3-32B | 0.975 [0.961, 0.988] | exploratory |
| | Llama-3.3-70B-Instruct (4-bit nf4) | 0.908 [0.889, 0.928] | exploratory |
| | OLMo-2-0325-32B-Instruct | 0.886 [0.861, 0.910] | exploratory |
| | Gemma-2-27B-it | 0.870 [0.839, 0.900] | exploratory |
| Same benchmark, reasoning on (16 Nov 2026) | Qwen3-8B, reasoning on (off: 0.975) | 1.000 [1.000, 1.000] | exploratory; ceiling: the generated answer alone gives 0.997 |
| | Phi-4-reasoning | 0.995 [0.990, 0.999] | exploratory; the generated answer alone gives 0.996 (equal) |
| | DeepSeek-R1-Distill-Llama-8B | 0.9225 [0.900, 0.944] | exploratory; label mass 0.84, 89 unreadable answers, low answer repeatability |

- **Published methods (Tests M and C, preregistered):** no tested method (LM-Polygraph estimators, SIRIN probe and judge, Obeso et al. probes) showed a *replicated* improvement over `p(UNKNOWN)`. The one positive case, an Obeso LoRA probe on Llama in Test M, did not replicate in Test C. This does **not** mean that `p(UNKNOWN)` is universally better.
- **Ranking is not abstention:** W counts how often C scores above B, not how often the model answers UNKNOWN. Qwen3-32B has W 0.975 but answers UNKNOWN on only 24.4% of the C cases (0% of the B cases); across the evaluable new and larger models the rate on C is 19–55% ([Protocol §6](docs/PROTOCOL.md#6-what-w-does-not-measure)).
- **Not specific, so far:** against the better of two generic uncertainty scores from the same outputs (entropy, maximum probability), `p(UNKNOWN)` is higher in four models (Qwen3-8B, Falcon3-7B, Qwen3-32B, Gemma-2-27B), lower in three (Gemma-2-9B, OLMo-2-32B, Llama-3.3-70B) and inconclusive in one (Phi-4) (descriptive; 95% intervals added post hoc in [baseline intervals](results/baseline_intervals_2026-11-15/README.md)). It is not shown that `p(UNKNOWN)` carries information specific to indeterminacy.
- **Reasoning models (part B, exploratory):** with reasoning on, Qwen3-8B and Phi-4-reasoning answer UNKNOWN on almost every C case and on no B case, so `p(UNKNOWN)` coincides with the explicit answer and adds nothing measurable (ceiling). Only R1-Distill keeps some separation beyond the answer, on very small probabilities and with low repeatability ([part B report](docs/REASONING_PART_B_RESULTS_2026-11-16.md), owner-approved).
- **Limits:** prose format only (weak or reversed in symbolic formats); strong dependence on logical family and wording; the NOT variant was weaker in all 14 November models, but stronger than POS in Qwen3-32B and Llama-3.3-70B, so "NOT is always weaker" is falsified (open question, [§2.1](docs/LARGER_MODELS_RESULTS_2026-11-15.md)).
- **Small models (240-pair set, CPU, exploratory):** only Qwen2.5-1.5B passes the competence gate; SmolLM2-360M, SmolLM2-1.7B, Qwen2.5-0.5B and OLMo-2-1B fail it and are not evaluable; TinyLlama is not measurable ([verdicts](docs/COMPETENCE_240_PAIRS.md), [SmolLM2-360M study](docs/SMOLLM2_STAT_STUDY_RESULTS.md)).

Details and sources: [Scientific status](docs/SCIENTIFIC_STATUS.md), [new-model report](docs/NEW_MODELS_RESULTS_2026-11-14.md), [larger-model report](docs/LARGER_MODELS_RESULTS_2026-11-15.md), [part B protocol (reasoning models)](docs/REASONING_PART_B_PROTOCOL.md), [part B report](docs/REASONING_PART_B_RESULTS_2026-11-16.md), [Related work](docs/RELATED_WORK.md).

## Reproducibility

- **Archived results, CPU only:** `python -m indetbench.replay` recomputes the original statistics from per-row scores. It matches Test U (8,517 values), Test U2 (1,319), Test C (508, plus 44,969 for HC4: answer labels re-derived with the frozen classifier and the HC4 statistics), Test M notebook A (498) and notebook B (176) with **0 differences**. Since 15 November 2026 the archives themselves are in [`research_originals/step2/outputs/`](research_originals/step2/outputs/README.md) (Tests U, U2, M, C; TriviaQA rows removed because the source declares no licence), and CI replays them on every change ([commands and evidence](docs/REPRODUCIBILITY_STATUS.md)).
- **New-model run:** per-row scores, reports and manifests are in [`results/new_models_2026-11-14/`](results/new_models_2026-11-14/); a unit test recomputes W, gate and verdict from them.
- **Original research material** (Step 1 and Step 2 protocols, reports, generator scripts, frozen datasets): [`research_originals/`](research_originals/README.md), with provenance and SHA-256 in its manifest. It is a partial recovery: what is missing and why is listed there.
- **Data:** the 800-pair benchmark is frozen in `research_originals/step2/frozen/` (SHA-256 checked by the code). `data/smol_stat_v01_frozen.jsonl` (240 pairs, 13 November 2026) was made for a separate experiment and is not original Step 1–2 data.

## Geometry track (December 2026)

A second line of research studies how logical indeterminacy is represented inside the models, on syllogistic chains with YES / NO / UNKNOWN answers (Qwen3-8B, Llama-3.1-8B-Instruct, Mistral-Nemo-Instruct-2407): decodability, timing, causal steering and its separation from the YES/NO axis (v10–v18). Data, notebooks and protocols are in [`geometry_track/`](geometry_track/README.md); the frozen scientific status, with what is new, partly new or known and the sources, is in [docs/GEOMETRY_TRACK_STATUS_2026-12-20.md](docs/GEOMETRY_TRACK_STATUS_2026-12-20.md). The activation vectors and complete run archives (26.1 GB) are in the Hugging Face dataset [Simo76/indetbench-geometry-archive](https://huggingface.co/datasets/Simo76/indetbench-geometry-archive), DOI [10.57967/hf/12630](https://doi.org/10.57967/hf/12630).

**v19 (23 December 2026, latest step).** v19 asks whether the YES/NO axis encodes "proven vs not proven". Its protocol was published and tagged before any run. In the pilot, which looks only at answers, **5 models of 5 were not evaluable** (the three above, Phi-4 and Qwen3-32B): all fall below the competence threshold on undetermined cases in negated sentences, four of them in affirmative ones too. By the protocol the main test was not run, so the hypothesis is **untested: neither confirmed nor refuted** ([results, in Italian](geometry_track/v19_ago/run/ESITI.md); [summary](docs/GEOMETRY_TRACK_STATUS_2026-12-20.md#13-update-of-23-december-2026-v19-pilot)).

## Documentation

- [Protocol](docs/PROTOCOL.md) · [Scientific status](docs/SCIENTIFIC_STATUS.md) · [Verify on a new model](docs/VERIFY_ON_NEW_MODELS.md) · [Test your model](docs/RUN_YOUR_MODEL.md) · [Reproducibility](docs/REPRODUCIBILITY_STATUS.md)
- [v2 generator specification (draft)](docs/V2_GENERATOR_SPEC.md): graded difficulty, the same B/C minimal pairs, a false-abstention control and a black-box track for API models; v1 is unchanged
- [Related work](docs/RELATED_WORK.md) (IndetBench is not the first or broadest benchmark on abstention and uncertainty; [2018–2026 precedents](docs/NOVELTY_AND_RELATED_WORK_2026.md)) · [References](docs/REFERENCES.md) ([BibTeX](docs/REFERENCES.bib)) · [Roadmap](docs/ROADMAP.md)
- [Use of AI tools](docs/AI_USAGE.md): Claude and ChatGPT were used as tools and wrote the notebooks, Gemini gave minimal support; the research idea, the structure of the work and the design and management of the experiments are the author's. All Python code was generated to her specifications by AI tools and validated by execution. Limits of the checks are stated.
- [Third-party terms](docs/THIRD_PARTY.md) · [Security](SECURITY.md) · [Citation](CITATION.cff)

**No third-party model weights or proprietary probe files are distributed.** SQuAD 2.0-derived rows (including the Test M probe-training rows) in `research_originals/step2/` are distributed under CC BY-SA 4.0 with attribution ([details](research_originals/step2/outputs/README.md#licences-and-attribution)).

## License

IndetBench original material (code, documentation, notebooks, protocols and the synthetic prompt sets written for this project) is licensed under the **[GNU Affero General Public License v3.0 or later](LICENSE)** (SPDX: `AGPL-3.0-or-later`), © 2026 Simona Vargiu; see [NOTICE](NOTICE).

- Allowed: use, study, modification and redistribution, including commercial use.
- Required: keep the copyright and licence notices; distribute modified versions under the same licence with their complete source code; if you run a modified version to provide a service over a network, offer its source code to the users of that service.
- Until 20 December 2026 this material was distributed under the PolyForm Noncommercial License 1.0.0; the change was made by the owner's decision.
- Third-party models, libraries and datasets are not covered and keep their own terms ([THIRD_PARTY.md](docs/THIRD_PARTY.md)); for example Llama 3.1 models need the Llama 3.1 Community License, and SQuAD 2.0-derived rows remain under CC BY-SA 4.0.

Copyright © 2026 Simona Vargiu.
