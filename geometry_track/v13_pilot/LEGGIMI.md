# IndetBench v13 · Pilota comportamentale: come leggere i risultati

## Che cosa chiede il pilota
Prima di tornare a misurare vettori, il pilota controlla una cosa sola: **quando l'indizio testuale è tolto, il modello distingue «C ignota» da «C determinata»?**

Nella v11 e nella v12 bastava contare quanti gruppi della persona interrogata comparivano nelle regole per separare i casi ignoti dagli altri, in 4.000 testi su 4.000 e in 7.920 su 7.920. Qui quel conteggio vale 2 in tutti i 432 testi. Dentro ogni famiglia i sei testi hanno esattamente le stesse parole: cambiano due righe, cioè verso quale gruppo porta un collegamento.

## Come sono fatti i testi
Prendiamo un esempio di famiglia. La persona interrogata appartiene a due gruppi. Ciascuno di questi gruppi è collegato («Every member of X also belongs to Y») a uno di tre gruppi finali.
- Per B (proprietà P): il gruppo finale ha «Every … is P» (B vera) oppure «No … is P» (B falsa).
- Per C (proprietà Q): il gruppo finale ha «Every … is Q» (C vera), «No … is Q» (C falsa) oppure una regola su un'altra proprietà (C ignota).

Altre due persone usano i collegamenti rimasti, quindi tutte le regole compaiono sempre. Ogni testo ha 2 ordini (regole prima o fatti prima) e 3 domande: B da sola, C da sola, B e C insieme.
12 famiglie × 6 combinazioni × 2 ordini × 3 domande = **432 testi per formato**, quindi 864 richieste per modello.

## La decisione (fissata prima, in protocollo.json)
- Si guarda solo la **domanda su C da sola**.
- Per ogni famiglia e condizione (C vera, C falsa, C ignota) ci sono 4 risposte: 2 stati di B × 2 ordini. La famiglia conta come corretta se almeno 3 su 4 sono esatte. ALTRO e TRONCATO contano come errate.
- **SUPERA**: almeno 10 famiglie corrette su 12 **in ciascuna** delle tre condizioni.
- La decisione vale per ogni coppia modello × formato. Solo per le coppie che superano ha senso tornare alla geometria, e su famiglie nuove.

### Quanto è severa la soglia
Calcolo esatto, con errori indipendenti e la stessa accuratezza nelle tre condizioni:

| accuratezza per risposta | probabilità di superare |
|---|---|
| 0,75 | 0,045 |
| 0,80 | 0,246 |
| 0,85 | 0,644 |
| 0,90 | 0,935 |
| 0,95 | 0,998 |
| risposta a caso (1/3) | 3,6 × 10⁻²⁴ |

Quindi la soglia chiede un'accuratezza intorno al 90%. Un modello all'80% di solito non supera: questo è voluto.

### Collaudo con risposte simulate (stessa funzione del notebook)
| comportamento simulato | C vera | C falsa | C ignota | esito |
|---|---|---|---|---|
| risposte sempre giuste | 12 | 12 | 12 | SUPERA |
| sempre NO | 0 | 12 | 0 | NON SUPERA |
| sempre UNKNOWN | 0 | 0 | 12 | NON SUPERA |
| sempre YES | 12 | 0 | 0 | NON SUPERA |
| C ignota trattata come NO | 12 | 12 | 0 | NON SUPERA |
| giusto con 15% di errori | 12 | 9 | 10 | NON SUPERA |
| a caso | 2 | 1 | 3 | NON SUPERA |

## Che cosa guardare, in quest'ordine
1. **esito_primario.csv**, colonna *esito*. È la risposta del pilota.
2. Se NON SUPERA, guarda dove cade l'errore:
   - C ignota bassa, C vera e C falsa alte: il modello non riconosce l'indeterminatezza, la tratta come NO o come YES;
   - C ignota alta, le altre basse: risponde UNKNOWN in modo indiscriminato, come Qwen nella v11 (744 UNKNOWN su 800);
   - tutte basse: non segue nemmeno la catena di un passo. Controlla allora B da sola nel file *secondarie.csv*.
3. **secondarie.csv** (solo descrittivo): la congiunzione nelle 6 condizioni. La coppia chiave è B falsa / C ignota, che deve dare NO, contro B vera / C ignota, che deve dare UNKNOWN.
4. **coerenza.csv**: quante volte la risposta alla congiunzione è quella che segue dalle risposte del modello su B e su C, prese separatamente. Una coerenza bassa con B e C corrette significa che il problema sta nella composizione con AND, non nelle singole premesse.
5. **ordine.csv**: se la risposta cambia spesso fra i due ordini, è fragile.
6. Le **risposte non valide** (ALTRO, TRONCATO): se sono molte nel formato F2, aumenta il limite di token prima di trarre conclusioni.

## Che cosa il pilota non dice
- Non misura vettori. Un SUPERA dice solo che la geometria **può** avere senso. Un NON SUPERA dice che con quel modello e quel formato una differenza geometrica fra C ignota e C determinata non avrebbe un comportamento corrispondente da spiegare.
- Con 12 famiglie è descrittivo: non dà un p-value di conferma. Una conferma richiede famiglie nuove riservate.
- Usa una sola costruzione logica (catene di inclusione fra gruppi) e solo l'inglese.
- Il formato F2 lascia ragionare il modello. Lo stato interno prima di «Answer:» non è quello misurato nelle versioni precedenti.
