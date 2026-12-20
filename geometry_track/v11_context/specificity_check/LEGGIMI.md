# IndetBench · Verifica della specificità nella v11 originale

19 dicembre 2026 · Qwen3-8B · Analisi retrospettiva dei dati esistenti

**Il pilota non consente una decisione sulla specificità di C ignota.** Nel confronto principale il filtro sulla risposta ammette 2 unità su 200. La costruzione dei testi consente di riconoscere la condizione con una regola superficiale. Questa regola è stata formulata dopo avere letto il generatore. Misura una caratteristica del disegno, senza stabilire il meccanismo usato dal modello.

## Quale ipotesi misura la v11

Nel notebook IndetBench_v11_Colab.ipynb la quinta condizione è CTRL. In V1 e CTRL, B è falsa e C è vera. In V3, B è falsa e C è ignota. Per tutte e tre la congiunzione deve dare NO. H2 è la differenza in gradi fra l’angolo V1–V3 e l’angolo V1–CTRL. La media comprende i 36 strati, escluso l’embedding. Si aggregano le forme entro storia e poi le storie. È un confronto della grandezza di due spostamenti angolari. Il test di classificazione diretta fra una risposta UNKNOWN e una risposta NO riguarda una domanda diversa.

Il programma originario prevede H1, H2 e H3 per tre modelli, con intervalli bootstrap corretti per nove test. Per interpretare la conferma richiede almeno 20 storie e il 60% delle unità previste. Qwen3-8B, Llama-3.1-8B-Instruct e Mistral-Nemo sono selezionabili nel codice. L'archivio di esplorazione verificato contiene Qwen3-8B.

## Risultati dell’audit

1. **Copertura.** Ho verificato i 226 hash della fase di esplorazione e ricalcolato H2 dai vettori del pilota reale del 17 dicembre. Il filtro richiede lunghezze e ultimo token di input uguali, NO completo con arresto EOS e identici ID di risposta. Si qualificano S006 e S019 nella sola forma contrapositiva. Fra le 800 domande isolate con NO atteso, il pilota ha registrato 23 NO, 744 UNKNOWN e 33 YES. Sulle 200 unità senza filtro di risposta H2 vale +0,6565° in media. È una misura descrittiva con uscite anche errate, quindi non risponde alla domanda primaria a NO fisso.
2. **Indizio testuale.** A partire dal testo si elencano i gruppi citati nei fatti sulla persona della domanda, comprese le appartenenze negate. Si conta quanti di questi gruppi sono nominati anche nelle regole. Uno significa C ignota, due C determinata. Il conteggio distingue le due condizioni in 4.000 testi su 4.000, generati con il seme originale. Per V3 e CTRL si hanno 800 confronti appaiati, 200 storie per quattro forme. Fra le due righe modificate rispetto a V1, in V3 una menziona un gruppo presente nelle regole, in CTRL nessuna. Le frequenze delle parole sono uguali ma il legame dei nomi con le regole cambia sistematicamente. La regola non deve valutare negazioni o concatenare implicazioni. Non è un risultato di accuratezza di Qwen. I 4.000 testi comprendono anche il piano generato su CPU.
3. **Esempio.** In S051, forma contrapositiva, la domanda riguarda Grace. Nelle regole figurano White e Gold. Per Grace, in V3 solo White ricorre anche nei fatti, in CTRL ricorrono sia White sia Gold. La risposta logica alla congiunzione è NO in entrambi i casi.
4. **Riuso delle storie.** Le 150 storie S051–S200 furono riservate rispetto alle prime 50. La v11.5 ne ha successivamente utilizzato una forma per storia. Per ogni storia i cinque corpi V1, V2, V3, V4, CTRL della forma selezionata coincidono esattamente con quelli del piano v11, 750 su 3.000. Le istruzioni e il formato di conversazione possono differire. Il confronto non implica che tutti i 3.000 testi siano già stati eseguiti o che vi sia stata contaminazione dell’addestramento del modello. Una conferma pianificata ora richiede di distinguere i dati già esaminati dalle nuove famiglie.
5. **Ordine nella v11.9.** Nelle dieci inversioni la media è 86,52° in T e 87,15° in L. T meno L ha media −0,63°, mediana −1,03°, 4 valori positivi e differenza assoluta media 4,43°. Il Wilcoxon convenzionale a due code restituisce 0,8457. Le dieci inversioni riusano le stesse cinque storie. Questo p non è calibrato per inferire un effetto sulla popolazione dei quintetti. Le medie vicine non provano equivalenza. Gli angoli medi prossimi a 90° non escludono una struttura in un sottospazio.

## Implicazioni

Tenere fissa la risposta corretta esclude una differenza nell’etichetta attesa della congiunzione. Restano possibili effetti della rilevanza delle premesse, dell’assetto dei nomi e delle probabilità interne delle risposte. Un esito positivo di H2, da solo, non isolerebbe l’indeterminatezza. Un esito non significativo, soprattutto con copertura insufficiente, non dimostrerebbe assenza.

Per una verifica indipendente a NO fisso conviene bilanciare anche la sovrapposizione fra gruppi dei fatti e delle regole. Le condizioni devono differire per le conseguenze logiche a parità di tali indizi. Il quesito sulla componente C ignota contro C falsa richiede esempi in cui B sia falsa in entrambi i casi. La differenza fra C ignota e C vera è il contrasto H2 originario. Usare nuove famiglie, indicare un solo contrasto primario e la regola di decisione fra modelli prima di raccogliere i dati. Dichiarare un effetto trascurabile richiede un margine di equivalenza motivato prima della prova.

## Riproduzione

Estrarre l’archivio e lanciare il comando seguente con Python 3.10 o successivo.

    python verifica.py

Lo script controlla l’integrità, ricalcola l’indizio dai testi, controlla il riuso e il filtro NO dalle risposte e ricostruisce il Wilcoxon descrittivo. Con NumPy e lo ZIP esterno del pilota si possono ricalcolare anche gli angoli dai vettori.

    python verifica.py IndetBench_v11-20261217T123435Z-1-001.zip

Il pacchetto contiene i testi necessari per la verifica, i dati derivati, il protocollo originale del pilota, le impronte delle fonti e la ricevuta della prova tecnica CPU. I vettori grezzi restano nell’archivio sorgente indicato sopra. Il collaudo eseguito oggi usa 68 prompt con pesi casuali e serve solo a verificare il software. Non sono state eseguite nuove inferenze con i modelli dello studio.
