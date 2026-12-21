# IndetBench A1 | Materiali sul comportamento

Questa è una proposta separata sulla congiunzione con B falsa. L'audit A1 riguarda le versioni da v10 a v11.9. La v14, analizzata separatamente, riguarda domande su C da sola e fornisce già un confronto comportamentale su tre modelli. Per verificare la specificità del segnale v14 conviene prima bilanciare la frequenza delle proprietà al termine dei percorsi e incrociare premessa e domanda. Non è necessario avviare questo notebook per leggere i risultati della v14.

Il piano A1 è incluso per il diverso obiettivo di studiare il comportamento sulla congiunzione. Il controllo CPU con risposte simulate è documentato senza attribuire risultati ai modelli reali. Con PILOTA_12 e Tutti e tre il notebook scarica i pesi e avvia 936 richieste. Seleziona SOLO_PIANO per limitarti alle verifiche locali. Per ricalcolare solo l'audit dei risultati precedenti invoca `python verifica.py` con Python 3.10 o successivo e pandas.
