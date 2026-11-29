# Dati per una futura detection ScummVM

Questa è ricerca preparatoria, non una patch upstream né una dichiarazione di supporto completo. ScummVM 2026.4.0 ha riconosciuto la copia con `director-win-fallback` e segnalato projector 5.0.1r26, profilo D5.00/Windows. Il caricamento e diverse interazioni sono stati provati; la compatibilità totale resta da dimostrare.

## Identificatori osservati

Le impronte sono calcolate sulla copia originale dell'edizione portoghese disponibile; non identificano necessariamente tutte le edizioni linguistiche e non autorizzano a ridistribuire i file. Il valore MD5 serve esclusivamente alla compatibilità con il detector e non sostituisce SHA-256 per il controllo d'integrità.

| File relativo al CD | Dimensione | MD5 ultimi 5.000 byte | SHA-256 intero |
|---|---:|---|---|
| `CASTELO.EXE` | 946343 | `e332843c6d359c12edbeb18819ba7fde` | `cbd8d80c60872e4f3f34283690d47bab90770da38d4c154676680f425fb794a7` |
| `CASTELLO/SCELTA.DIR` | 445340 | `ac918ed289e2405d71f56beda3014d66` | `e06e9e03d21645ae9a942584c4475920a156adce5adf816fe6b0eeea0f3e23a6` |

Il primo MD5 coincide con il valore `t:` stampato dal fallback ScummVM. Il secondo file è un possibile controllo aggiuntivo, non una garanzia di unicità: varianti con differenze solo nell'audio potrebbero condividere entrambi i file. Prima di proporre una detection, confrontare altre copie e verificare come rappresentare la scelta interna di inglese/portoghese senza attribuire erroneamente una sola lingua. La futura edizione italiana richiede identificazione indipendente.

La [tabella Director di ScummVM 2026.4.0](https://github.com/scummvm/scummvm/blob/v2026.4.0/engines/director/detection_tables.h) prevede detection multi-file e modalità tail MD5. Il detector è parte di ScummVM, GPL-3.0-or-later; nessun suo codice è stato incorporato qui. Versione, flag, nome/ID, percorso del secondo file e impatto della patch Lingo devono essere verificati su una build modificata prima di proporre un contributo.

## Riproduzione

```powershell
python tools/scummvm_fingerprint.py --files "C:\RetroPC\CASTELO\CASTELO.EXE" "C:\RetroPC\CASTELO\CASTELLO\SCELTA.DIR" --output reports/scummvm-fingerprint.json
```

Il report è locale e ignorato da Git. Lo strumento non altera gli input e accetta output soltanto all'interno del progetto.
