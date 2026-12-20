# IndetBench v14 · Geometria di «C ignota»: come leggere i risultati

## La domanda
Negli stati interni dei modelli si distingue **C ignota** da **C falsa**, su famiglie mai viste, quando il testo non offre scorciatoie?

Nel pilota v13, nel comportamento, questa distinzione compariva solo in Qwen3-8B con il ragionamento. Gli altri modelli rispondevano «C non è vera» in entrambi i casi. Qui si guarda **dentro** il modello, anche quando la risposta non mostra la distinzione.

## Perché i testi sono puliti
- In ogni famiglia tutti i testi hanno **le stesse parole**. C ignota e C falsa differiscono in **2 righe**: cambia verso quale gruppo porta il collegamento della persona interrogata, e quello di una delle altre persone.
- L'indizio che nella v11 e nella v12 separava i casi in 4.000/4.000 e 7.920/7.920 testi qui vale **2 in tutti i testi**.
- Il punto di lettura principale è l'**ultimo token del prompt**, identico in tutti i testi. Allo strato 0 (embedding) i vettori sono quindi identici e l'AUC deve essere **esattamente 0,5**: è il primo controllo da guardare.

## Il controllo
Con C vera, una delle persone **non interrogate** raggiunge il gruppo con «No … Q» (tipo «falso») oppure quello con l'altra proprietà (tipo «ignoto»). È **lo stesso contrasto astratto**, con lo stesso numero di righe cambiate, ma per una persona che non c'entra con la domanda. Se il modello codifica «l'ignoto» in modo generico, chiunque riguardi, il controllo sale quanto il contrasto. Se lo codifica per la persona interrogata, il contrasto supera il controllo.

## La decisione (protocollo.json)
Per ogni modello, al punto R1 (fine del prompt, formato a una parola):
1. Un probe lineare (LDA diagonale) viene addestrato su 35 famiglie e provato sulla famiglia esclusa, per ogni strato. Si calcola l'AUC dentro la famiglia esclusa (4 testi C ignota contro 4 testi C falsa) e la si media sulle 36 famiglie.
2. Test di permutazione: dentro ogni coppia le etichette si scambiano a caso. La statistica è il **massimo sugli strati**, quindi la scelta dello strato è già corretta. Le permutazioni sono 1000.
3. Specificità: lo strato si sceglie sulle famiglie dispari e si valuta sulle pari, e viceversa. Si calcola la differenza AUC(contrasto) − AUC(controllo), con intervallo bootstrap al 98,33%.

| esito | significato |
|---|---|
| **PRESENTE** | p < 0,0167 **e** contrasto > controllo con IC sopra 0 |
| **NON SPECIFICO** | p < 0,0167 ma il controllo sale altrettanto: il vettore codifica «una catena porta a un'altra proprietà», non «C è ignota per la persona chiesta» |
| **ASSENTE** | p ≥ 0,0167 |

## Cosa guardare, in quest'ordine
1. **esito.json** → `esiti`: un esito per modello.
2. **geometria_<modello>.png**, tre pannelli:
   - **sinistra, decodifica per strato**: la linea arancione (ignota contro falsa, R1) contro la grigia tratteggiata (controllo). La linea punteggiata orizzontale è il 95° percentile della nulla. Guarda **dove** nella profondità del modello compare il segnale, se compare. Le altre curve (ignota contro vera, R2, R3) sono descrittive.
   - **centro, quanto si sposta il vettore**: distanza relativa fra i due testi di ogni coppia, a confronto con lo scambio dei distrattori. Entrambi cambiano 2 righe, quindi una curva arancione più alta vuol dire che la modifica che rende C ignota sposta di più lo stato.
   - **destra, direzione comune**: coseno fra le direzioni medie di famiglie diverse. Sopra 0 lo spostamento ha una direzione condivisa fra famiglie, ed è ciò che il probe sfrutta.
3. **strati_<modello>.csv**: gli stessi valori, in numeri.
4. **risposte.csv**: le risposte dei modelli in F1 e F2, per collegare geometria e comportamento.

## Attenzioni
- **R3** («Answer:» dopo il ragionamento) contiene il testo che il modello ha scritto, per esempio «there is no rule…». Una decodifica alta lì è attesa e **non** dimostra niente di geometrico. Va usata solo per confronto.
- Un esito ASSENTE non dimostra che l'informazione manchi: un probe lineare con 36 famiglie può non vedere un segnale debole o non lineare.
- Un esito PRESENTE in un modello che nel comportamento non distingue (Mistral, Llama) vuol dire «il modello calcola la differenza ma non la usa nella risposta». È un risultato interessante in sé.
- Le famiglie sono nuove, ma la costruzione logica è una sola (catene di inclusione) e la lingua è solo l'inglese.
