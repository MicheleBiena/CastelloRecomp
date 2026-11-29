# Architettura: scelta di lavoro

ScummVM Director in C++ è la strada preferita: la versione Windows x64 2026.4.0 carica il projector e, secondo il riscontro interattivo dell'utente, il gioco sembra pienamente funzionante. I log confermano diversi passaggi tra scene e l'accesso a GIOCO5. Mancano una prova completa, la verifica dei due riferimenti audio falliti e il confronto con la reference DOSBox-X. Il rilevamento corrente è generico: valutare una voce dedicata e un contributo upstream senza dati proprietari. Il codice ScummVM è GPL-3.0-or-later; documentare gli obblighi prima di distribuire derivati.

| Strategia | Vantaggio | Limite |
|---|---|---|
| ScummVM C++ | runtime originale reimplementato, esecuzione interattiva già osservata, upstream | copertura e fedeltà complete da verificare; GPL |
| ProjectorRays e altri | 2.952 script decompilati per ricerca | correttezza e completezza non dimostrate; non è un runtime |
| Estrarre projector | accesso ai dati incorporati | offset assoluti; serve comunque un runtime |
| DirPlayer Rust | VM e debugger esistenti | compatibilità del gioco non verificata; GPL-3.0 |
| Engine dedicato Rust/C++ | controllo e dipendenze selezionabili | molto lavoro aggiuntivo, fedeltà incerta |

La preferenza per Rust non giustifica la riscrittura di un runtime quando quello C++ già esistente esegue il titolo. Un engine indipendente resta un'opzione solo se test o requisiti dimostrano limiti sostanziali di ScummVM. Prestazioni, distribuzione, localizzazione futura e obblighi delle dipendenze devono ancora essere valutati.
