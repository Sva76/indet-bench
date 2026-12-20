# Geometry track: scientific status (frozen 20 December 2026)

This is the official status of the IndetBench geometry track (v10–v18) on 20 December 2026, as approved by the owner. Data, notebooks, protocols and the post-hoc script are in [`geometry_track/`](../geometry_track/README.md).

**How to read it.**

- **Status** distinguishes *confirmed* results (preregistered rule passed), *negative* results (preregistered rule failed, or no evidence found) and *exploratory* observations (decided after seeing the data; to be confirmed independently).
- **Novelty** is one of *new* (not found in the works we searched), *partly new* (an extension of known results to a new setting) or *known*. It comes from a **targeted, non-systematic search**; a systematic review is still to be done, so a "new" label may fall.
- Sources marked **(not read in full)** were consulted only through their abstract or an automatic summary of the page. Read them in full before citing them for a specific claim.
- All post-hoc numbers below are recomputed by [`geometry_track/posthoc/posthoc_analyses.py`](../geometry_track/posthoc/posthoc_analyses.py) into `posthoc_results.json`.
- Models: Qwen3-8B, Llama-3.1-8B-Instruct, Mistral-Nemo-Instruct-2407. Numbers are given in this order.

## 1. Logical behaviour of the models

| Result | Status | Novelty |
|---|---|---|
| IndetBench three-answer tasks (YES / NO / UNKNOWN) on syllogistic chains, with determined and undetermined versions | method | partly new: three-valued logical datasets exist ([Tafjord et al. 2021](https://doi.org/10.18653/v1/2021.findings-acl.317); [Han et al. 2024](https://doi.org/10.18653/v1/2024.emnlp-main.1229)); the minimal-pair design with identical words is ours |
| Models rarely recognise missing information: in the v13 pilot only Qwen3-8B with reasoning on separated "C unknown" from "C false"; on v15 block A, without intervention, the share of UNKNOWN answers on undetermined texts is 2.1% / 70.5% / 26.4% (and 3.1% / 51.7% / 12.5% on determined texts) | confirmed (descriptive) | known in general |
| Conversion error: the models answer YES both to "Belonging to X requires being P" and to its converse (accuracy on the converse 0.10 / 0.12 / 0.04) (v16) | confirmed (descriptive) | known (classic error) |
| Internal state and final answer dissociate (see §11) | exploratory | partly new |

## 2. Geometric analysis methods

Layer-by-layer activations; vectors, norms, angles and projections; axes A and B with controls; logical component C and reference CTRL; metrics D (dominance) and K (compensation); permutations, bootstrap and corrections for multiple tests; lexical controls and isotropic and anisotropic placebos; separate construction and verification samples; design-faithful nulls (permutation of the slot→form schema across families); cross-fitted layer choice.

**Novelty: known methods** (probing with controls: [Hewitt & Liang 2019](https://doi.org/10.18653/v1/D19-1275); linear truth directions: [Marks & Tegmark 2024](https://arxiv.org/abs/2310.06824) (not read in full)). They are presented as tools.

## 3. Single syllogisms and composition *(earlier versions, from records; files not in this release)*

A quintet of syllogisms A–E in all 325 ordered sequences without repetition (5 + 20 + 60 + 120 + 120). The analyses covered pair-level changes, AB vs BA, different pairs, the 120 permutations of the quintet, the distance from the sum of the individual representations, higher-order interactions, position and number of syllogisms, and a logically irrelevant control.

- **Result:** composition changes the geometry a lot, but it does so in the control as well.
- **Status:** negative for specificity. It is **not shown** that the effect is specific to indeterminacy. The composition law is kept as a separate line of research until its logical specificity is shown.

## 4. Stability of the individual fingerprint *(from records)*

Substitution of names and properties, changes of wording and syntax, paraphrases, and retrieval of the original signature among different representations.

- **Result:** a unique and stable signature per syllogism is **not demonstrated**: recognisability 8.37% in v12.1, against 8.33% expected by chance.
- **Status:** negative.

## 5. Geometric resonance *(from records)*

Interaction between individual representations, isolated vs combined syllogisms, symmetric and antisymmetric components, and search for an order-invariant component.

- **Result:** in v11.8, **no statistically significant evidence** of a resonance specific to indeterminacy (p = 0.60). This does not show that the phenomenon is absent.
- **Status:** negative (no evidence).

## 6. Confounds identified and removed

| Version | Problem found | Outcome |
|---|---|---|
| v11 | superficial link between facts and rules | removed in later designs |
| v12 | confound with YES/NO polarity | removed in later designs |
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
| H1b: an abstract axis common to the forms | **negative** (v15 one direction only; v16 confirmation: primary test failed, AUC 0.55 / 0.58 / 0.56) | | — |
| H2: the fingerprint is kept from one to three steps | **negative** | within depth 0.97–0.99 (1), 0.66–0.78 (2), 0.46–0.58 (3); transfer 1→3 ≈ 0.5 | known pattern: limits of latent multi-step reasoning ([Yang et al. 2024](https://doi.org/10.18653/v1/2024.acl-long.550); [Biran et al. 2024](https://doi.org/10.18653/v1/2024.emnlp-main.781)) |
| H3: the probe transfers when the order of the premises changes | **confirmed** | 0.76 / 0.72 / 0.70 | new: behaviour is known to depend strongly on premise order, with accuracy drops above 30% in deductive tasks ([Chen et al. 2024](https://doi.org/10.48550/arXiv.2402.08939)); an internal signature robust to order was not found in the works searched |
| H4: the signal emerges at the sentence that closes the chain | **protocol passed** | r = 0: 0.73–0.75; r = −1: ≈ 0.50 | new (not found) |
| Logical specificity of H4, beyond wording | **partial** (exploratory) | closing sentence = plain fact: 0.71 / 0.72 / 0.71, 95% CI 0.67–0.76; r = −1 ≈ 0.48–0.53, CIs include 0.5; closing sentence = rule: 0.85 / 0.81 / 0.83 | — |
| Robustness to token length | **confirmed** (post-hoc control) | H0 0.81 / 0.78 / 0.84; H3 0.76 / 0.72 / 0.69 | — |

**Notes.**

- Recognising a syllogistic *form* is not the same as identifying each single syllogism uniquely (see §4).
- Transfer of the probe across orders does not imply that the geometries are identical.
- **H4 in the CPU audit.** The audit's stricter test with a frozen probe and separate families gives 0.92 / 0.88 / 0.85 at r = 0 (p = 0.0012 after Holm correction) but **does not pass its own criterion**. At r = −1 the score is *below* chance (0.42 / 0.41 / 0.43; 98.3% CI entirely below 0.48); the criterion required it to stay within 0.45–0.55. This test uses raw vectors and does not remove the content of the sentence being read, which the original analysis removes by centring across the texts that read the same sentence. The audit does not overturn the original result. The interpretation of H4 remains partly open.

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

## 10. Separation from polarity (v18, confirmatory, decided after v17)

The component of the "unknown" direction shared with YES−NO was removed. The push was then applied along the remainder, at the same length as the random directions.

| Model | Residual causal effect (push +2, YES/NO texts) |
|---|---|
| Qwen | **present**: +0.66 (random maximum +0.38) |
| Llama | not detected: −0.03 |
| Mistral | not detected: +0.00 |

- **Qwen** formally passes H7a–c. The ±0.5 margin of H7c was chosen after seeing v17.
- The YES/NO shift differs by subgroup in Qwen: +0.04 on YES texts and +0.55 on NO texts. The interference with polarity is therefore not absent.
- This is a **candidate** for a separable abstention component, not a demonstration of functional independence.
- **Novelty: new (not found).**

## 11. Exploratory phenomena to develop (post-hoc; to be confirmed independently)

| Phenomenon | Result | Novelty |
|---|---|---|
| Alignment of the UNKNOWN direction with the YES/NO axis | cosine −0.72 to −0.96; pushing "unknown" moves YES towards both UNKNOWN and NO | new: the closest work compares abstention with *refusal* (cosine 0.25–0.68), not with an answer axis ([Lim et al. 2026](https://doi.org/10.48550/arXiv.2611.35741) (not read in full)); for refusal, different directions acting as one control knob have been reported ([Joad et al. 2026](https://doi.org/10.48550/arXiv.2602.02132) (not read in full)) |
| Geometric asymmetry of the unknown | unknown−YES vs unknown−NO: ratio 2.8–3.1 (Qwen), 4.0–4.2 (Llama), 5.4–6.2 (Mistral) | new; **metric:** norms of the *mean paired difference vectors* (unknown − YES, unknown − NO) at the v15 layer, not distances between individual texts; partly a consequence of how the direction is defined |
| Internal state moves while the answer stays the same | in pairs with the same answer, the undetermined text is closer to UNKNOWN in 64% (Qwen, p = 1.3e−5) and 68% (Mistral, p = 6.8e−7) of cases; Llama 55%, not distinguishable from chance (p = 0.26) | partly new: internal states containing more than the output is known ([Orgad et al. 2025](https://proceedings.iclr.cc/paper_files/paper/2025/hash/a712d461e57201efe35d429a6f1731c1-Abstract-Conference.html); [Gekhman et al. 2025](https://doi.org/10.48550/arXiv.2503.15299) (not read in full)) |
| Different calibration per model | dead zone, threshold and gain differ: median distance from threshold for YES/NO texts 9.1 / 0.7 / 2.5 pushes; gain 1.72 / 0.37 / 0.94 | new (not found) |
| Related: three-way probes (true / false / neither) | — | known for entities without a definite truth value ([Savcisens & Eliassi-Rad 2025](https://doi.org/10.48550/arXiv.2506.23921) (not read in full)); truth directions mediate inference ([Schouten et al. 2024](https://doi.org/10.48550/arXiv.2404.18865) (not read in full)) |

## 12. Audit and reproducibility

- CPU and GPU notebooks with protocols frozen before each run (SHA-256 checked by the notebook); every notebook was tested on CPU with stand-in models and with positive and negative controls.
- Complete activations saved; archives verified with SHA-256.
- Independent recomputation of the statistics; audits of versions v11.5–v18.
- Last v15 audit: **194/198 statistics reproduced** within 0.002 (the other 4 are at chance level) and **72/72 vector hashes** matching.
- Critical review of the conclusions and a first targeted literature search.

## Status of the scientific goals

| Goal | Status |
|---|---|
| Geometric representation of syllogistic forms | positive evidence |
| Geometric transformation during composition | observed, not specific |
| Unique individual signature | not demonstrated |
| Stability under paraphrase | not demonstrated |
| Abstract geometry of indeterminacy | partial |
| Moment of appearance of the logical information | protocol passed; specificity partial; absolute first instant not tested |
| Specific resonance | no statistically significant evidence |
| Mathematical law of composition | to be tested (separate line) |
| Reversibility of composition | to be tested |
| Causal modulation of the UNKNOWN propensity | verified |
| Causality independent of polarity | partial (Qwen only, candidate) |
| Generalisation across models | partial |
| Novelty with respect to the literature | to be verified with a systematic review |

## Priorities

1. Geometric specificity of indeterminacy.
2. Geometric asymmetry UNKNOWN–NO (including distances between individual texts).
3. Dissociation between internal state and observable answer.
4. Different geometric and functional calibration of the models.

Phase 5 of the v15 plan (constant answer) is excluded: after the v16 belief check and v17 it adds little.

## References

Full entries in [REFERENCES.bib](REFERENCES.bib). Keys of the entries cited here: `tafjord2021proofwriter`, `han2024folio`, `hewitt2019controltasks`, `marks2024geometry`, `sahoo2026probesformat`, `slobodkin2023curious`, `lavi2026unanswerability`, `manigrasso2024probing`, `sudheendra2026decodability`, `yang2024latentmultihop`, `biran2024hopping`, `chen2024premiseorder`, `orgad2025llmsknowmore`, `gekhman2025insideout`, `turner2023actadd`, `rimsky2024caa`, `arditi2024refusal`, `lim2026abstention`, `joad2026refusal`, `savcisens2025trilemma`, `schouten2024truthvalue`. Bibliographic data were checked on 20 December 2026 against Crossref (published papers) and the arXiv API (preprints).
