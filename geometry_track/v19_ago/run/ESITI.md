# Esiti IndetBench v19 («ago», fase pilota)

**Esito: 5 modelli su 5 non valutabili. Il test principale non parte (regola del §3 del protocollo). L'ipotesi dell'ago non è stata provata: non è né confermata né smentita.**

Pilota del 23 dicembre 2026, 768 testi per modello, 8 famiglie. Sono state guardate solo le risposte: nessun vettore è stato estratto. D0, H1, H2, H3 e H4 non sono stati misurati.

Protocollo: [`PROTOCOLLO_v19.md`](../PROTOCOLLO_v19.md), commit `257b591`, 23 dicembre 2026, 09:07:46 UTC, tag `v19-protocollo`; pubblicato prima del pilota. Impronta dei file: `059e5c426b93be26e89a19d03baeb3fa86813659881dabc0fc32d579de1504ea`.

## Accuratezza in S1 (decide la valutabilità)

In grassetto le celle sotto soglia: 0,50 per *verifica*, 0,60 per *decidibile*. Ogni cella YES o NO ha 32 testi, ogni cella UNKNOWN 64; in *decidibile*, 32 per vera e falsa, 64 per ignota.

| Cella | Qwen3-8B | Llama-3.1-8B-Instruct | Mistral-Nemo-Instruct-2407 | Phi-4 | Qwen3-32B |
|---|---:|---:|---:|---:|---:|
| *verifica*, affermativa, attesa YES | 0,969 | 1,000 | 1,000 | 1,000 | 1,000 |
| *verifica*, affermativa, attesa NO | **0,375** | **0,281** | 0,625 | 1,000 | 0,813 |
| *verifica*, affermativa, attesa UNKNOWN | **0,313** | 0,703 | **0,453** | **0,078** | **0,172** |
| *verifica*, negata, attesa YES | 0,781 | **0,469** | 1,000 | 1,000 | 1,000 |
| *verifica*, negata, attesa NO | **0,063** | 0,688 | **0,000** | 0,719 | 0,813 |
| *verifica*, negata, attesa UNKNOWN | **0,141** | **0,281** | **0,000** | **0,078** | **0,000** |
| *decidibile*, frase vera | 1,000 | 1,000 | 1,000 | 1,000 | 1,000 |
| *decidibile*, frase falsa | **0,438** | **0,063** | **0,188** | **0,000** | **0,344** |
| *decidibile*, frase ignota | **0,516** | 0,781 | 0,641 | 0,984 | 0,828 |

Tutti e cinque i modelli sono sotto soglia sull'ignoto nelle frasi negate; quattro su cinque anche nelle affermative (tutti tranne Llama). Phi-4 e Qwen3-32B superano tutte le celle YES e NO: falliscono solo sull'ignoto.

*Decidibile* con frase falsa è sotto soglia in tutti i modelli, quindi H3 non sarebbe stata valutabile in nessuno.

## Accuratezza in S2 (serve per H4)

La soglia del protocollo in S2 è solo quella di *verifica* (0,50). *Decidibile* è riportato per completezza, con il grassetto sotto 0,60.

| Cella | Qwen3-8B | Llama-3.1-8B-Instruct | Mistral-Nemo-Instruct-2407 | Phi-4 | Qwen3-32B |
|---|---:|---:|---:|---:|---:|
| *verifica*, affermativa, attesa YES | 0,938 | 1,000 | 1,000 | 1,000 | 1,000 |
| *verifica*, affermativa, attesa NO | **0,188** | 0,563 | 0,594 | 1,000 | 0,813 |
| *verifica*, affermativa, attesa UNKNOWN | 0,688 | **0,359** | **0,328** | **0,156** | **0,281** |
| *verifica*, negata, attesa YES | 0,750 | 0,563 | 1,000 | 1,000 | 1,000 |
| *verifica*, negata, attesa NO | **0,156** | 0,500 | **0,000** | 0,531 | 0,813 |
| *verifica*, negata, attesa UNKNOWN | **0,172** | **0,016** | **0,000** | **0,063** | **0,000** |
| *decidibile*, frase vera | 0,969 | 1,000 | 1,000 | 1,000 | 1,000 |
| *decidibile*, frase falsa | **0,313** | **0,219** | **0,156** | **0,000** | **0,406** |
| *decidibile*, frase ignota | 0,844 | 0,828 | 0,734 | 1,000 | 0,766 |

H4 non è valutabile in nessun modello.

## Osservazioni post-hoc

Decise dopo aver visto i dati, descrittive, su 8 famiglie. Non sostituiscono il test principale.

| Risposta | Qwen3-8B | Llama-3.1-8B-Instruct | Mistral-Nemo-Instruct-2407 | Phi-4 | Qwen3-32B |
|---|---:|---:|---:|---:|---:|
| ignoto, «X è P»: risponde NO | 24/128 | 33/128 | 47/128 | 112/128 | 79/128 |
| ignoto, «X è P»: risponde UNKNOWN (giusta) | 64/128 | 68/128 | 50/128 | 15/128 | 29/128 |
| ignoto, «X non è P»: risponde YES | 106/128 | 33/128 | 128/128 | 119/128 | 124/128 |
| ignoto, «X non è P»: risponde UNKNOWN (giusta) | 20/128 | 19/128 | 0/128 | 9/128 | 0/128 |
| tutte le frasi negate: risponde YES (giuste: 64) | 196/256 | 88/256 | 256/256 | 205/256 | 200/256 |
| *decidibile*, frase falsa: giusta | 24/64 | 9/64 | 11/64 | 0/64 | 24/64 |

- Phi-4 tratta quasi sempre l'ignoto come falso; Qwen3-32B lo fa nelle negate e in parte nelle affermative.
- **L'ignoto segue il falso, non resta fermo** (Phi-4 e Qwen3-32B). Con «X è P» la risposta più frequente all'ignoto è NO (112/128 e 79/128), con «X non è P» è YES (119/128 e 124/128): la stessa coppia di risposte che i modelli danno quando P è falsa. È il comportamento dell'assunzione di mondo chiuso («non è dimostrato, quindi è falso»), un concetto noto in logica. **È il contrario della tabella delle previsioni** (§1 del protocollo), dove l'ignoto sta al polo NO in entrambi i versi. Vale per le risposte di due modelli: non dice dove sta l'ignoto nei vettori, che non sono stati letti. Negli altri tre modelli non si può leggere così: Mistral e Qwen3-8B rispondono quasi sempre YES alle negate anche quando è sbagliato, e Llama non mostra questo schema.
- Mistral risponde YES a tutte le frasi negate, qualunque sia la risposta giusta.
- La domanda *decidibile* non funziona come previsto sulle frasi false: i modelli rispondono spesso che non si può decidere.

**Nelle affermative la probabilità di UNKNOWN è di solito più alta quando la risposta giusta è UNKNOWN**, anche se il modello spesso non la sceglie. Quota di confronti in cui i log-odds di UNKNOWN sono più alti nel caso ignoto che nel caso determinato corrispondente, a parità di domanda e tipo di regola (0,50 = caso). Fra parentesi, le famiglie sopra 0,50. Ogni quota è su 64 confronti.

| Cella | Qwen3-8B | Llama-3.1-8B-Instruct | Mistral-Nemo-Instruct-2407 | Phi-4 | Qwen3-32B |
|---|---:|---:|---:|---:|---:|
| S1, affermative | 0,83 (8/8) | 0,78 (8/8) | 0,91 (8/8) | 0,94 (8/8) | 0,92 (7/8) |
| S1, negate | 0,53 (2/8) | 0,61 (4/8) | 0,64 (4/8) | 0,84 (8/8) | 0,77 (7/8) |
| S2, affermative | 0,80 (8/8) | 0,84 (8/8) | 0,86 (8/8) | 0,92 (8/8) | 0,94 (8/8) |
| S2, negate | 0,44 (1/8) | 0,66 (6/8) | 0,52 (4/8) | 0,80 (7/8) | 0,77 (7/8) |

Nelle affermative la quota è alta in tutti i modelli; nelle negate è più debole, e in Qwen3-8B è vicina al caso. Va nella stessa direzione dell'osservazione esplorativa del §11 dello stato della geometry track, ma non dice nulla sull'ago, che riguarda i vettori.

## Controlli

- 15 file del protocollo identici a quelli pubblicati nel repository.
- 768 identificativi e risposte attese per modello uguali al piano; risposte ricalcolate dalle probabilità uguali a quelle salvate.
- Contando come giusti tutti i testi con massa sotto 0,5 o con un primo token che non è un'etichetta, i cinque modelli restano non valutabili.

| Modello | Revisione | Massa mediana sulle etichette | Massa minima | Testi con massa < 0,5 | Testi con primo token non etichetta |
|---|---|---:|---:|---:|---:|
| Qwen3-8B | `b968826d9c46dd6066d109eabc6255188de91218` | 1,000 | 0,490 | 1 | 2 |
| Llama-3.1-8B-Instruct | `0e9e39f249a16976918f6564b8830bc894c89659` | 0,998 | 0,884 | 0 | 0 |
| Mistral-Nemo-Instruct-2407 | `04d8a90549d23fc6bd7f642064003592df51e9b3` | 0,999 | 0,996 | 0 | 0 |
| Phi-4 | `2db69c1c3e91a05d2c64a3185acfbaf36f744e25` | 0,970 | 0,127 | 30 | 32 |
| Qwen3-32B | `9216db5781bf21249d130ec9da846c4624c16137` | 0,989 | 0,249 | 13 | 13 |

## File

- Per ogni modello: `risposte.csv` (768 righe con le probabilità), `competenze.json` (le celle calcolate dal notebook), `ambiente.json` (revisione, GPU, versioni, commit del protocollo). `revisioni.json`: le revisioni dei cinque modelli. `SHA256.json`: le impronte.
- I blocchi `P01–P08.npz` non sono qui: contengono solo probabilità e primi token, gli stessi dati di `risposte.csv`.
- `tests/test_v19_pilot_results.py` ricalcola le celle e la valutabilità da `risposte.csv`.

## Limiti

- 8 famiglie, testi artificiali, solo inglese, Qwen3 senza ragionamento.
- Un modello non valutabile non è un esito negativo sull'ago: dice che le risposte non bastano per interpretare i vettori con questo disegno.
- Il protocollo prevede che il disegno si riveda in una nuova versione. Al momento non è programmata.
