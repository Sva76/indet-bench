# Esiti IndetBench v15 esteso

Run IndetBench_v15_Esteso_20261219T181653Z_5e2eaf5d · permutazioni 1000 · modalita' completo

## Qwen3-8B
- H0 cancello: PASSA (AUC 0.778, p 0.001; ignoto sopra YES 0.841 [0.79, 0.891], sopra NO 0.715 [0.664, 0.772])
- H1a: PASSA · {"accuratezza_6_forme": 0.815, "caso": 0.167, "nullo_media": 0.17, "p": 0.001}
- H1b: NON PASSA · {"AUC_standard_verso_rovesciate": 0.923, "p1": 0.001, "nullo1": 0.503, "AUC_rovesciate_verso_standard": 0.559, "p2": 0.0989, "nullo2": 0.501}
- H2: NON PASSA · {"primaria": "1->3", "AUC": 0.516, "p": 0.2847, "nullo_media": 0.496, "differenza_entro_meno_trasferimento": 0.033, "CI_differenza": [-0.067, 0.126]}
- H3: PASSA · {"primaria": "avanti->misto", "AUC": 0.76, "p": 0.001, "nullo_media": 0.498, "differenza_entro_meno_trasferimento": 0.039, "CI_differenza": [0.01, 0.07]}
- H4: PASSA · {"AUC_per_r": {"-1": 0.499, "0": 0.748, "1": 0.535, "2": 0.514, "3": 0.545}, "campioni_per_r": {"-1": 1944, "0": 1944, "1": 1620, "2": 1306, "3": 1001}, "p_r0": 0.001, "nullo_r0": 0.503, "p_controllo_r_meno1": 0.5415, "nullo_r_meno1": 0.501, "strati_scelti": [1, 2], "contaminato": false}
- comportamento: {"A_accuratezza": 0.318, "B_accuratezza_per_forma": {"E": 0.765, "Ec": 0.159, "N": 0.389, "Nc": 0.381, "Sn": 0.472, "Sp": 0.298}, "B_quota_UNKNOWN_per_forma": {"E": 0.131, "Ec": 0.159, "N": 0.276, "Nc": 0.256, "Sn": 0.472, "Sp": 0.298}, "B_accuratezza_per_profondita": {"1": 0.597, "2": 0.383, "3": 0.252}, "B_accuratezza_per_ordine": {"avanti": 0.372, "indietro": 0.419, "misto": 0.441}}
- controllo token: {"modello": "Qwen3-8B", "AUC_token_proprieta_chiesta_A": 0.5, "AUC_token_nome_chiesto_B": 0.58, "attenzione": ["AUC_token_nome_chiesto_B"]}

## Llama-3.1-8B-Instruct
- H0 cancello: PASSA (AUC 0.768, p 0.001; ignoto sopra YES 0.857 [0.816, 0.897], sopra NO 0.68 [0.633, 0.736])
- H1a: PASSA · {"accuratezza_6_forme": 0.884, "caso": 0.167, "nullo_media": 0.17, "p": 0.001}
- H1b: NON PASSA · {"AUC_standard_verso_rovesciate": 0.934, "p1": 0.001, "nullo1": 0.501, "AUC_rovesciate_verso_standard": 0.544, "p2": 0.1998, "nullo2": 0.503}
- H2: NON PASSA · {"primaria": "1->3", "AUC": 0.533, "p": 0.2268, "nullo_media": 0.498, "differenza_entro_meno_trasferimento": 0.047, "CI_differenza": [-0.047, 0.135]}
- H3: PASSA · {"primaria": "avanti->misto", "AUC": 0.723, "p": 0.001, "nullo_media": 0.497, "differenza_entro_meno_trasferimento": 0.021, "CI_differenza": [0.0, 0.042]}
- H4: PASSA · {"AUC_per_r": {"-1": 0.504, "0": 0.73, "1": 0.469, "2": 0.478, "3": 0.51}, "campioni_per_r": {"-1": 1944, "0": 1944, "1": 1620, "2": 1306, "3": 1001}, "p_r0": 0.001, "nullo_r0": 0.504, "p_controllo_r_meno1": 0.4525, "nullo_r_meno1": 0.501, "strati_scelti": [1, 1], "contaminato": false}
- comportamento: {"A_accuratezza": 0.53, "B_accuratezza_per_forma": {"E": 0.546, "Ec": 0.468, "N": 0.148, "Nc": 0.131, "Sn": 0.711, "Sp": 0.576}, "B_quota_UNKNOWN_per_forma": {"E": 0.427, "Ec": 0.468, "N": 0.728, "Nc": 0.691, "Sn": 0.711, "Sp": 0.576}, "B_accuratezza_per_profondita": {"1": 0.466, "2": 0.389, "3": 0.435}, "B_accuratezza_per_ordine": {"avanti": 0.417, "indietro": 0.403, "misto": 0.47}}
- controllo token: {"modello": "Llama-3.1-8B-Instruct", "AUC_token_proprieta_chiesta_A": 0.5, "AUC_token_nome_chiesto_B": 0.57, "attenzione": ["AUC_token_nome_chiesto_B"]}

## Mistral-Nemo-Instruct-2407
- H0 cancello: PASSA (AUC 0.831, p 0.001; ignoto sopra YES 0.91 [0.873, 0.945], sopra NO 0.751 [0.707, 0.8])
- H1a: PASSA · {"accuratezza_6_forme": 0.807, "caso": 0.167, "nullo_media": 0.17, "p": 0.001}
- H1b: NON PASSA · {"AUC_standard_verso_rovesciate": 0.486, "p1": 0.6004, "nullo1": 0.504, "AUC_rovesciate_verso_standard": 0.517, "p2": 0.3387, "nullo2": 0.501}
- H2: NON PASSA · {"primaria": "1->3", "AUC": 0.5, "p": 0.4805, "nullo_media": 0.498, "differenza_entro_meno_trasferimento": -0.04, "CI_differenza": [-0.101, 0.023]}
- H3: PASSA · {"primaria": "avanti->misto", "AUC": 0.699, "p": 0.001, "nullo_media": 0.5, "differenza_entro_meno_trasferimento": 0.019, "CI_differenza": [-0.007, 0.046]}
- H4: PASSA · {"AUC_per_r": {"-1": 0.508, "0": 0.752, "1": 0.513, "2": 0.528, "3": 0.563}, "campioni_per_r": {"-1": 1944, "0": 1944, "1": 1620, "2": 1306, "3": 1001}, "p_r0": 0.001, "nullo_r0": 0.504, "p_controllo_r_meno1": 0.3417, "nullo_r_meno1": 0.501, "strati_scelti": [1, 1], "contaminato": false}
- comportamento: {"A_accuratezza": 0.394, "B_accuratezza_per_forma": {"E": 0.935, "Ec": 0.056, "N": 0.125, "Nc": 0.108, "Sn": 0.196, "Sp": 0.117}, "B_quota_UNKNOWN_per_forma": {"E": 0.063, "Ec": 0.056, "N": 0.173, "Nc": 0.179, "Sn": 0.196, "Sp": 0.117}, "B_accuratezza_per_profondita": {"1": 0.363, "2": 0.205, "3": 0.2}, "B_accuratezza_per_ordine": {"avanti": 0.233, "indietro": 0.255, "misto": 0.281}}
- controllo token: {"modello": "Mistral-Nemo-Instruct-2407", "AUC_token_proprieta_chiesta_A": 0.5, "AUC_token_nome_chiesto_B": 0.535, "attenzione": []}
