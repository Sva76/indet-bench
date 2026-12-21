# IndetBench v14 | Riproduzione su CPU

Apri prima il rapporto. I dati leggeri della v14 e i file originali ricevuti sono in `fonti`. Il documento originario LEGGIMI è mantenuto per tracciabilità e include interpretazioni discusse nel rapporto.

## Senza scaricare i vettori

Dopo aver estratto l'archivio, nella cartella estratta usa Python 3.10 o successivo, NumPy e pandas. Nelle righe seguenti si assume un terminale Linux.

    python integrita.py
    python analisi.py fonti/IndetBench_v14_Geometria_20261219T133649Z_548edd82.zip
    python confronta.py fonti

Il secondo comando verifica tutti i testi, cerca l'indizio strutturale e ricalcola il comportamento. L'ultimo confronta il codice e il piano originali con i dati e i risultati del ricalcolo inclusi. Non esegue il notebook ricevuto.

## Con i vettori

Occorrono i 54 blocchi NPZ originali. Indica al posto di /percorso/vettori la cartella che contiene direttamente i blocchi. Il codice non richiede GPU né pesi dei modelli. Le tabelle vengono rigenerate nella cartella ricalcolo. Lavora su una copia estratta se vuoi confrontare le uscite con il manifest originale.

    export OPENBLAS_NUM_THREADS=2
    python analisi.py fonti/IndetBench_v14_Geometria_20261219T133649Z_548edd82.zip /percorso/vettori
    python nullo.py fonti/IndetBench_v14_Geometria_20261219T133649Z_548edd82.zip /percorso/vettori
    python confronta.py fonti

La seconda riga Python richiede g++ con OpenMP. Compila un calcolo locale delle AUC in una cartella temporanea. Usa 1.000 scambi appaiati col seme 1 del notebook e 1.000 scambi a blocchi di famiglia con seme 20261219. La stessa trasformazione delle etichette è applicata a tutti gli strati in ogni estrazione. Il massimo esclude lo strato 0. Le medie e le varianze interne alle classi sono ricalcolate dopo gli scambi. Il motore a doppia precisione è una reimplementazione indipendente con varianza normalizzata per numerosità. Il comune fattore di scala non influisce sull'ordinamento dei punteggi. I test confrontano ogni AUC osservata e una selezione delle permutazioni con una seconda implementazione NumPy. Non è richiesta l'identità binaria delle singole repliche Monte Carlo.

## Tabelle

- `riassunto.csv` riassume i contrasti, le AUC a strato selezionato e il bootstrap del protocollo. Le colonne con prefisso asse_UF riutilizzano la stessa sonda su altri confronti. In `famiglie_*` la scelta pari e dispari segue il numero di famiglia scritto sul piano.
- `due_meta_*` contiene una sensibilità con selezione e addestramento indipendenti dalla metà valutata. `permutazioni.csv` e `nulli_*` contengono le distribuzioni del massimo. Le colonne dei file `strati_*` rappresentano risultati prima della selezione dello strato.
- `indizio_per_testo.csv` restituisce le due proprietà raggiunte da ogni soggetto, la loro frequenza nelle regole finali e il risultato della regola alternativa.
- `comportamento_appaiato.csv` riassume i 432 testi principali. `entrambe_valide` richiede due etichette riconosciute dal lettore originale. `tutte_quattro` conta famiglie con quattro coppie corrette. `lograpporto_U_su_F` conta le coppie in cui log(p_UNKNOWN/p_NO) sul primo token di F1 è più alto nel caso ignoto. Le colonne con tre stati includono anche C vera.
- `riscontro_secondarie.csv` misura gli scarti dal registro originale. In R3 per Llama è disponibile una sola famiglia completa, quindi nessuna AUC. Le curve descrittive sono in `secondarie_*`.

Gli hash in SHA256.json coprono gli altri file del kit. Il manifest interno allo ZIP originale include anche le impronte dei 54 blocchi esterni. Nessun dato di prova sintetico entra nei risultati.
