# IndetBench v15 — Audit CPU attivazioni

Nessuna nuova inferenza. Tutti gli hash NPZ dei modelli analizzati coincidono col manifest.

Replica dei soli valori osservati: differenze numeriche CPU/GPU, tie e layer a pari merito possono incidere. Non sono stati ricalcolati i p-value della permutazione originale.
I test H4 qui sotto sono nuovi, ma post-hoc sullo stesso dataset; non costituiscono una conferma su dati nuovi.

| Modello | AUC r−1 | AUC r=0 | Δ AUC | p Holm r0 | p Holm Δ | equivalenza r−1 | criterio audit H4 |
|---|---:|---:|---:|---:|---:|---|---|
| Qwen3-8B | 0.4242 | 0.9222 | 0.4980 | 0.0012 | 0.0012 | non stabilita | non superato |
| Llama-3.1-8B-Instruct | 0.4088 | 0.8837 | 0.4750 | 0.0012 | 0.0012 | non stabilita | non superato |
| Mistral-Nemo-Instruct-2407 | 0.4322 | 0.8461 | 0.4139 | 0.0012 | 0.0012 | non stabilita | non superato |

Il criterio richiede anche equivalenza operativa a r−1 (IC 98,33% entro 0,45–0,55). Il suo mancato superamento non prova assenza di struttura.
Anche un eventuale esito positivo non dimostra l'istante di prima comparsa assoluta: sono verificati r=−1 e r=0, non tutti i prefissi precedenti.
Per le metriche originali, i valori osservati e gli scarti sono in confronto_replica CSV. La soglia di scarto 0,002 è diagnostica, non test statistico.
Sono separati i controlli descrittivi per tipo di frase, ordine e profondità. La curva r−1…+3 usa un unico insieme di ID.
Il risultato è limitato alla costruzione v15, non dimostra specificità semantica o una firma univoca.
