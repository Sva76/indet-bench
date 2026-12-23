# Geometry track: scientific status (v10–v18 frozen 20 December 2026; updated 23 December 2026)

This is the official status of the IndetBench geometry track (v10–v18) on 20 December 2026, as approved by the owner. Data, notebooks, protocols and the post-hoc script are in [`geometry_track/`](../geometry_track/README.md).

> **Correction of 22 December 2026 (labels, interpretation and disclosure only; no number changed).** (1) H3 (§7) passed its own test, but the joint reading rule of the v15 protocol, which was not cited here, forbids reading it as a preserved signature of indeterminacy, because H1b failed. Its novelty label is withdrawn. (2) v18 (§10) is relabelled from *confirmatory* to *exploratory*: it reuses the texts and the random directions of v17, and one of its margins was chosen after v17. (3) The meaning and limits of *preregistered* on this page are now stated below. The run files keep their original wording.

> **Correction of 23 December 2026 (sources and completeness; no conclusion changed).** The main result values in §1 and §3–11 were compared again with the archived files, and the post-hoc script reproduces `posthoc_results.json` with no difference. Four points were corrected: (1) §1, the UNKNOWN shares came from the v17 baseline, not from the v15 run; both are now given. (2) §3, a rounding (87.2° → 87.1°). (3) §7, H1b: the v15 outcome is now given per model and the secondary pairs of v16 are stated (in `v16_H1b_confirmation/run/ESITI.md` the AUC printed next to the primary verdict is that of all pairs together, not of the primary test). (4) §7, the weaker H4 result for a closing *link* sentence, already in `posthoc_results.json`, had been left out. The v19 pilot is added in §13. Two post-hoc observations were added later the same day: the within-pair comparison of UNKNOWN with NO in v15 (§7, notes) and the behaviour of the unknown under negation in the v19 pilot (§13).

**How to read it.**

- **Status** distinguishes *confirmed* results (preregistered rule passed), *negative* results (preregistered rule failed, or no evidence found) and *exploratory* observations (decided after seeing the data; to be confirmed independently).
- **Preregistered** on this page means that the protocol was fixed before the run according to the project's own records (dates in the protocol files, SHA-256 checked by the notebooks). It was **not** deposited in a public registry, and its timing **cannot be verified externally**: the protocols and results of v10–v18 were added to this repository together, on 20 December 2026, after the runs (for example, v15 ran on 19 December), and no git tag was created. This departs from the rule in [PROTOCOL.md](PROTOCOL.md) that a protocol is committed and tagged before its run.
- **Novelty** is one of *new* (not found in the works we searched), *partly new* (an extension of known results to a new setting) or *known*. It comes from a **targeted, non-systematic search**; a systematic review is still to be done, so a "new" label may fall.
- Sources marked **(not read in full)** were consulted only through their abstract or an automatic summary of the page. Read them in full before citing them for a specific claim.
- Activation vectors and complete run archives: Hugging Face dataset [Simo76/indetbench-geometry-archive](https://huggingface.co/datasets/Simo76/indetbench-geometry-archive), DOI [10.57967/hf/12630](https://doi.org/10.57967/hf/12630).
- Numbers in §3–5a are read from the result and audit files of each run, named in each section. All post-hoc numbers below are recomputed by [`geometry_track/posthoc/posthoc_analyses.py`](../geometry_track/posthoc/posthoc_analyses.py) into `posthoc_results.json`. The two observations added on 23 December (§7, notes; §13) have their own sources, given there.
- Models: Qwen3-8B, Llama-3.1-8B-Instruct, Mistral-Nemo-Instruct-2407. Numbers are given in this order.

## 1. Logical behaviour of the models

| Result | Status | Novelty |
|---|---|---|
| IndetBench three-answer tasks (YES / NO / UNKNOWN) on syllogistic chains, with determined and undetermined versions | method | partly new: three-valued logical datasets exist ([Tafjord et al. 2021](https://doi.org/10.18653/v1/2021.findings-acl.317); [Han et al. 2024](https://doi.org/10.18653/v1/2024.emnlp-main.1229)); the minimal-pair design with identical words is ours |
| Models rarely recognise missing information: in the v13 pilot only Qwen3-8B with reasoning on separated "C unknown" from "C false"; on the 576 texts of v15 block A, the share of UNKNOWN answers on undetermined texts is 2.1% / 70.5% / 26.0% (and 3.5% / 52.1% / 12.2% on determined texts) in the v15 run; the baseline of the v17 run, on the same texts and without a push, gives 2.1% / 70.5% / 26.4% (and 3.1% / 51.7% / 12.5%), a difference of one text per cell at most | confirmed (descriptive) | known in general |
| Conversion error: the models answer YES both to "Belonging to X requires being P" and to its converse (accuracy on the converse 0.10 / 0.12 / 0.04) (v16) | confirmed (descriptive) | known (classic error) |
| The propensity to answer UNKNOWN and the chosen answer dissociate (see §11) | exploratory | partly new |

## 2. Geometric analysis methods

Layer-by-layer activations; vectors, norms, angles and projections; axes A and B with controls; logical component C and reference CTRL; metrics D (dominance) and K (compensation); permutations, bootstrap and corrections for multiple tests; lexical controls and isotropic and anisotropic placebos; separate construction and verification samples; design-faithful nulls (permutation of the slot→form schema across families); cross-fitted layer choice.

**Novelty: known methods** (probing with controls: [Hewitt & Liang 2019](https://doi.org/10.18653/v1/D19-1275); linear truth directions: [Marks & Tegmark 2024](https://arxiv.org/abs/2310.06824) (not read in full)). They are presented as tools.

## 3. Single syllogisms and composition (v11.9, Qwen3-8B)

Files: [`geometry_track/v11_9_composition/`](../geometry_track/v11_9_composition/) (notebook, results, independent audit).

One quintet of syllogisms A–E (stories S119, S130, S141, S147, S171) in all 325 ordered sequences without repetition (5 + 20 + 60 + 120 + 120), 25,320 requests, layers 21–36. The analyses covered pair-level changes, AB vs BA, different pairs, the 120 permutations of the quintet, the distance from the sum of the individual representations, higher-order interactions, position and number of syllogisms, and a logically irrelevant control L (the question asks about another person, so the changed facts do not matter).

- **Result:** composition changes the geometry a lot, and almost equally in the control. With all five syllogisms, the composed change lies 96.9% outside the space spanned by the individual changes (control: 95.9%), and its relative distance from the sum of the individual changes is 0.757 (control: 0.743); the corresponding position-based distance is 0.618 (control: 0.610) (`audit/dati/progressione.csv`). Over the ten order inversions the mean angle is 86.5° with the original subject and 87.1° in the control (descriptive; retrospective check of 19 December).
- **Limits:** a single quintet; the 120 orders, the layers and the masks are not independent replicates; all measures are descriptive.
- **Status:** negative for specificity. It is **not shown** that the effect is specific to indeterminacy. The composition law is kept as a separate line of research until its logical specificity is shown.
- **Novelty: not assessed.** No targeted literature search was made for this point; the logically irrelevant control is part of our design.

## 4. Stability of the individual fingerprint (v12.0 and v12.1, Qwen3-8B)

Files: [`geometry_track/v12_0_single_signature/`](../geometry_track/v12_0_single_signature/) and [`geometry_track/v12_1_relations/`](../geometry_track/v12_1_relations/) (notebooks, results, audit and the 12.1.1 verification).

Reordering (P), paraphrase and reordering (Q), the same with new person names (N), new group names (R), and retrieval of the original signature among alternatives.

- **v12.0 (66 families, 197 minimal problems, preregistered tests G1 and G2):** both pass with small effects. G1, the original configuration among 8 after paraphrase: 0.140 against 0.125 by chance, 95% CI [0.128, 0.153], Holm-corrected p = 0.014. G2, the subject's correct link among 2 in N: 0.558 against 0.5, [0.528, 0.588], p = 0.0002. The control that swaps two other people stays at chance (0.47–0.50), and the subject's advantage is smaller for UNKNOWN items than for YES and NO items (`audit/dati/diagnostica_R.csv`). Descriptively, a minimal problem is recognised first among its candidates in 46.7% (P), 27.9% (Q) and 12.2% (N) of cases against 6.1% by chance, but a plain word-count comparison recognises them at least as well (100%, 100%, 85%), so this recognition is lexical, not evidence of a logical signature.
- **v12.1 (72 new families, preregistered test T3):** after the group names change, the configuration that keeps all three people's relations is chosen in 0.489 of cases against 0.5 by chance, [0.475, 0.503], p = 0.93: **failed**. Descriptively, in layers 21–36 the original is first among 12 in 8.37% (N), 7.91% (P) and 8.02% (Q) of cases, against 8.33% by chance; first in all three in 96 of 2,592 (3.7%) (`verification_12_1_1/analisi/fasce_sintesi.csv`). A word-pair method recovers every original, so these first places are descriptive only.
- **Status:** negative overall. A unique signature that survives paraphrase and a change of names is **not demonstrated**: a small preregistered effect in v12.0 was not confirmed by the stricter v12.1 test.
- **Novelty: not assessed.** A specific hypothesis, explored and not confirmed; no targeted literature search was made.

## 5. Geometric resonance (v11.8, Qwen3-8B)

Files: [`geometry_track/v11_8_resonance/`](../geometry_track/v11_8_resonance/) (notebook, results, audit).

How the signature of an undetermined (I) versus determined (D) syllogism changes as the same problem is embedded among k = 1, 2, 5, 10, 20 others; 66 stories, 9,108 requests; interaction between individual representations, isolated vs combined syllogisms, symmetric and antisymmetric components.

- **Result:** the primary test, the slope of the I−D gap against log₂ k, is 0.0011, 95% CI [−0.0031, 0.0053], p = 0.60: **no statistically significant evidence** of a resonance specific to indeterminacy. Of six Holm-corrected secondary tests only the slope of I alone is significant (0.019, [0.006, 0.032], p = 0.035): the undetermined case depends on context, but not differently from the determined one. This does not show that the phenomenon is absent.
- **Status:** negative (no evidence).
- **Novelty: not assessed.** An exploratory hypothesis without statistically significant evidence; no targeted literature search was made.

## 5a. A frozen UNKNOWN axis on new families (v12.0 → v12.1, preregistered, Qwen3-8B)

- **v12.0:** an UNKNOWN axis built while leaving one logical form out put UNKNOWN first in all 66 families (exploratory). It cannot be interpreted: in v12.0 a textual cue (none of the asked person's groups appears in the rules) predicts the expected answer in 7,920 of 7,920 texts.
- **v12.1** removes the cue (every group appears in the rules, and the same words allow all three answers). The axis frozen in v12.0 puts UNKNOWN first more often than chance in both preregistered tests. T1, same words with different links between groups: 0.440 against 1/3, 95% CI [0.376, 0.503], Holm-corrected p = 0.0017. T2, one token of the question changed: 0.402 against 1/3, [0.375, 0.430], p = 0.00015.
- **But** the advantage comes almost entirely from YES. Head to head, UNKNOWN beats YES in 0.67 (T1) and 0.63 (T2) of comparisons, but beats NO in only 0.55, [0.49, 0.61], and 0.52, [0.49, 0.54]: not distinguishable from chance (`verification_12_1_1/analisi/testa_a_testa.csv`). The model's first token is UNKNOWN in 12.2% of undetermined texts in version N.
- **Status:** confirmed against chance (one model, one band of layers); the separation from NO is weak, consistent with the UNKNOWN–NO asymmetry of §10–11.
- **Novelty: partly new.** An "unanswerable" direction is known in reading comprehension ([Slobodkin et al. 2023](https://doi.org/10.18653/v1/2023.emnlp-main.220); [Lavi et al. 2026](https://doi.org/10.18653/v1/2026.eacl-long.29)); here an axis frozen on one set of logical families transfers to new families with the textual cue removed (one model).

## 6. Confounds identified and removed

| Version | Problem found | Outcome |
|---|---|---|
| v11 | textual cue: counting how many of the asked person's groups are named in the rules separates "C unknown" from "C determined" in 4,000 of 4,000 texts (retrospective check, 19 December) | removed in later designs |
| v12.0 | textual cue: none of the asked person's groups in the rules predicts UNKNOWN in 7,920 of 7,920 texts; recognition of the original among reworded texts is reproduced by word matching | removed in v12.1 (§5a); recognition treated as descriptive (§4) |
| v13 | behavioural difficulty in recognising UNKNOWN | moved to internal-state analysis |
| v14 | frequency of the properties named in the rules | removed by the P/Q design of v15 |
| v15 | token length | **the results withstand the control** (a tokenisation influence is not excluded altogether) |
| v15 CPU audit | lexical recognisability of the closing sentence | concerns the audit's new raw-vector measure; on the original scores it affects only the cases in which the closing sentence is a rule (§7) |

The risk that probes read format or wording instead of reasoning is documented ([Sahoo et al. 2026](https://doi.org/10.48550/arXiv.2606.02907) (not read in full)). **Novelty: known risk;** the controls are ours.

## 7. Extended experiment v15 (preregistered)

4,464 texts per model (block A: 576; block B: 3,888), new families, two independent logical verifiers.

| Hypothesis | Status | Values | Novelty |
|---|---|---|---|
| H0: UNKNOWN separated from determined with identical words, and above both YES and NO | **confirmed** | AUC 0.78 / 0.77 / 0.83 | partly new: the "unanswerable" direction is known in reading comprehension ([Slobodkin et al. 2023](https://doi.org/10.18653/v1/2023.emnlp-main.220); [Lavi et al. 2026](https://doi.org/10.18653/v1/2026.eacl-long.29)); new here: deduction from premises, minimal pairs |
| H1a: the six syllogistic forms are decodable | **confirmed** | accuracy 0.82 / 0.88 / 0.81 (chance 0.17) | partly new: logical structure has been probed before ([Manigrasso et al. 2024](https://doi.org/10.1007/978-3-031-71167-1_14) (not read in full); [Sudheendra & Srivastava 2026](https://doi.org/10.48550/arXiv.2609.02438) (not read in full), valid/invalid only) |
| H1b: an abstract axis common to the forms | **negative** (v15: passes in one of the two directions in Qwen and Llama, in neither in Mistral; v16 confirmation: the primary test, on the "requisite" pair, failed in all three models, AUC 0.55 / 0.58 / 0.56. The secondary pairs, reversed and negation, passed in Qwen, 0.88 and 0.99, and Llama, 0.95 and 1.00, not in Mistral, 0.57 and 0.63; by the protocol only the requisite pair rules out word shortcuts) | | — |
| H2: the fingerprint is kept from one to three steps | **negative** | within depth 0.97–0.99 (1), 0.66–0.78 (2), 0.46–0.58 (3); transfer 1→3 ≈ 0.5 | known pattern: limits of latent multi-step reasoning ([Yang et al. 2024](https://doi.org/10.18653/v1/2024.acl-long.550); [Biran et al. 2024](https://doi.org/10.18653/v1/2024.emnlp-main.781)) |
| H3: the probe transfers when the order of the premises changes | **test passed; possibly lexical** (joint reading rule, see notes) | 0.76 / 0.72 / 0.70 | not claimed: the transfer cannot be attributed to logic. Context: behaviour is known to depend strongly on premise order, with accuracy drops above 30% in deductive tasks ([Chen et al. 2024](https://doi.org/10.48550/arXiv.2402.08939)) |
| H4: the signal emerges at the sentence that closes the chain | **protocol passed** | r = 0: 0.73–0.75; r = −1: ≈ 0.50 | new (not found) |
| Logical specificity of H4, beyond wording | **partial** (exploratory) | closing sentence = plain fact: 0.71 / 0.72 / 0.71, 95% CI 0.67–0.76; r = −1 ≈ 0.48–0.53, CIs include 0.5; closing sentence = rule: 0.85 / 0.81 / 0.83; closing sentence = link between groups: weaker, 0.59 / 0.56 / 0.62 (177 comparisons; the Llama interval, 0.48–0.63, includes 0.5) | — |
| Robustness to token length | **confirmed** (post-hoc control) | H0 0.81 / 0.78 / 0.84; H3 0.76 / 0.72 / 0.69 | — |

**Notes.**

- Recognising a syllogistic *form* is not the same as identifying each single syllogism uniquely (see §4).
- **Joint reading rule for H2 and H3** (`protocollo_v15B.json`, field `lettura_congiunta`, added before the run): a signature of indeterminacy that is preserved may be claimed only if H1b passes together with H2 or H3; if H2 or H3 passes without H1b, the signal may be lexical. H1b failed in v15 and again in v16, and H2 failed. H3 therefore shows that the probe transfers from forward to mixed premise order, **not** that a logical signature of indeterminacy is robust to order.
- **H0 against NO is weak when the premises are identical (post-hoc, 23 December).** The AUC of H0 compares texts from different premise sets. Comparing each undetermined text only with the determined text that has the same premises and order (144 pairs per answer, 36 families), the probe scores the undetermined text higher in 0.81 / 0.84 / 0.92 of pairs when the determined answer is YES, but only in 0.63 [0.57, 0.69] / 0.56 [0.51, 0.62] / 0.58 [0.53, 0.63] when it is NO (0.5 = chance; 95% bootstrap over families, uncorrected). The preregistered result is unchanged, but what it separates is mostly UNKNOWN from YES, as in §5a and §11. Script: [`v15_identical_premises.py`](../geometry_track/posthoc/v15_identical_premises.py).
- Transfer of the probe across orders does not imply that the geometries are identical.
- **H4 in the CPU audit.** The audit's stricter test with a frozen probe and separate families gives 0.92 / 0.88 / 0.85 at r = 0 (p = 0.0012 after Holm correction) but **does not pass its own criterion**. At r = −1 the score is *below* chance (0.42 / 0.41 / 0.43; 98.3% CI entirely below 0.48); the criterion required it to stay within 0.45–0.55. This test removes the position of the sentence and its type (fact, link or rule), but not its content, which the original analysis removes by centring across the texts that read the same sentence. The audit does not overturn the original result. The interpretation of H4 remains partly open.

## 8. Geometry and the model's answer (v16, exploratory)

- The probe score correlates with the model's own propensity to answer UNKNOWN, within each sentence type, where wording and correct answer are fixed: 0.66 [0.63, 0.69] / 0.29 [0.22, 0.34] / 0.14 [0.07, 0.22]. After removing the design factors from the propensity: 0.73 / 0.38 / 0.29 (all p = 0.001).
- In the "requisite" pair, the probe separates the texts the model answers UNKNOWN (AUC 0.86 / 0.68 / 0.60) better than the logically correct label (0.54 / 0.58 / 0.56).
- **Reading:** the "unknown" direction tracks, at least in part, what the model itself takes to be undetermined, especially in Qwen.
- **Novelty: known in general.** Probes are known to read the model's internal beliefs and to contain more than the output shows ([Orgad et al. 2025](https://proceedings.iclr.cc/paper_files/paper/2025/hash/a712d461e57201efe35d429a6f1731c1-Abstract-Conference.html); [Gekhman et al. 2025](https://doi.org/10.48550/arXiv.2503.15299) (not read in full)).

## 9. Causality (v17, preregistered)

- Pushing activations along the "unknown" direction at the v15 layer (last prompt token) changes the UNKNOWN log-odds in both directions in all three models (H6a and H6b passed).
  - Push +2: +3.04 / +0.69 / +1.75 on YES/NO texts.
  - Push −2: −3.33 / −0.82 / −2.07 on undetermined texts.
  - The largest of 59 random directions of the same length gave +0.38 / +0.13 / +0.18; p = 0.0167, the minimum possible.
- H6c failed: the effect is **not separated** from the YES/NO axis, because pushing from YES towards NO raises UNKNOWN as much.
- **Novelty: partly new.** Activation steering is a known tool ([Turner et al. 2023](https://doi.org/10.48550/arXiv.2308.10248) (not read in full); [Rimsky et al. 2024](https://doi.org/10.18653/v1/2024.acl-long.828) (not read in full); [Arditi et al. 2024](https://doi.org/10.48550/arXiv.2406.11717) (not read in full)), and steering abstention has been shown for unanswerable questions ([Lavi et al. 2026](https://doi.org/10.18653/v1/2026.eacl-long.29); [Lim et al. 2026](https://doi.org/10.48550/arXiv.2611.35741) (not read in full)). New here: logical deduction.

## 10. Separation from polarity (v18, exploratory, designed after seeing v17)

**Why exploratory.** The protocol was written after v17 and its post-hoc analysis. v18 uses the same 576 texts and 36 families, the same activations and the same 59 random directions as v17. The ±0.5 margin of H7c was chosen after seeing v17. The protocol file calls the experiment "confermativo"; that label is not kept here. Directions are cross-fitted between the two halves of the families, which limits circularity but does not replace new data.

The component of the "unknown" direction shared with YES−NO was removed. The push was then applied along the remainder, at the same length as the random directions.

| Model | Residual causal effect (push +2, YES/NO texts) |
|---|---|
| Qwen | **present**: +0.66 (random maximum +0.38) |
| Llama | not detected: −0.03 |
| Mistral | not detected: +0.00 |

- **Qwen** meets the criteria H7a–c, H7c narrowly: the YES/NO shift is +0.292, 98.33% CI [0.096, 0.489], against the ±0.5 margin. The interval excludes 0, so a shift along YES/NO remains.
- p = 0.0167 for H7a and H7b is the minimum possible with 59 random directions. These are isotropic; directions matched to the covariance of the activations would be a stricter control and were not run.
- **Llama and Mistral** fail H7a and H7b: no residual effect was detected beyond the random directions.
- The YES/NO shift differs by subgroup in Qwen: +0.04 on YES texts and +0.55 on NO texts. The interference with polarity is therefore not absent.
- This is a **candidate** in one model for a separable abstention component, not a demonstration of functional independence. It needs confirmation on new text families, with a protocol deposited before the run.
- **Novelty: partly new at most.** Separate, linearly decodable directions for solvability knowledge and its verbalisation, with steering of abstention, have been reported for mathematical problems ([Xiros et al. 2026](https://doi.org/10.48550/arXiv.2607.05013) (not read in full)). New here, as far as we found: syllogistic deduction and the removal of the YES/NO component.

## 11. Exploratory phenomena to develop (post-hoc; to be confirmed independently)

| Phenomenon | Result | Novelty |
|---|---|---|
| Alignment of the UNKNOWN direction with the YES/NO axis | cosine −0.72 to −0.96; pushing "unknown" moves YES towards both UNKNOWN and NO | new: the closest work compares abstention with *refusal* (cosine 0.25–0.68), not with an answer axis ([Lim et al. 2026](https://doi.org/10.48550/arXiv.2611.35741) (not read in full)); for refusal, different directions acting as one control knob have been reported ([Joad et al. 2026](https://doi.org/10.48550/arXiv.2602.02132) (not read in full)) |
| Geometric asymmetry of the unknown | unknown−YES vs unknown−NO: ratio 2.8–3.1 (Qwen), 4.0–4.2 (Llama), 5.4–6.2 (Mistral) | new; **metric:** norms of the *mean paired difference vectors* (unknown − YES, unknown − NO) at the v15 layer, not distances between individual texts; partly a consequence of how the direction is defined |
| The UNKNOWN propensity moves while the chosen answer stays the same | in pairs with the same chosen answer, the undetermined text has the higher UNKNOWN log-odds, log p(UNKNOWN) − log(p(YES) + p(NO)), in 64% (Qwen, p = 1.3e−5) and 68% (Mistral, p = 6.8e−7) of cases; Llama 55%, not distinguishable from chance (p = 0.26). **Measure:** the model's output probabilities (v15 block A, no intervention), not a geometric distance; the link to the internal state comes from §8, where the probe tracks this propensity | partly new: internal states containing more than the output is known ([Orgad et al. 2025](https://proceedings.iclr.cc/paper_files/paper/2025/hash/a712d461e57201efe35d429a6f1731c1-Abstract-Conference.html); [Gekhman et al. 2025](https://doi.org/10.48550/arXiv.2503.15299) (not read in full)) |
| Different calibration per model | dead zone, threshold and gain differ: median distance from threshold for YES/NO texts 9.1 / 0.7 / 2.5 pushes; gain 1.72 / 0.37 / 0.94 | new (not found) |
| Related: three-way probes (true / false / neither) | — | known for entities without a definite truth value ([Savcisens & Eliassi-Rad 2025](https://doi.org/10.48550/arXiv.2506.23921) (not read in full)); truth directions mediate inference ([Schouten et al. 2024](https://doi.org/10.48550/arXiv.2404.18865) (not read in full)) |

## 12. Audit and reproducibility

- CPU and GPU notebooks with protocols frozen before each run (SHA-256 checked by the notebook); every notebook was tested on CPU with stand-in models and with positive and negative controls.
- Complete activations saved; archives verified with SHA-256.
- Independent recomputation of the statistics; audits of versions v11–v18 (the v11.8, v11.9, v12.0 and v12.1 audit packages are in `geometry_track/`, each with its `verifica.py`).
- Last v15 audit: **194/198 statistics reproduced** within 0.002 (the other 4 are at chance level) and **72/72 vector hashes** matching.
- Critical review of the conclusions and a first targeted literature search.

## 13. Update of 23 December 2026: v19 pilot

Files: [`geometry_track/v19_ago/`](../geometry_track/v19_ago/) (protocol, texts and code) and [`run/ESITI.md`](../geometry_track/v19_ago/run/ESITI.md) (results, in Italian).

**Question.** In v15, v17 and v18 the "unknown" direction was almost opposite to YES−NO, with the unknown on the NO side (§11, post-hoc). v19 was designed to test on new texts whether that axis encodes *proven vs not proven*: it should swap with negation, and the unknown should stay on the "not proven" side whether the sentence is "X is P" or "X is not P".

**Preregistration.** Protocol, texts and code were committed (`257b591`) and tagged (`v19-protocollo`) before the pilot. This is the first run of the track for which that can be checked in the repository history.

**Pilot.** 8 families, 768 texts per model; only answers are read, no activations. A model is evaluable if its accuracy is at least 0.50 in each of six cells (YES, NO, UNKNOWN × affirmative, negated). With fewer than two evaluable models the main test does not start.

| Accuracy, structure S1 | Qwen3-8B | Llama-3.1-8B | Mistral-Nemo | Phi-4 | Qwen3-32B |
|---|---:|---:|---:|---:|---:|
| affirmative, YES | 0.969 | 1.000 | 1.000 | 1.000 | 1.000 |
| affirmative, NO | **0.375** | **0.281** | 0.625 | 1.000 | 0.813 |
| affirmative, UNKNOWN | **0.313** | 0.703 | **0.453** | **0.078** | **0.172** |
| negated, YES | 0.781 | **0.469** | 1.000 | 1.000 | 1.000 |
| negated, NO | **0.063** | 0.688 | **0.000** | 0.719 | 0.813 |
| negated, UNKNOWN | **0.141** | **0.281** | **0.000** | **0.078** | **0.000** |

- **Outcome:** 5 models of 5 are **not evaluable**, so the main test was not run and D0 and H1–H4 were not measured. The hypothesis is **untested: neither confirmed nor refuted**. "Not evaluable" is not a negative result about the axis.
- **Post-hoc, descriptive:** Phi-4 and Qwen3-32B pass every YES and NO cell and fail only on undetermined cases; Phi-4 mostly treats the unknown as false. Mistral answers YES to every negated sentence. In affirmative sentences the UNKNOWN log-odds are higher when the correct answer is UNKNOWN than in the matched determined text in 0.78–0.94 of comparisons (64 per model and structure, five models); in negated sentences the share is 0.44–0.84.
- **Post-hoc, against the prediction:** in Phi-4 and Qwen3-32B the answer to undetermined cases flips with negation, together with the false cases, instead of staying on NO. For "X is P" the most frequent answer is NO (112/128 and 79/128); for "X is not P" it is YES (119/128 and 124/128). This is the behaviour of a closed-world assumption ("not proven, therefore false"), a known concept. It concerns the answers of two models and says nothing about the activations, which were not read; the other three models do not allow this reading.
- **Consequence for §11:** the alignment and the asymmetry of the unknown direction remain exploratory. They have not been confirmed on new texts.
- **Limits:** 8 families, artificial English texts, one logical step, reasoning off for Qwen3. A revised design would need a new version; none is scheduled.
- **Novelty:** not assessed.

## Status of the scientific goals

| Goal | Status |
|---|---|
| Geometric representation of syllogistic forms | positive evidence |
| Geometric transformation during composition | observed, not specific |
| Unique individual signature | not demonstrated (small preregistered effect in v12.0, not confirmed in v12.1) |
| Stability under paraphrase | not demonstrated |
| Abstract geometry of indeterminacy | partial (the v12.0 axis transfers to new families in v12.1, but separates UNKNOWN from YES much more than from NO) |
| Moment of appearance of the logical information | protocol passed; specificity partial; absolute first instant not tested |
| Specific resonance | no statistically significant evidence |
| Mathematical law of composition | to be tested (separate line) |
| Reversibility of composition | to be tested |
| Causal modulation of the UNKNOWN propensity | verified |
| Causality independent of polarity | exploratory (candidate in Qwen only; not detected in Llama and Mistral) |
| Signature of indeterminacy preserved across premise orders | not demonstrated (H3 passed, H1b failed: possibly lexical) |
| YES/NO axis as "proven vs not proven" (v19) | not tested: no model evaluable in the pilot |
| Generalisation across models | partial |
| Novelty with respect to the literature | to be verified with a systematic review |

## Priorities

1. Geometric specificity of indeterminacy.
2. Geometric asymmetry UNKNOWN–NO (including distances between individual texts).
3. Dissociation between the propensity to answer UNKNOWN (output probabilities, tracked by the probe, §8) and the chosen answer.
4. Different geometric and functional calibration of the models.

Phase 5 of the v15 plan (constant answer) is excluded: after the v16 belief check and v17 it adds little.

## References

Full entries in [REFERENCES.bib](REFERENCES.bib). Keys of the entries cited here: `tafjord2021proofwriter`, `han2024folio`, `hewitt2019controltasks`, `marks2024geometry`, `sahoo2026probesformat`, `slobodkin2023curious`, `lavi2026unanswerability`, `manigrasso2024probing`, `sudheendra2026decodability`, `yang2024latentmultihop`, `biran2024hopping`, `chen2024premiseorder`, `orgad2025llmsknowmore`, `gekhman2025insideout`, `turner2023actadd`, `rimsky2024caa`, `arditi2024refusal`, `lim2026abstention`, `joad2026refusal`, `savcisens2025trilemma`, `schouten2024truthvalue`, `xiros2026solvability`. Bibliographic data were checked on 20 December 2026 against Crossref (published papers) and the arXiv API (preprints); `xiros2026solvability` was added on 22 December 2026 from its arXiv abstract page.
