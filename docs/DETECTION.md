# Dati per una futura detection ScummVM

Questa è ricerca preparatoria, non una patch upstream né una dichiarazione di supporto completo. ScummVM 2026.4.0 ha riconosciuto la copia con `director-win-fallback` e segnalato projector 5.0.1r26, profilo D5.00/Windows. Il caricamento e diverse interazioni sono stati provati; la compatibilità totale resta da dimostrare.

## Identificatori osservati

Le impronte sono calcolate sulla copia originale dell'edizione portoghese disponibile; non identificano necessariamente tutte le edizioni linguistiche e non autorizzano a ridistribuire i file. Il valore MD5 serve esclusivamente alla compatibilità con il detector e non sostituisce SHA-256 per il controllo d'integrità.

| File relativo al CD | Dimensione | MD5 ultimi 5.000 byte | SHA-256 intero |
|---|---:|---|---|
| `CASTELO.EXE` | 946343 | `e332843c6d359c12edbeb18819ba7fde` | `cbd8d80c60872e4f3f34283690d47bab90770da38d4c154676680f425fb794a7` |
| `CASTELLO/SCELTA.DIR` | 445340 | `ac918ed289e2405d71f56beda3014d66` | `e06e9e03d21645ae9a942584c4475920a156adce5adf816fe6b0eeea0f3e23a6` |

Il primo MD5 coincide con il valore `t:` stampato dal fallback ScummVM. Il secondo file è un possibile controllo aggiuntivo, non una garanzia di unicità: varianti con differenze solo nell'audio potrebbero condividere entrambi i file. Prima di proporre una detection, confrontare altre copie e verificare come rappresentare la scelta interna di inglese/portoghese senza attribuire erroneamente una sola lingua. La futura edizione italiana richiede identificazione indipendente.

La [tabella Director di ScummVM 2026.4.0](https://github.com/scummvm/scummvm/blob/v2026.4.0/engines/director/detection_tables.h) prevede detection multi-file e modalità tail MD5. Il detector è parte di ScummVM, GPL-3.0-or-later; nessun suo codice è stato incorporato qui.

## Esperimento locale del 30 novembre 2026

Su una copia locale del sorgente ufficiale 2026.4.0, commit `7d2709da5136866589f7602f5f5a7b17de03420e`, è stata compilata in WSL una build Linux con backend `null`, limitata a Director. Prima della modifica, `--detect` ha restituito `director:director` e `director-win-fallback`. Una voce sperimentale usa i due file della tabella, tail MD5, dimensioni, Windows, versione Director 500 e lingua `UNK_LANG`; l'ID provvisorio è `dentrostcastle`, il titolo visualizzato `Dentro il Castello`. Nome, ID e rappresentazione della lingua richiedono ancora revisione prima di qualsiasi proposta upstream.

La build modificata riconosce come `director:dentrostcastle` sia una cartella di prova contenente i due file invariati, sia la copia Lingo sperimentale. La scansione della sottocartella funziona senza aggiungere un glob generale: Director usa percorsi completi e il detector ricava le sottocartelle dalle voci. Queste prove riguardano la detection, non la riproduzione grafica, l'audio o un eseguibile Windows modificato.

Nel controllo negativo è stato alterato l'ultimo byte di una **copia** di `SCELTA.DIR`. ScummVM segnala la variante come sconosciuta e mostra sia la corrispondenza parziale con l'ID sperimentale sia il fallback generico. Director consente varianti sconosciute: la seconda impronta distingue quindi la corrispondenza esatta, ma non impedisce da sola la comparsa del titolo fra i risultati. I log sono in `reports/scummvm-detection-trial.txt`, ignorati da Git. L'esperimento non dimostra l'unicità dell'edizione né la compatibilità completa e non è stato inviato upstream.

## Riproduzione

```powershell
python tools/scummvm_fingerprint.py --files "C:\RetroPC\CASTELO\CASTELO.EXE" "C:\RetroPC\CASTELO\CASTELLO\SCELTA.DIR" --output reports/scummvm-fingerprint.json
```

Il report è locale e ignorato da Git. Lo strumento non altera gli input e accetta output soltanto all'interno del progetto.
