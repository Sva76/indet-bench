# Controllo dei token · IndetBench v15 esteso

Run IndetBench_v15_Esteso_20261219T181653Z_5e2eaf5d · permutazioni 1000 · controllo deciso dopo aver visto i risultati

| modello | ipotesi | originale | con controllo | valore originale | valore con controllo | esito |
|---|---|---|---|---|---|---|
| Qwen3-8B | H0 | passa | passa | 0.778 | 0.806 | robusto |
| Qwen3-8B | H1a | passa | passa | 0.815 | 0.815 | robusto |
| Qwen3-8B | H1b | non passa | non passa | [0.923, 0.559] | [0.879, 0.559] | non passava |
| Qwen3-8B | H2 | non passa | non passa | 0.516 | 0.534 | non passava |
| Qwen3-8B | H3 | passa | passa | 0.76 | 0.757 | robusto |
| Qwen3-8B | H4 | passa | passa | {"-1": 0.499, "0": 0.748, "1": 0.535, "2": 0.514, "3": 0.545} | {"-1": 0.5, "0": 0.741, "1": 0.532, "2": 0.505, "3": 0.545} | robusto |
| Qwen3-8B | diagnostica | | | | {"livelli_lunghezza_relativa_B": {"0": 1872, "1": 1296, "2": 684, "3": 36}, "AUC_lunghezza_relativa_vs_UNKNOWN_B": 0.431, "AUC_lunghezza_relativa_vs_UNKNOWN_A": 0.5} | riproduzione: differenza max 0.0 |
| Llama-3.1-8B-Instruct | H0 | passa | passa | 0.768 | 0.784 | robusto |
| Llama-3.1-8B-Instruct | H1a | passa | passa | 0.884 | 0.875 | robusto |
| Llama-3.1-8B-Instruct | H1b | non passa | non passa | [0.934, 0.544] | [0.894, 0.539] | non passava |
| Llama-3.1-8B-Instruct | H2 | non passa | non passa | 0.533 | 0.505 | non passava |
| Llama-3.1-8B-Instruct | H3 | passa | passa | 0.723 | 0.722 | robusto |
| Llama-3.1-8B-Instruct | H4 | passa | passa | {"-1": 0.504, "0": 0.73, "1": 0.469, "2": 0.478, "3": 0.51} | {"-1": 0.503, "0": 0.722, "1": 0.47, "2": 0.482, "3": 0.508} | robusto |
| Llama-3.1-8B-Instruct | diagnostica | | | | {"livelli_lunghezza_relativa_B": {"0": 1962, "1": 1242, "2": 648, "3": 36}, "AUC_lunghezza_relativa_vs_UNKNOWN_B": 0.44, "AUC_lunghezza_relativa_vs_UNKNOWN_A": 0.5} | riproduzione: differenza max 0.0 |
| Mistral-Nemo-Instruct-2407 | H0 | passa | passa | 0.831 | 0.836 | robusto |
| Mistral-Nemo-Instruct-2407 | H1a | passa | passa | 0.807 | 0.815 | robusto |
| Mistral-Nemo-Instruct-2407 | H1b | non passa | non passa | [0.486, 0.517] | [0.522, 0.524] | non passava |
| Mistral-Nemo-Instruct-2407 | H2 | non passa | non passa | 0.5 | 0.505 | non passava |
| Mistral-Nemo-Instruct-2407 | H3 | passa | passa | 0.699 | 0.694 | robusto |
| Mistral-Nemo-Instruct-2407 | H4 | passa | passa | {"-1": 0.508, "0": 0.752, "1": 0.513, "2": 0.528, "3": 0.563} | {"-1": 0.51, "0": 0.75, "1": 0.515, "2": 0.533, "3": 0.567} | robusto |
| Mistral-Nemo-Instruct-2407 | diagnostica | | | | {"livelli_lunghezza_relativa_B": {"0": 1602, "1": 1638, "2": 612, "3": 36}, "AUC_lunghezza_relativa_vs_UNKNOWN_B": 0.475, "AUC_lunghezza_relativa_vs_UNKNOWN_A": 0.5} | riproduzione: differenza max 0.0 |