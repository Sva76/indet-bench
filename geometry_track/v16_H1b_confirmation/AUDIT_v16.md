# IndetBench v16 · Conferma della direzione dell'ignoto (H1b): disegno e audit su CPU

**Esito dell'audit: il piano supera tutti i controlli.** L'unico modo per dare la risposta giusta è seguire il fatto della persona chiesta fino alla regola che raggiunge.

## Perché questo esperimento
Nella v15, in Qwen e Llama, la sonda dell'ignoto addestrata su E/N contro Sp/Sn riconosceva le forme rovesciate (AUC 0,92–0,93, confermato anche dopo il controllo dei token), ma era un risultato non previsto. Qui lo si mette alla prova con dati nuovi.

## Disegno
- 36 famiglie nuove, 1944 testi, un sillogismo, domanda alla fine, tre ordini (avanti, indietro, misto).
- Nessun nome di persona, gruppo o proprietà è stato usato dalla v10 alla v15; ogni persona compare in una sola famiglia.
- Sei persone per testo. Quattro raggiungono le forme di addestramento (E YES, N NO, Sp e Sn UNKNOWN), due una **coppia di prova**:

| coppia | determinata | UNKNOWN | parole diverse |
|---|---|---|---|
| rovesciata | Nobody who is P belongs to the X group. (NO) | Everybody who is P belongs to the X group. | everybody nobody |
| negazione | Not one member of the X group is P. (NO) | Not every member of the X group is P. | every one |
| requisito | Belonging to the X group requires being P. (YES) | Being P requires belonging to the X group. | **nessuna** (108/108 coppie con le stesse parole) |

- Le tre coppie usano le stesse persone, gli stessi gruppi e lo stesso schema in ogni famiglia; cambia solo la frase di prova.

## Audit (audit16.py)
| controllo | risultato |
|---|---|
| verificatore 1 (enumerazione dei mondi, dominio aperto) | 1944/1944 |
| verificatore 2 (chiusura in avanti) | 1944/1944 |
| stesse premesse per le 6 domande di un insieme | 324/324 |
| stesse parole nei tre ordini | 108/108 |
| caratteristiche senza collegamento, una per una | AUC fra 0,50 e 0.515 |
| euristica «stesso posto fra fatto e regola» | 0.503 |
| parole e coppie di parole del testo intero | AUC 0.5 |
| logistica / foresta senza collegamento | AUC 0.388 / 0.425 (sotto 0,5 per il bilanciamento esatto, come nella v15: il nullo fedele al disegno lo assorbe) |
| computazione minima (seguire il fatto fino alla regola) | accuratezza 1.0 |
| persone ripetute fra famiglie / nomi già usati | 0 / 0 |

## Protocollo (protocollo_v16.json), fissato prima del run
- **Condizione:** la sonda deve funzionare sulle forme standard stesse; altrimenti «non interpretabile».
- **Primaria:** sonda addestrata sulle forme standard, provata sulla coppia **requisito** (stesse parole). Soglia 0,05/3.
- **Secondarie:** coppia rovesciata, coppia negazione, tutte insieme (soglia 0,05/9).
- **Lezioni della v15 già incluse:** la lunghezza in token del nome chiesto viene tolta fin dall'inizio, e il test usa il nullo fedele al disegno.
- **Perché la primaria è la coppia «requisito»:** nel collaudo con dati sintetici, un segnale fatto solo di parole poteva trasferirsi per caso alle coppie rovesciata e negazione, ma mai alla coppia requisito.

## Collaudo dell'analisi su dati sintetici
- **Segnale logico:** la primaria passa.
- **Segnale di sole parole:** la primaria non passa.
- **Nessun segnale:** su 8 prove nessun test sotto la soglia della primaria.

## Limiti
- Un solo sillogismo; la direzione inversa non viene provata.
- Il dominio aperto («i gruppi possono avere altri membri») è dichiarato nel testo: un modello che ragiona a mondo chiuso risponderà diversamente a «Not every…».

File: piano_testi_v16.csv (sha256 b19deb4bc43cbb37…), piano16.py (lo rigenera identico), audit16.py, audit16_risultati.json, protocollo_v16.json.
