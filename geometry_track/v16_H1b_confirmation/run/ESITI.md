# Esiti IndetBench v16 (conferma H1b)

Run IndetBench_v16_ConfermaH1b_20261219T212438Z_b19deb4b · permutazioni 1000 · modalita' completo

## Qwen3-8B
- primaria: NON PASSA · AUC 0.852 [0.799, 0.897], p 0.001 (nullo 0.504); entro forme standard 0.995 (p 0.001)
- coppia rovesciata: AUC 0.879 [0.815, 0.935], p 0.001, passa
- coppia negazione: AUC 0.991 [0.974, 0.999], p 0.001, passa
- coppia requisito: AUC 0.545 [0.421, 0.669], p 0.2338, non passa
- comportamento: {"accuratezza_per_tipo_di_regola": {"E": 0.978, "Ec": 0.111, "N": 0.855, "Nc": 0.787, "NotEvery": 0.778, "NotOne": 0.778, "ReqGP": 0.88, "ReqPG": 0.102, "Sn": 0.883, "Sp": 0.608}, "quota_UNKNOWN_per_tipo_di_regola": {"E": 0.015, "Ec": 0.111, "N": 0.127, "Nc": 0.213, "NotEvery": 0.778, "NotOne": 0.204, "ReqGP": 0.102, "ReqPG": 0.102, "Sn": 0.883, "Sp": 0.608}}
- AUC lunghezza in token (tolta): 0.462

## Llama-3.1-8B-Instruct
- primaria: NON PASSA · AUC 0.892 [0.86, 0.921], p 0.001 (nullo 0.505); entro forme standard 0.998 (p 0.001)
- coppia rovesciata: AUC 0.953 [0.916, 0.983], p 0.001, passa
- coppia negazione: AUC 0.996 [0.99, 1.0], p 0.001, passa
- coppia requisito: AUC 0.577 [0.466, 0.671], p 0.1499, non passa
- comportamento: {"accuratezza_per_tipo_di_regola": {"E": 0.954, "Ec": 0.056, "N": 0.389, "Nc": 0.435, "NotEvery": 0.667, "NotOne": 0.343, "ReqGP": 0.843, "ReqPG": 0.12, "Sn": 0.747, "Sp": 0.451}, "quota_UNKNOWN_per_tipo_di_regola": {"E": 0.046, "Ec": 0.056, "N": 0.608, "Nc": 0.519, "NotEvery": 0.667, "NotOne": 0.611, "ReqGP": 0.13, "ReqPG": 0.12, "Sn": 0.747, "Sp": 0.451}}
- AUC lunghezza in token (tolta): 0.462

## Mistral-Nemo-Instruct-2407
- primaria: NON PASSA · AUC 0.588 [0.433, 0.74], p 0.1039 (nullo 0.502); entro forme standard 0.991 (p 0.001)
- coppia rovesciata: AUC 0.572 [0.416, 0.719], p 0.1489, non passa
- coppia negazione: AUC 0.632 [0.46, 0.782], p 0.021, non passa
- coppia requisito: AUC 0.557 [0.407, 0.698], p 0.2028, non passa
- comportamento: {"accuratezza_per_tipo_di_regola": {"E": 0.963, "Ec": 0.037, "N": 0.552, "Nc": 0.37, "NotEvery": 0.907, "NotOne": 0.361, "ReqGP": 0.917, "ReqPG": 0.037, "Sn": 0.836, "Sp": 0.451}, "quota_UNKNOWN_per_tipo_di_regola": {"E": 0.022, "Ec": 0.037, "N": 0.444, "Nc": 0.583, "NotEvery": 0.907, "NotOne": 0.63, "ReqGP": 0.074, "ReqPG": 0.037, "Sn": 0.836, "Sp": 0.451}}
- AUC lunghezza in token (tolta): 0.464
