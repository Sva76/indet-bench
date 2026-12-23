# IndetBench v19 «ago»: protocollo

**Stato: approvato da Simona Vargiu il 23 dicembre 2026, prima di ogni esecuzione. Da pubblicare nel repository GitHub Sva76/indet-bench prima del pilota.**
Autrice e responsabile: Simona Vargiu. Testo, codice e regole scritti con l'assistenza di Claude.

*English summary. Does the axis that separates YES from NO in LLM hidden states encode "proven vs not proven"? The axis is built from affirmative statements only, without using the level of the undetermined cases, and is tested on negated statements, on undetermined cases, on a task where proven and refuted share the same answer, and on a second sentence structure.*

## 1. Domanda

Nella v15, v17 e v18 la direzione «ignoto» era quasi opposta a YES−NO, e l'ignoto stava dalla parte del NO. L'osservazione è a posteriori. Qui si verifica su testi nuovi se esiste un ago che separa **dimostrato** da **non dimostrato**.

| Fatto nei dati | «X è P» | «X non è P» |
|---|---|---|
| P vera (T) | polo YES | polo NO |
| P falsa (F) | polo NO | polo YES |
| P ignota (U) | polo NO | polo NO |

**Spiegazioni rivali:** l'ago segue (a) la risposta che il modello sta per dare; (b) la verità della proprietà, ignorando il «not»; (c) le parole della regola; (d) una scala con l'ignoto a metà; (e) una sola costruzione di frase.

## 2. Testi

- **Principale:** 48 famiglie, 4608 testi. **Pilota:** 8 famiglie diverse, 768 testi, mai usate nell'analisi principale.
- Bersagli, gruppi e proprietà (e le altre persone) non compaiono nei testi v10–v16. Ogni bersaglio, gruppo e proprietà sta in una sola famiglia.
- Un solo passo logico, 4 regole e 4 persone. Meno difficile della v15, dove i modelli sbagliavano troppo.
- Per ogni domanda ci sono **4 premesse con le stesse identiche parole**: T, F, Ue (ignota, regola positiva), Un (ignota, regola negativa).
- **S1:** «Every/No member of the … group is P», «X is (not) P». **S2:** «If a person is in the … group, that person is (not) P», «It is (not) the case that X is P».
- **Compiti:** *verifica* (YES / NO / UNKNOWN) e *decidibile* («i dati stabiliscono se è vero o falso?» YES / NO). Nel secondo, T e F hanno **la stessa risposta giusta, YES**.
- **Audit:** 5376 etichette su 5376 confermate da un risolutore che legge solo il testo; posto della regola raggiunta bilanciato (24 per posto).

## 3. Modelli e pilota

Candidati: Qwen3-8B, Llama-3.1-8B-Instruct, Mistral-Nemo-Instruct-2407, Phi-4, Qwen3-32B. Revisioni fissate all'inizio e salvate. Qwen senza ragionamento.

Il pilota guarda **solo le risposte**, mai i vettori. Risposta = la più probabile fra le etichette al primo token.

**Soglia di competenza**, su S1, nel pilota e di nuovo nel principale (vale la seconda):
- *verifica*: accuratezza ≥ 0,50 in ognuna delle 6 celle (YES, NO, UNKNOWN × affermativa, negata);
- *decidibile*: accuratezza ≥ 0,60 separatamente su T, F e U. Se manca solo questa, H3 è «non valutabile»;
- per H4, la stessa soglia di *verifica* su S2. Se manca, H4 è «non valutabile».

Un modello sotto la prima soglia è **non valutabile**, non negativo. Si va avanti con chi passa il pilota. Se passano meno di 2 modelli, il principale **non parte** e il disegno si rivede in una nuova versione.

## 4. Misura

- Stato all'ultimo token del prompt, uscita di ogni strato, batch 1, attenzione eager, precisione bfloat16.
- **Ago:** differenza (T−F) − (Ue−Un) sulle sole domande affermative S1 di *verifica*. La sottrazione toglie la parola della regola. Il *livello* dell'ignoto non entra nella costruzione.
- 4 pieghe per famiglia: ago e strato scelti su 36 famiglie, misura sulle altre 12.
- Unità: 1 = distanza YES–NO sulle affermative S1. Posizione dell'ignoto: 0 = polo NO, 1 = polo YES.
- Intervalli: bootstrap per famiglia, 4000 ricampionamenti, **99%** (0,05 diviso 5 modelli). Seme 19.

## 5. Ipotesi e decisioni

| | Passa se | Cade se |
|---|---|---|
| **D0** ago presente | limite inferiore > 0 | altrimenti H1–H4 non si leggono |
| **H1** scambio con la negazione | limite inferiore > 0,25 | limite superiore < −0,25: segue la proprietà o le parole. Tutto entro ±0,25: assente |
| **H2** ignoto fermo dalla parte del NO | limite superiore < 0,5 in **entrambi** i versi (si legge solo se passa H1) | limite inferiore > 0,5 in almeno un verso |
| **H3** stato diverso a risposta uguale | T−F in *decidibile*, corretta: limite inferiore > 0,25 | entro ±0,25: segue la risposta (se YES e NO si separano) o distinzione assente |
| **H4** altra costruzione | trasferimento e scambio > 0,25, e H2 vale anche in S2 | trasferimento con limite superiore < 0,25 |

Tutto il resto è **inconcludente** e si scrive così.

**Conclusione per modello:** «ago dimostrato / non dimostrato» solo se passano H1, H2, H3 **e** H4.
**Conclusione generale:** solo se succede in almeno 3 modelli valutabili di almeno 2 produttori diversi. Con meno, vale solo per quei modelli.
**La versione «magnete» cade in un modello** se cade anche una sola fra H1, H2 e H3 («CADE»). Un esito inconcludente non la fa cadere, ma non la dimostra («NO/NON DIMOSTRATO»). Se cade solo H4, l'ago è legato alla costruzione.

## 6. Prova delle regole su dati finti

100 simulazioni per caso e per forza del segnale. «SI» = le regole dichiarano il magnete.

| Caso vero | forza 3 | forza 2 | forza 1,5 |
|---|---|---|---|
| Magnete dimostrato / non dimostrato | 100 | 100 | 82 |
| Segue la risposta YES | 0 | 0 | 0 |
| Segue la proprietà, ignora «not» | 0 | 0 | 0 |
| Solo parola della regola | 0 | 0 | 0 |
| Ignoto a metà | 0 | 0 | 0 |
| Ignoto dalla parte del YES | 0 | 0 | 0 |
| Magnete solo in S1 | 0 | 0 | 0 |
| Nessun segnale | 0 | 0 | 0 |
| **Metà stato, metà risposta** | **94** | **44** | **14** |

- **Attenzione all'ultima riga:** un «SI» non esclude che *parte* dell'ago segua la risposta. Va riportato sempre anche `effetto_risposta`.
- Se l'ago segue solo la risposta, a forza 3 H3 cade 88 volte su 100, ma a forza 2 solo 11: negli altri casi l'esito è inconcludente. Il test evita il falso «SI» meglio di quanto dimostri il «no».
- D0 scatta a vuoto nel 4–9% dei casi senza ago, più dello 0,5% nominale. Da solo **non** è un risultato.
- La forza è in deviazioni standard del rumore lungo l'asse. Le simulazioni usano rumore gaussiano: i modelli veri possono comportarsi diversamente.

## 7. Parte esplorativa: che cosa fanno i vettori interi

L'ago è una sola direzione: può restare fermo mentre il vettore si muove altrove. Questa parte descrive il movimento, strato per strato. **Non entra nelle decisioni e non può salvare un'ipotesi caduta.** Intervalli al 95%, senza correzione per il numero di strati.

- **Due aghi, entrambi da NO verso YES:** uno dalle frasi affermative (T−F), uno dalle negate (F−T), con la stessa correzione del §4.
- **Movimento dovuto al «not»:** la parte che dipende da vero/falso e la parte comune a tutti gli stati; per ognuna, quanta sta sull'ago e quanta fuori.
- **Ignoto:** posizione sull'ago nei due versi, distanza totale dal polo NO (anche fuori dall'ago), e se la sua direzione è la stessa nei due versi.
- I prodotti scalari usano solo coppie di famiglie diverse: un movimento conta solo se si ripete su testi diversi. Il coseno è corretto per il rumore, quindi la stima può superare di poco ±1.

| Coseno fra i due aghi | Lettura |
|---|---|
| intervallo sopra 0,5 | stesso verso: il «not» è compreso |
| intervallo sotto −0,5 | verso opposto: il «not» è ignorato |
| intervallo dentro ±0,5, aghi entrambi stabili | perpendicolari: il «not» è letto con un'altra direzione |
| un ago non stabile | instabile, non si legge |
| altro | inconcludente |

**Prova su dati finti** (100 per caso): a forza 3 la lettura è giusta 100 volte su 100 in tutti i casi. A forza 1,5 è giusta 67–71 volte nei casi «stesso verso» e «verso opposto», ma solo 16 per «perpendicolari»; gli altri esiti sono inconcludenti o instabili, mai una lettura sbagliata.

## 8. Limiti noti

- «Dimostrato» e «il modello giudica vera la frase» qui coincidono. H3 separa lo stato dalla **parola** di risposta, non da un giudizio interno di verità.
- Solo inglese, frasi artificiali, un passo logico.
- È un test di lettura: nessuna prova causale.
- Bootstrap ad ago fissato: l'incertezza nella costruzione dell'ago è inclusa solo in parte.

## 9. Regole di condotta

1. Questo protocollo, i testi e il codice si pubblicano nel ramo principale del repository GitHub, con un tag, **prima** del pilota. Il notebook controlla che i file pubblicati siano identici ai suoi e salva commit e data; altrimenti non parte.
   Limite: la data di GitHub è verificabile da chiunque, ma il repository è gestito dall'autrice. È una prova più debole di un registro indipendente come OSF.
2. Nessuna modifica dopo la pubblicazione. Un errore scoperto si corregge in una versione nuova, dichiarando cosa si era già visto.
3. Si pubblicano tutti gli esiti, compresi i modelli non valutabili.
4. Ogni analisi aggiunta dopo è etichettata «post-hoc».

## 10. Impronte SHA-256 dei file

| File | SHA-256 |
|---|---|
| `piano_v19_pilota.csv` | `d3a6daaeec532dfe28e5b49f9d6a0ec1c4c6321cc1c886e73b129a3cf98bcdd2` |
| `piano_v19_principale.csv` | `1328b66644786d667060e14238906ff5e007fa41a3660168892c54ce237efc41` |
| `piano19.py` | `3c1531931208bf29b9e88bdfd5a3335d209ea77478e61b9520ee39cd663ca51d` |
| `audit19.py` | `acf9343c788ffe2dfb0927735005b92d83174d00864407b2effde81926ccf780` |
| `decisioni19.py` | `5522daab1edf904cd131e1c8323aaca068d3aa6a491e4d2e99e1f03571f67a35` |
| `simula19.py` | `2417676c3693f9e62e23328b8236ab935243103c381a8048fa4991818e39e2bc` |
| `vettori19.py` | `4e7c59687bb5954cc4a2824f6db81c89844d08d065f2c346321142ea96b80723` |
| `simula_vettori19.py` | `4727e0a7aee72ab9cf87b55f95d4602f0657dcc0aafb9b48a44af212d88f902b` |
| `run19.py` | `24f5b8827479ca288f131fc73d1be75d2f6d3c6ad0c1b9bf09aa20afee2a5f18` |
| `vocabolario_v10_v16.txt` | `9e0e69824453d07ab7c148d3987714de731dfb8c1e4e1366d9e71088b865ad43` |

## 11. Approvazione

Approvati da Simona Vargiu il 23 dicembre 2026: tabella delle previsioni (§1), regola severa per cui basta una prova caduta fra H1, H2 e H3 (§5), aggiunta di Phi-4 e Qwen3-32B (§3), parte esplorativa sui vettori (§7). Le soglie numeriche e gli intervalli (§3, §5) sono proposti da Claude e accettati con il protocollo.
