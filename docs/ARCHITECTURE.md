# Architettura: decisione provvisoria

La prima prova consigliata è ScummVM Director su Windows x64 con una build identificata, logging e una detection o configurazione sperimentale per questa copia. Ha già componenti pertinenti a Director 5; la quantità di lavoro, il supporto al projector Win16 incorporato, XObjects, audio e comportamento non sono ancora misurati. Se funziona, cercare un contributo upstream riproducibile senza allegare dati protetti. GPL-3.0-or-later influenza la distribuzione del codice derivato.

| Strategia | Beneficio | Incognita / costo |
|---|---|---|
| ScummVM C++ | runtime e Lingo esistenti; possibile upstream, Windows x64 | compatibilità del titolo e GPL da verificare |
| ProjectorRays / altri | potenziale recupero script e cast per studio | nessuna prova sui file; non è un runtime completo |
| Estrarre projector | startup e metadati recuperabili | offset assoluti; non elimina necessità di runtime |
| DirPlayer Rust | VM e debugger esistenti | Director 5 e questo formato non verificati; GPL-3.0 |
| Engine dedicato Rust/C++ | controllo e dipendenze selezionabili | costo e fedeltà ignoti, serve interpretare timeline, Lingo e asset |

Rust è preferibile solo se i test dimostrano vantaggio pratico per un engine indipendente; C++ con ScummVM potrebbe riutilizzare molto più comportamento esistente. Prestazioni, licenze delle dipendenze, packaging e localizzazione sono da misurare. Nessun confronto di funzionalità garantisce avvio o fedeltà. Non implementare un engine definitivo finché il test runtime non chiarisce gli ostacoli.
