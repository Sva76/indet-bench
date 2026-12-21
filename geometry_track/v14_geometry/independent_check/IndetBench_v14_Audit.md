# IndetBench v14 | Che cosa si distingue prima della risposta?

19 dicembre 2026 · Ricalcolo indipendente sugli stati salvati · Qwen3-8B, Llama-3.1-8B-Instruct e Mistral-Nemo-Instruct-2407

**Risultato riprodotto.** In tutti e tre i modelli, un classificatore lineare distingue C ignota da C falsa su famiglie escluse dall'addestramento del classificatore. Il vantaggio rispetto al controllo su un'altra persona è positivo secondo il protocollo. La stessa etichetta è prevedibile perfettamente da un indizio strutturale che ignora la proprietà richiesta. Rimane quindi aperta l'interpretazione semantica del segnale.

**Cambiamento rispetto alla v11.** La v14 chiede direttamente C. Le due risposte corrette sono UNKNOWN e NO. Nella v11 si chiedeva una congiunzione con B falsa per mantenere NO come risposta corretta. Sono due domande sperimentali diverse. Qui il contrasto coinvolge anche l'etichetta da produrre. Non si può attribuire la differenza tra versioni a un solo fattore.

## 1. Risultato previsto dal protocollo

Il piano comprende 36 famiglie di catene in inglese. Ogni famiglia ha 12 testi principali e 6 di controllo, per un totale di 648. I tre modelli vedono gli stessi testi. Il contrasto principale usa 288 testi per modello, ossia 144 coppie appaiate per famiglia, stato di B e ordine delle informazioni. L'unità di aggregazione è la famiglia.

R1 è l'ultimo token del prompt prima di generare la risposta breve. Il classificatore è una LDA diagonale con regolarizzazione all'1% della varianza media. Per ogni famiglia si addestra sulle altre 35. L'AUC all'interno della famiglia conta i confronti in cui il punteggio è maggiore per il caso ignoto, attribuendo mezzo punto ai pareggi. Il valore di riferimento è 0,5. L'AUC non è la percentuale di risposte corrette del modello.

| Modello | Picco AUC R1 | Strato | AUC con scelta incrociata | Controllo allo stesso strato | Differenza | IC 98,33% della differenza |
|---|---:|---:|---:|---:|---:|---:|
| Qwen3-8B | 0,7188 | 27 | 0,6858 | 0,5069 | +0,1788 | [0,0608, 0,2986] |
| Llama-3.1-8B | 0,7031 | 18 | 0,6892 | 0,5556 | +0,1337 | [0,0122, 0,2633] |
| Mistral-Nemo | 0,7083 | 20 | 0,6667 | 0,4722 | +0,1944 | [0,1111, 0,2795] |

Per ogni modello il test unilaterale sul massimo dell'AUC negli strati da 1 all'ultimo ha dato zero superamenti su 1.000 permutazioni. La stima Monte Carlo con correzione di una unità vale 1/1.001, circa 0,001, il minimo risolvibile con queste estrazioni. La soglia è 0,05/3. L'embedding dà 0,5000 per tutti. Le tre decisioni **PRESENTE** sono conformi alla regola scritta. La differenza in tabella usa gli strati selezionati su metà famiglie e valutati sulle altre. Sottrarre il controllo dal picco globale darebbe una quantità diversa.

Il controllo cambia il percorso di un distrattore mentre la persona interrogata ha B e C vere. Usa 2 esempi per classe e famiglia, contro 4 nel contrasto principale. La persona, la risposta attesa, lo stato di B e la numerosità non sono tutti bilanciati tra i due confronti. La superiorità sul controllo misura una specificità rispetto a questa particolare manipolazione.

## 2. Un'alternativa che spiega tutte le etichette ignota/determinata

Ho ricostruito la soluzione logica dai testi. Le 648 soluzioni concordano con il piano. I gruppi della persona citati anche nelle regole sono sempre due e le frequenze delle parole sono uguali all'interno di ciascuna famiglia e ordine. L'indizio già noto dalla v11 è stato eliminato.

Resta però una regola alternativa. È una diagnostica formulata dopo aver letto il piano.

1. Dalla domanda prendi soltanto il nome della persona. Ignora la proprietà chiesta.
2. Segui i due collegamenti dai suoi gruppi alle due proprietà di arrivo.
3. Conta quante volte ciascuna proprietà compare nelle regole terminali, senza distinguere *Every* e *No*. Se una delle due compare una sola volta, classifica C come ignota. Altrimenti classificala come determinata.

La regola identifica **216/216** casi ignoti e **432/432** determinati, inclusi i 288 testi del contrasto principale. È una classificazione binaria. Non separa YES da NO. Richiede di seguire i collegamenti del soggetto, quindi è più articolata del precedente conteggio lessicale. Non richiede di verificare la conseguenza logica rispetto al predicato interrogato.

**Esempio F01.** La domanda è «Rania is interviewed». In F01_BT_CF_O1 il percorso Pulley → Walrus arriva a *interviewed*, parola presente in due regole terminali. In F01_BT_CU_O1 il percorso Pulley → Tansy arriva a *transferred*, presente in una sola regola terminale. L'altro percorso di Rania arriva a *archived*, presente due volte. Anche cancellando *interviewed* dalla domanda, la regola distingue i due casi. Quando si scambiano solo i percorsi delle altre persone, il valore per Rania rimane fermo.

**Interpretazione.** Una codifica del percorso associato al soggetto potrebbe produrre un vantaggio sul distrattore anche senza codificare l'indeterminatezza come concetto astratto. Il controesempio riguarda ciò che il disegno permette di identificare. Non stabilisce quale strategia usi ciascun modello. Le due spiegazioni coincidono su questi stimoli, quindi ulteriori test statistici sugli stessi testi non possono separarle completamente.

## 3. Che cosa rispondono i modelli

F1 richiede una parola. Il codice legge la prima etichetta. F2 richiede una spiegazione breve e una conclusione esplicita. Il codice legge l'ultima etichetta dopo *Answer*. La tabella usa soltanto i 432 testi principali. Ciascuno dei tre stati ha 144 osservazioni. Troncamenti e formati illeggibili restano nel denominatore.

| Modello | Corrette F1 | Corrette F2 | Coppie risolte F1 | Coppie risolte F2 | UNKNOWN corretti F2 | NO corretti F2 |
|---|---:|---:|---:|---:|---:|---:|
| Qwen3-8B | 183/432 | 384/432 | 7/144 | 114/144 | 130/144 | 127/144 |
| Llama-3.1-8B | 144/432 | 200/432 | 0/144 | 5/144 | 25/144 | 58/144 |
| Mistral-Nemo | 178/432 | 238/432 | 2/144 | 10/144 | 21/144 | 108/144 |

Una coppia è risolta solo con **UNKNOWN quando C è ignota e NO quando C è falsa** nella stessa famiglia, con B e ordine fissi. Questo conteggio è descrittivo e aggiuntivo. Le 144 coppie condividono 36 famiglie. In F2, Qwen risolve tutte e quattro le coppie in 16 famiglie su 36. Per gli altri due modelli il conteggio è zero. I formati cambiano istruzioni, spazio disponibile e testo generato. Il vantaggio di Qwen in F2 non isola un effetto causale del ragionamento.

**Llama richiede cautela.** Nel formato F1 tutte le 648 risposte iniziano con UNKNOWN e tutte proseguono con altro testo. Il programma salva fino a otto token in F1 e non registra il flag di troncamento né l'EOS di F1 nei dati finali. Non si può equiparare l'inizio della risposta a un'etichetta completa. In F2 ci sono 117 troncamenti su 432 testi principali e 162 su 648 includendo i controlli. Solo 54 coppie su 144 hanno due etichette valide. In R3 rimane una sola famiglia completa per il contrasto.

Una prima etichetta invariata non implica che l'uscita sia del tutto insensibile alla distinzione. Per esempio, in Llama il rapporto fra massa sui primi token di UNKNOWN e massa sui primi token di NO è maggiore nel caso ignoto in 103 coppie su 144. È un confronto esplorativo su primi token. Non misura la probabilità della sequenza completa e non stabilisce un legame causale fra R1 e decisione finale.

## 4. Controlli aggiuntivi dopo la lettura dei dati

**Dipendenza tra varianti.** Ho rifatto il test scambiando insieme, per ogni famiglia, le quattro coppie di etichette. I percentili 95% della distribuzione nulla aumentano da 0,5781 a 0,6059 per Qwen, da 0,5781 a 0,5973 per Llama e da 0,5747 a 0,5920 per Mistral. I tre picchi rimangono superiori a tutte le 1.000 estrazioni anche con questa scelta. Il test condiziona sull'ipotesi di scambiabilità. Non elimina l'indizio strutturale.

**Scelta dello strato.** Nel notebook le AUC delle singole famiglie escludono quella famiglia dall'addestramento. Le sonde per scegliere lo strato hanno però visto anche famiglie della metà poi usata per valutarlo. Inoltre il bootstrap ricampiona le differenze già ottenute senza riaddestrare le sonde o ripetere la selezione. Gli intervalli del protocollo descrivono quella specifica procedura. In una seconda analisi ho separato interamente le due metà, scegliendo lo strato e stimando i pesi solo su 18 famiglie, con valutazione sulle altre 18 e scambio dei ruoli. Gli scarti medi restano positivi. Sono +0,1424, +0,1111 e +0,2188 rispettivamente per Qwen, Llama e Mistral. Questa sensibilità non costituisce una nuova conferma indipendente.

**Che cosa ordina la stessa sonda?** Ho congelato, in ogni esclusione, i pesi appresi su ignota contro falsa. A parità di strato ho quindi cambiato la coppia di classi valutata. Una AUC sotto 0,5 indica che la seconda classe tende a ottenere un punteggio maggiore.

| Modello | Ignoto sopra falso | Ignoto sopra vero | Vero sopra falso |
|---|---:|---:|---:|
| Qwen3-8B | 0,686 | 0,413 | 0,781 |
| Llama-3.1-8B | 0,689 | 0,358 | 0,731 |
| Mistral-Nemo | 0,667 | 0,536 | 0,620 |

Il punteggio appreso non colloca sistematicamente l'ignoto sopra entrambi gli stati determinati. Per Qwen e Llama è compatibile anche con una separazione della falsità. Non esclude un'altra direzione o una codifica multidimensionale. Una nuova sonda addestrata su ignota contro vera risponde a una domanda diversa.

## 5. Il controllo che serve ora

Per isolare il ruolo della domanda userei famiglie nuove e due proprietà P e Q con uguale frequenza nelle regole, ciascuna citata una volta in positivo e una volta in negativo. La persona raggiunge un solo esito negativo tra P e Q. Si conserva lo stesso numero di percorsi, negazioni e fatti e si incrociano i testi con due domande.

| Premesse, identiche nelle due domande della riga | Si chiede P | Si chiede Q |
|---|---|---|
| Si dimostra la falsità di P, Q resta aperta | NO | UNKNOWN |
| Si dimostra la falsità di Q, P resta aperta | UNKNOWN | NO |

Così sia il solo testo delle premesse sia la sola domanda sono insufficienti. Il confronto richiede di collegare la proprietà interrogata al percorso giusto. Per studiare una componente propria dell'ignoto serve anche il contrasto con il vero. Se la domanda di ricerca riguarda la distinzione interna a risposta costante, serve una congiunzione con B falsa e la verifica che il modello produca davvero NO. Sono obiettivi da dichiarare separatamente prima di raccogliere altri dati.

## 6. Tracciabilità

Il notebook ricevuto contiene il codice senza gli output delle celle. Il protocollo incorporato coincide con quello separato, e il piano decompresso è identico al CSV fornito. Il protocollo e il piano separati coincidono byte per byte con le voci dello ZIP. Questa coerenza non certifica da sola la data di preregistrazione. Le revisioni dei modelli sono registrate nel risultato, mentre la chiamata di caricamento nel notebook non forza quelle revisioni.

Ho verificato le 12 voci dello ZIP coperte dal manifest e i 54 blocchi NPZ originali di Drive, per un totale di 66/66 hash corrispondenti. Il manifest stesso è la tredicesima voce dello ZIP. Ho confrontato ID e risposte dei blocchi con le 1.944 righe modello × testo e riletto le 3.888 risposte F1 e F2. La ricostruzione delle curve AUC R1, R2 e R3 disponibili coincide con i CSV. Gli scarti nelle distanze e coerenze sono inferiori a 0,0000001. Il ricalcolo indipendente dei test di permutazione, della scelta incrociata e degli intervalli riguarda il contrasto primario. I p secondari non sono stati ricalcolati.

Una nota di numerazione riguarda gli strati selezionati. La cella 8 usa indici di famiglia a partire da zero. L'indice dispari 1 corrisponde a F02. I nomi delle metà nei CSV di questa verifica seguono invece i numeri F01–F36. La differenza di denominazione non cambia l'abbinamento o i risultati.

Nessuna nuova generazione GPU. Le analisi aggiuntive sono esplorative e sono state definite dopo aver visto i risultati. Il kit contiene il codice di verifica, le tabelle derivate e gli input leggeri. I 54 blocchi originali rimangono nella cartella Drive del run.
