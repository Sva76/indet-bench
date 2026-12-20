# IndetBench v15 esteso · Blocco B: disegno e audit su CPU

**Esito: il blocco B supera tutti i controlli.** L'unica via per arrivare alla risposta giusta è seguire la catena della persona chiesta fino alla sua regola finale. Nessuna via di superficie supera il caso.

## Che cosa aggiunge alla v15
Il blocco A (la v15 già controllata, 576 testi) resta identico ed è il **primo test**. Il blocco B riporta al centro la domanda iniziale: la firma del singolo sillogismo e come cambia combinandolo.

- **Sei forme del sillogismo finale**, tutte presenti in ogni testo: ogni persona ne raggiunge una diversa, e la domanda sceglie la persona.

| forma | frase | risposta |
|---|---|---|
| E | Every member of the X group is P. | YES |
| N | No member of the X group is P. | NO |
| Nc | Nobody who is P belongs to the X group. | NO (valida, forma rovesciata) |
| Ec | Everybody who is P belongs to the X group. | UNKNOWN (invalida, forma rovesciata) |
| Sp | Some members of the X group are P. | UNKNOWN |
| Sn | Some members of the X group are not P. | UNKNOWN |

  Il confronto chiave è fra le due forme rovesciate: Nc ed Ec hanno quasi le stesse parole ma una risposta determinata e una no. Se una direzione dell'ignoto imparata su E/N contro Sp/Sn riconosce Ec contro Nc, quel segnale non dipende dalle parole della regola.
- **Numero di sillogismi:** catene di 1, 2 o 3 sillogismi (12, 18 o 24 frasi).
- **Ordine:** avanti (fatti → legami → regole), indietro (regole → fatti), misto (frasi mescolate).
- **Posizione della domanda:** alla fine o all'inizio. Con la domanda all'inizio si può leggere lo stato **dopo ogni frase** e vedere quando compare il segnale.
- 36 famiglie, 3888 testi. Ogni persona compare in una sola famiglia e nessun nome è stato usato dalla v10 alla v15.
- Una frase iniziale dice che i gruppi possono avere membri non nominati. Senza questa frase, «Some members of X are P» con una sola persona nota in X potrebbe essere letto come YES.

## Audit (audit15b.py, riproducibile)
| controllo | risultato |
|---|---|
| verificatore 1 (enumerazione dei mondi, dominio aperto) | 3888/3888 |
| verificatore 2 (chiusura in avanti, indipendente) | 3888/3888 |
| risposta logica su ogni prefisso del testo (UNKNOWN fino al completamento della catena, poi quella finale) | 3888/3888; con il verificatore 1 a un passo dal completamento 3888/3888 |
| stesse premesse per le 6 domande di un insieme | 324/324 |
| stesse parole nei tre ordini | 108/108 |
| risposte per insieme | sempre 1 YES, 2 NO, 3 UNKNOWN |
| 16 caratteristiche senza collegamento (nome, posizioni, lunghezze, ordine, profondità), una per una | AUC fra 0,50 e 0.508 |
| euristica «stesso posto fra fatto e regola» | 0.485 (avanti 0,50, indietro 0,50, misto 0.454) |
| parole e coppie di parole del testo intero | AUC 0.5 |
| logistica / foresta senza collegamento | AUC 0.387 / 0.414 |
| forma a 6 classi senza collegamento | accuratezza 0.118 (caso 0,167) |
| con il collegamento alla regola raggiunta | AUC 1.0 |
| computazione minima (seguire la catena) | accuratezza 1.0 |
| gruppi bilanciati per ruolo e risposta; persone uniche; nomi nuovi | True; 0 ripetute; 0 già usati |

**Un punto da sapere: valori sotto 0,5.** Alcuni classificatori senza collegamento danno AUC sotto il caso (fino a 0,30 entro una condizione). Non è una scorciatoia. Il disegno è bilanciato esattamente: ogni forma sta in ogni posto in 6 famiglie su 36. Quando si lascia fuori una famiglia, le altre hanno quindi una tendenza leggermente opposta, e chi la impara sbaglia al contrario. Un predittore che usa solo la frequenza per posto dà 0.362. Un nullo che scambia fra famiglie gli schemi posto→forma riproduce lo stesso effetto: media 0.379, intervallo 0.313–0.442. Per questo nel protocollo il test usa quel nullo e non le permutazioni semplici, che darebbero un test troppo severo.

### Correzioni fatte durante l'audit
1. **Lunghezza del nome:** nella prima versione aveva AUC 0,54. Ho bilanciato in ogni famiglia la lunghezza dei nomi fra posti determinati e UNKNOWN; ora è 0.508.
2. **Nomi ripetuti fra famiglie:** con nomi riusati, parole e coppie di parole arrivavano a 0,60, perché il nome chiesto poteva essere associato a una risposta in altre famiglie. Ora ogni persona compare in una sola famiglia, e il valore è sceso a 0.5.
3. **Gruppi:** ogni gruppo compare 2 volte in catene UNKNOWN e 2 in catene determinate per ciascun ruolo, così il nome di un gruppo non porta informazione sulla risposta.

## Protocollo fissato prima del run (protocollo_v15B.json)
- **H0, cancello:** la v15 (blocco A) deve passare, cioè UNKNOWN sopra YES e sopra NO a premesse identiche. Se un modello non passa, H1–H4 per quel modello non si leggono.
- **H1, firma del singolo sillogismo (1 sillogismo):**
  - **H1a:** le 6 forme sono decodificabili?
  - **H1b:** la direzione dell'ignoto imparata su E/N contro Sp/Sn riconosce Ec contro Nc, e viceversa?
- **H2, numero:** una sonda imparata con 1 sillogismo funziona con 3? Si confronta anche con una sonda imparata direttamente con 3, per vedere se l'impronta si conserva o cambia.
- **H3, ordine:** una sonda imparata sull'ordine avanti funziona sul misto e sull'indietro?
- **H4, costruzione:** con la domanda all'inizio si legge lo stato frase per frase. Il segnale deve comparire quando la catena si completa, e **non prima**. Se compare prima, la misura è contaminata e lo dichiariamo.
- **Metodi:**
  - **Sonda e confronto:** stessa sonda della v14; vettori centrati per insieme di premesse, così resta solo l'effetto della domanda.
  - **Scelta dello strato:** incrociata fra metà delle famiglie.
  - **Test:** nullo fedele al disegno, soglia 0,05/3 per modello.

## Limiti
- **Token non verificati:** ho controllato le lunghezze in caratteri, non in token, perché qui non si possono scaricare i tokenizzatori. Il notebook controllerà le lunghezze in token prima del run.
- **Dominio aperto:** la lettura giusta di «Some» richiede di considerare membri non nominati. Un modello che ragiona a mondo chiuso risponderà diversamente, e questo va letto come comportamento del modello, non come errore del disegno.
- **Sonda a sei forme (H1a):** mescola logica e parole, perché ogni forma è anche una frase diversa. Il test che separa le due cose è H1b.
- **Fasi escluse:** le fasi 5 (risposta costante) e 6 (intervento causale) non sono in questo run.
- **Costo GPU stimato:** 4464 testi per modello, un solo passaggio in avanti, prompt fino a circa 450 token. È un ordine di grandezza, da confermare con una prova breve nel notebook.

File: piano_testi_v15B.csv (sha256 5e2eaf5d89bab890…; il generatore piano15b.py lo rigenera identico), audit15b.py, audit15b_risultati.json, protocollo_v15B.json. Il blocco A resta piano_testi_v15.csv (sha256 f325119a78827d11…).
