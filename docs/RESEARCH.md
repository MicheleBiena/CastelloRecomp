# Ricerca: risultati e limiti

Data: 2026-11-29. Analisi statica di `C:\RetroPC\CASTELO`; 1.613 file, 75 movie, 1.287 file audio e 246 PCT. ISO SHA-256 `645359ac53edab08ca2d2e5c92d8520af44cb4bc0ff3cbd1546cc0420a306842`. L'elenco ISO ottenuto con tar coincide con la directory per nomi case-insensitive; contenuti, attributi, eventuali viste alternative del filesystem e directory vuote non sono verificati.

## Director

Il projector contiene stringhe `Director Player 5.0` e `Macromedia Director 5.0.1`: forte identificazione del runtime, non il 4.0 indicato dal template INI. Tutti i 75 movie esterni hanno VWCF con campo versione 0x04c1, nell'intervallo Director 5 secondo [i limiti nel sorgente ScummVM](https://github.com/scummvm/scummvm/blob/master/engines/director/types.h); questo non prova una specifica sottoversione editor. I contenitori sono 44 RIFX/MV93 e 31 XFIR/39VM. Le 75 mappe sono leggibili e le loro voci valide corrispondono agli header senza errori di confine. Tra le voci: 3.280 Lscr totali, Lctx, Lnam, VWSC, CASt, BITD, CLUT: evidenza di struttura di script, score, cast, bitmap e palette, non prova di decompilazione o recupero completo. Necessario interpretare relazioni, contenuti, eventi, frame e XObjects; nessuna equivalenza funzionale è stata dimostrata.

Il projector NE importa KERNEL, USER, GDI, KEYBOARD, WIN87EM, COMMDLG, MMSYSTEM, SHELL. Il riferimento al contenitore finale permette di estrarre 22.862 byte di movie incorporato; la mappa contiene offset assoluti nel projector, quindi la sola estrazione grezza NON produce un movie autonomo verificato. Non confondere occorrenze di firme interne con header validi. I file Macintosh non sono identificati oltre al nome.

## Strumenti esistenti

[ScummVM Director](https://github.com/scummvm/scummvm/tree/master/engines/director) tratta Director 5 e presenta supporto a parser, Lingo, score e palette. Ricerca per titoli e `castelo`/`castello` nella [tabella di detection](https://raw.githubusercontent.com/scummvm/scummvm/master/engines/director/detection_tables.h) senza corrispondenza; non è una verifica esaustiva per alias o varianti. ScummVM non era nel PATH: nessun test di avvio, detection o compatibilità effettiva. Prima provare un build recente e raccogliere log per identificare detection, caricamento, Lingo e dipendenze. Engine GPL-3.0-or-later; valutare conseguenze prima di distribuire modifiche.

[ProjectorRays](https://github.com/ProjectorRays/ProjectorRays) documenta decompilazione e ricostruzione di file modificabili, licenza MPL-2.0; README non specifica con precisione copertura Director 5, non è installato e non è stato eseguito. Non presumere che tutti i 3.280 chunk siano decompilabili. [LibreShockwave](https://github.com/LibreShockwave/LibreShockwave), [DirectorCastRipper](https://github.com/n0samu/DirectorCastRipper) e [director-files-extract](https://github.com/n0samu/director-files-extract) meritano prove comparative e verifica licenze/versioni. [unpacker.py](https://github.com/59de44955ebd/unpacker.py) è un candidato, ma nessuna compatibilità con questo projector è stata dimostrata. Nessun codice esterno è stato integrato.

[DirPlayer](https://github.com/igorlira/dirplayer-rs) è un emulatore Shockwave Rust GPL-3.0 con applicazione standalone e debugger; la copertura del nostro Director 5, Lingo, audio e projector non è verificata. Non dedurre compatibilità dal linguaggio. Non sono stati rilevati tool di runtime/extractor disponibili nel PATH; non è stato scaricato né eseguito alcun runtime terzo.

## Ulteriori incognite

Riferimenti letterali SUONI/ITA/ENG rilevati nei 75 file (ricerca grezza, possibili falsi positivi); selezione lingua e XObjects non interpretati. Audio portoghese/inglese è riferito dall'utente, non verificato con ascolto; non è dimostrato che ITA derivi da una precedente edizione italiana. Nessuna trascrizione. Vedi LOCALIZATION.md. Non sono stati confrontati screenshot, output, puzzle o fedeltà con l'ambiente legacy.
