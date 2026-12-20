# IndetBench v15 esteso · Guida al notebook

## Come lanciarlo
1. Apri `IndetBench_v15_Esteso_Colab.ipynb` in Colab, poi Runtime → Cambia tipo di runtime → **GPU A100**.
2. Il segreto `HF_TOKEN` deve essere quello già usato. Per Llama, la licenza deve essere accettata con lo stesso account.
3. Consigliato, prima del run completo: in cella 1 metti `MODALITA = "prova rapida"` e fai **Esegui tutto**.
   - Usa 4 famiglie per blocco e calcola tutte le ipotesi, ma **non decide niente**: con 4 famiglie nessuna ipotesi può passare.
   - Serve solo a vedere che tutto funziona fino allo ZIP.
4. Poi rimetti `MODALITA = "completo"` ed esegui tutto di nuovo.
5. **Se la sessione cade:** rilancia **Esegui tutto**. Il run riprende dai blocchi già salvati su Drive e con le stesse revisioni dei modelli.

## Tempi e spazio (stime, da confermare con la prova rapida)
- **Testi:** 4464 per modello, un solo passaggio ciascuno, nessuna generazione.
- **Lettura dei vettori:** pochi minuti per modello su A100, più il download dei modelli.
- **Analisi:** 1000 permutazioni per ogni ipotesi primaria, su GPU. Calcolo da 10 a 30 minuti per modello.
- **Spazio su Drive:** circa 2 GB per modello (Mistral un po' di più). Servono circa 6–7 GB liberi.

## Che cosa rispedirmi
Lo ZIP finale `IndetBench_v15_Esteso_<data>_5e2eaf5d.zip`. Contiene:
- **Esiti:** `ESITI.md`, `esiti_<modello>.json`.
- **Risposte:** `risposte.csv`.
- **Controllo dei token:** `token_<modello>.json`.
- **Figure:** `fig1_cancello_per_strato.png`, `fig2_numero_ordine_costruzione.png`.
- **Riproducibilità:** protocollo, piani, revisioni dei modelli e impronte SHA256 dei vettori.

## Come si leggono gli esiti (regole fissate prima)
- **H0 · cancello (blocco A = v15).** Passa se l'ignoto è separato dal determinato a premesse identiche e sta sopra YES e sopra NO separatamente.
  - **Se non passa:** per quel modello H1–H4 risultano «NON LETTO». È un risultato negativo pulito.
- **H1a · sei forme.** Dice se le sei forme del sillogismo singolo sono distinguibili. Mescola logica e parole, perché ogni forma è anche una frase diversa.
- **H1b · ignoto oltre le parole.** È il test chiave.
  - Una direzione dell'ignoto imparata su E/N contro Sp/Sn deve riconoscere Nc contro Ec (stesse parole, logica diversa), e viceversa.
  - Passa solo se passano entrambe le direzioni.
- **H2 · numero.** La sonda imparata con 1 sillogismo deve funzionare con 3.
- **H3 · ordine.** La sonda imparata sull'ordine avanti deve funzionare sull'ordine mescolato.
- **Regola congiunta:**
  - si parla di **firma dell'indeterminatezza che si conserva** solo se passano **H1b e H2** (oppure H1b e H3);
  - se passano H2 o H3 ma non H1b, il segnale può essere solo lessicale.
- **H4 · costruzione.** Con la domanda all'inizio, il segnale deve comparire alla frase che completa la catena (r = 0) e **non prima** (r = −1).
  - Se compare prima, l'esito è segnalato come **CONTAMINATO** e non va letto come costruzione.
- **Solo descrittivi:** le matrici 3×3 (numero e ordine), le curve per r = +1..+3 e il comportamento non hanno test e non decidono niente.

## Modifiche al protocollo fatte prima del run (in protocollo_v15B.json)
1. **Strati per la lettura frase per frase:** 3 invece di 5 (40, 55 e 70% della profondità), per lo spazio su Drive.
2. **Pulizia dei vettori:** non basta più togliere la media dell'insieme di premesse. Si tolgono anche gli effetti del posto del fatto chiesto e del posto della regola raggiunta, senza usare le risposte.
   - **Motivo:** nel collaudo con dati sintetici il bilanciamento esatto del disegno spingeva l'AUC sotto 0,5 e toglieva potenza.
   - **Dopo la correzione:** i nulli tornano a 0,50. Con la versione finale, in 8 prove senza segnale nessuno dei 64 test ha superato la soglia.
3. **Regola di lettura congiunta:** aggiunta la regola H1b + H2/H3 descritta sopra.
4. **Lettura frase per frase (H4):** la centratura usa solo i testi la cui catena non è ancora completa a quella frase. La media di tutti i testi creava un falso segnale prima del completamento; il collaudo lo ha mostrato ed è stato corretto.

## Collaudo fatto qui su CPU (modelli finti minuscoli)
- **Esecuzione completa:** tutto il notebook gira fino allo ZIP, anche con un'interruzione simulata e la ripresa.
- **Segnale sintetico di ignoto inserito:** cancello e ipotesi lo trovano.
- **Segnale delle sole parole:** passa H1a e H2/H3, ma **non** H1b, come deve.
- **Segnale anticipato:** viene segnalato come contaminato.
- **Nessun segnale:** nessuna ipotesi passa.
- **Non provato qui:** i modelli veri (servono la GPU e la rete verso Hugging Face) e i tempi reali.
