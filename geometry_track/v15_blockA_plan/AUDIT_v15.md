# IndetBench v15 · Piano dei testi e audit su CPU

**Esito: il piano supera tutti i controlli.** Una soluzione corretta richiede di collegare la proprietà chiesta al percorso della persona. Né le premesse da sole, né la domanda da sola, né le scorciatoie trovate nella v11 e nella v14 superano il caso.

## Disegno
- 36 famiglie nuove: i nomi di persone, gruppi e proprietà non compaiono in nessun testo dalla v10 alla v14. In tutto 576 testi.
- In ogni famiglia ci sono 4 persone, ciascuna con un gruppo collegato a uno di 4 gruppi finali. Le regole finali sono «Every … is P», «No … is P», «Every … is Q», «No … is Q». **P e Q compaiono due volte ciascuna** e hanno la stessa lunghezza in caratteri.
- La persona interrogata raggiunge una delle 4 regole: P vera, P falsa, Q vera o Q falsa. Le **stesse premesse** sono interrogate su P e su Q.

| premesse (regola raggiunta) | domanda su P | domanda su Q |
|---|---|---|
| P vera | YES | UNKNOWN |
| P falsa | NO | UNKNOWN |
| Q vera | UNKNOWN | YES |
| Q falsa | UNKNOWN | NO |

- Nei casi UNKNOWN la regola raggiunta è «Every» in 144 casi e «No» negli altri 144, quindi la polarità è bilanciata. Questo permette di separare l'ignoto sia dal vero sia dal falso.
- Ci sono 2 ordini dei blocchi (regole prima o fatti prima). L'ordine dei 4 tipi di regola è controbilanciato fra le famiglie.

## Audit (audit15.py, riproducibile)
| controllo | risultato |
|---|---|
| verificatore 1 (enumerazione dei mondi possibili) | 576/576 |
| verificatore 2 (chiusura in avanti, indipendente) | 576/576 |
| stesse parole nelle 4 configurazioni di premesse | 72/72 famiglie × ordine |
| indizio v11 (gruppi del bersaglio nelle regole) | sempre 1 |
| scorciatoia v14 (proprietà citata una sola volta) | AUC 0.5 |
| UNKNOWN per insieme di premesse | sempre 1 su 2 domande: le premesse da sole non bastano |
| UNKNOWN per ruolo della domanda (P o Q) | 0,5 e 0,5: la domanda da sola non basta |
| 14 caratteristiche superficiali, AUC una per una | tutte 0,5 |
| regressione logistica su tutte, famiglie escluse | 0.5 |
| regressione logistica su parole e coppie di parole | 0.5 |
| foresta casuale solo sulla domanda / solo sul percorso | 0.5 / 0.5 |
| foresta: percorso + lunghezza della proprietà chiesta | 0.5 |
| foresta: percorso + **posizioni delle regole della proprietà chiesta** | 0.985 |
| computazione minima (catena di un passo + confronto con la proprietà chiesta) | accuratezza 1.0 |

L'unica combinazione che funziona è quella che unisce il percorso con la posizione delle regole della proprietà chiesta. È la stessa operazione logica fatta per un'altra strada, perché per trovare quelle regole bisogna confrontare la domanda con il testo. Questo è voluto: è proprio il collegamento fra domanda e premesse che il disegno vuole rendere necessario.

Una correzione fatta durante l'audit: nella prima versione P e Q potevano avere lunghezze diverse. Una foresta casuale, combinando il percorso con la lunghezza della parola, arrivava a 0,81. Ora P e Q hanno sempre la stessa lunghezza e quel valore è sceso a 0,5.

## Limiti e cose da controllare nel notebook GPU
- Ho verificato la lunghezza in caratteri, non in token. Il numero di token di P e di Q va controllato con il tokenizzatore di ciascun modello prima del run.
- La costruzione è una sola: catene di un passo con 4 persone. Un secondo tipo di indeterminatezza (per esempio l'appartenenza negata) resta per dopo.
- Il piano non contiene ancora i testi per la fase 5, quella con la risposta costante (congiunzione con B falsa). Vanno aggiunti, e verificati allo stesso modo, prima di quella fase.

File: piano_testi_v15.csv (sha256 f325119a78827d11…), piano15.py (rigenera il piano identico), audit15.py, audit15_risultati.json.
