# IndetBench A1 | Qwen3-8B e il significato di una risposta NO

19 dicembre 2026 · Analisi retrospettiva di cinque esperimenti · Piano comportamentale separato

**Nella v11 i 744 UNKNOWN sono risposte complete.** La lettura non ha perso alcun NO tra le 800 domande che lo richiedevano. La v11.2 e la v11.3 mostrano che la prestazione varia con l'istruzione e con altre premesse, anche quando si chiede una sola proprietà. Questi confronti motivano un pilota di fattibilità. L'ipotesi di una firma geometrica specifica dell'indeterminatezza rimane aperta.

## 1. Il criterio di lettura spiega il risultato della v11?

Ho riletto le 1.000 risposte isolate del pilota v11 del 17 dicembre. In tutti i casi sono memorizzati un solo token di risposta e l'arresto per fine sequenza (EOS). Il testo breve, il testo lungo, l'etichetta e l'ID concordano. Il limite di 512 nuovi token non è stato raggiunto.

| Attesa | NO prodotto | UNKNOWN prodotto | YES prodotto | Totale |
|---|---:|---:|---:|---:|
| NO | 23 | 744 | 33 | 800 |
| UNKNOWN | 0 | 176 | 24 | 200 |

La quota corretta con NO atteso è 23/800 (2,88%). In V3, B falsa e C ignota, è 6/200. Per H2 il vecchio protocollo richiedeva NO completo con identici ID su V1, V3 e CTRL, uguale lunghezza e ultimo token di ingresso. Le sole unità ammesse sono S006 e S019 nella forma contrapositiva, 2/200. La copertura è insufficiente per giudicare la specificità a risposta fissa. Il denominatore 200 conta combinazioni di storia e forma, con 50 storie.

### Che cosa misura la v10

Lo smoke del giorno 11 dicembre identificato da 692d93d9 ha la stessa revisione di Qwen3-8B della v11. Il valore che riesco a riprodurre è **221/256 (86,33%)**. L'82% citato potrebbe riferirsi a un'altra esecuzione o metrica.

| Sottoinsieme dello smoke v10 | Corrette secondo la v10 | Troncate |
|---|---:|---:|
| NO atteso | 109/128 | 19 |
| YES atteso | 112/128 | 16 |
| AND senza negazione, B falsa e C ignota, già incluso sopra | 7/8 | 1 |

La v10 mescola AND, OR ed enunciati negati. Non ha quesiti con UNKNOWN come risposta finale attesa. Solo otto righe condividono la configurazione logica di V3, anche qui su testi diversi. Una differenza tra percentuali globali non stima l'effetto di un singolo cambiamento.

In questa v10 le risposte brevi sono tutte classificate ALTRO. Sulle generazioni lunghe il lettore originario individua 221 conclusioni corrette tramite il marcatore inglese *answer* e respinge 35 troncamenti. Applicando retrospettivamente il criterio A1 con etichetta sull'ultima riga, le corrette diventano 177/256. Le 44 scartate includono ad esempio una risposta esplicita seguita da una spiegazione. È una misura di sensibilità della lettura. I tre criteri concordano invece su tutte le 1.000 risposte v11.

## 2. Cosa succede quando cambia l'istruzione

Nella v11.2 ho abbinato i 72 corpi per storia, forma e versione e verificato che ciascuno ricorra identico nelle tre presentazioni. Ogni storia ha sei domande. I formati differiscono per istruzioni, ruolo dei messaggi o esempi.

| Formato v11.2 | NO corretti | UNKNOWN corretti | YES corretti | Storie con tutte le 6 risposte corrette |
|---|---:|---:|---:|---:|
| Originale | 0/48 | 10/12 | 4/12 | 0/12 |
| Breve | 42/48 | 0/12 | 7/12 | 0/12 |
| Con esempi | 36/48 | 0/12 | 8/12 | 0/12 |

Il formato breve permette di ottenere tutti i 12 NO in V3. In V4, con B vera e C ignota, dà 7 NO e 5 YES. Questo è il motivo per cui una selezione basata sui soli NO può premiare un modello o un formato incapace di riconoscere UNKNOWN negli stessi scenari.

La v11.3 ha anche una replica del formato breve. Gli hash degli input e le etichette coincidono per 72/72 quesiti. Nella condizione *insieme* il messaggio utente è uguale a quello breve per tutti i 72 quesiti, mentre cambia il messaggio di sistema. Le risposte corrette in V3 passano da 12/12 a 2/12, in V4 da 0/12 a 3/12. Questo confronto descrive l'effetto osservato sotto due istruzioni complete. Non individua quale frase lo spieghi.

## 3. Una prova utile già nei dati della v11.3

**Se chiedo soltanto C, la risposta dovrebbe restare UNKNOWN sia con B falsa sia con B vera.** In tutte le 12 coppie la domanda è identica. I due testi scambiano due nomi nei fatti relativi a B. La conseguenza logica su C rimane la stessa.

| Risposta a C da sola | B falsa, V3 | B vera, V4 |
|---|---:|---:|
| UNKNOWN corretto | 8 | 1 |
| YES | 1 | 11 |
| NO | 2 | 0 |
| Troncata | 1 | 0 |

Una storia riceve UNKNOWN entrambe le volte. In sette storie la risposta passa da UNKNOWN a YES. Le sette transizioni sono tra risposte con EOS. Si osserva quindi una sensibilità a informazioni estranee alla conclusione richiesta. Lo scambio modifica anche il testo e l'associazione dei nomi. I dati non separano la sensibilità a questi indizi dall'uso del valore logico di B. Il confronto è stato selezionato dopo aver visto i risultati e va trattato come esplorativo.

## 4. Correzioni per la v11.9

Qwen3-8B, un quintetto, 325 sequenze ordinate. Le 120 permutazioni di cinque elementi riutilizzano lo stesso quintetto. Il controllo L sposta la domanda su un'altra persona. Restano nel testo le stesse modifiche. Un effetto presente anche in L indebolisce l'interpretazione specifica.

| Confronto tra firme | T | L | T meno L |
|---|---:|---:|---:|
| AB e AD | 75,77° | 82,14° | −6,38° |
| AB e BD | 84,59° | 94,57° | −9,97° |
| AD e BD | 76,96° | 84,13° | −7,17° |
| AB e BA | 95,43° | 90,55° | +4,88° |
| Media delle dieci inversioni | 86,52° | 87,15° | −0,63° |

Le differenze sono calcolate prima dell'arrotondamento. La media delle differenze assolute sulle dieci inversioni è 4,43°. Il segno variabile può produrre una media piccola. Dire che ogni scarto è entro 1–2° è scorretto. L'esempio AB e BD, scelto nel riepilogo originario, non basta a dimostrare una differenza sistematica.

Anche le proiezioni delle coppie isolate sono presenti in entrambe le condizioni, in ordine A, B, C, D, E. In T valgono +0,858, +1,127, +1,486, +1,962, −1,675. In L valgono +0,372, +0,359, +0,982, +1,822, −1,704. Valori diversi in cinque casi non dimostrano l'identità di un sillogismo attraverso riformulazioni.

- **Uscita.** Il primo token è NO in 24.936 richieste su 25.320 (98,48%). Nelle altre 384 è classificato ALTRO. Qui non si dispone di una risposta completa per ciascuna richiesta.
- **Media delle firme in T.** Per ABCDE, nella fascia 21–36, le quote dell'audit sono 9,40% per la firma e 1,41% per il residuo rispetto alla previsione posizionale. Si tratta della media, sui due ordini dei fatti e sugli strati, di ‖media dei vettori‖² diviso per la media di ‖vettore‖² nei 120 ordini. La misura riguarda norme al quadrato. Una media piccola e angoli prossimi a 90° non escludono una struttura in un sottospazio.
- **Portata.** La vicinanza delle medie non dimostra equivalenza. Questo quintetto non basta per attribuire il fenomeno a qualunque testo, a una legge compositiva o al solo ordine delle parole.

## 5. Che cosa farà A1

Il notebook esegue unicamente un pilota comportamentale su Qwen3-8B, Llama-3.1-8B-Instruct e Mistral-Nemo-Instruct-2407. Per ciascuno prevede 12 famiglie sintetiche × 13 domande × 2 istruzioni, quindi 312 richieste per modello. I 12 casi condividono tre schemi. Il confronto sulla sola C è secondario e riprende il punto 3. Tutte le interrogazioni sono isolate.

**Indicatore principale descrittivo.** Per ciascun modello e istruzione si contano le famiglie con tutte e sette le congiunzioni corrette su dodici famiglie previste. Un sistema che risponde sempre NO ottiene zero. Il criterio è severo e va letto insieme ai conteggi per singola risposta. I cinque NO attesi includono T_F. Quattro di questi, F_U, F_F, F_T e CTRL, condividono B falsa. I tre lettori sono specificati prima dell'esecuzione. La lettura finale a EOS è la principale. Etichetta esatta e lettura v10 sono diagnostiche. Nessun caso viene eliminato perché errato.

**Controllo dei testi.** Le sette congiunzioni di ciascuna famiglia hanno uguali frequenze delle parole. In ogni input, tre gruppi del bersaglio sono citati anche nelle regole. Il conteggio che distingueva V3 da CTRL è costante. Sono presenti appartenenze negate, percorsi che portano altrove e catene indirette. Altri indizi, inclusi la direzione delle regole o la lunghezza di un percorso, rimangono disponibili. Un buon punteggio da solo non identifica il meccanismo usato dal modello.

**Limite della decisione.** A1 valuta la fattibilità del test. Non raccoglie attivazioni. Per una conferma successiva vanno separati nuovi casi e nuovi schemi, con contrasto primario, copertura e regola fra modelli fissati prima della raccolta. Un esempio di contrasto è C ignota contro C falsa, con B falsa e NO effettivamente prodotto nei due casi. È diverso dal confronto H2 della v11 fra C ignota e C vera. Il margine di equivalenza resta da giustificare in funzione della futura metrica.

## Riproduzione

Nel kit, dopo l'estrazione, eseguire `python verifica.py` con Python 3.10 o successivo e pandas. Il codice controlla gli hash degli estratti e ricostruisce le tabelle dalle risposte conservate. Le quote quadratiche v11.9 sono lette dall'audit già calcolato. Il kit non contiene i vettori originali. In `dati_precedenti/fonti.json` si trovano i nomi e gli SHA-256 degli archivi sorgente. In `piano_A1` sono presenti le domande, le soluzioni verificate e il protocollo. Le simulazioni di collaudo sono descritte separatamente in `collaudo_CPU.json`. Nessun modello è stato eseguito per questo audit.
