# Pipeline asset

Le procedure attuali sono analisi, non una pipeline di esportazione completa. Vedi README per comandi. `inventory.py` legge sorgenti, calcola hash e metadati, e rigenera report; `compare_iso.py` confronta nomi usando tar, non byte; `extract_projector.py` estrae il segmento incorporato in work, con SHA-256 e offset. Gli offset interni del segmento non sono rilocati e non si garantisce che sia apribile autonomamente. Non è stata estratta grafica o audio convertito.

Pipeline futura: manifest sorgente con hash e offset, conservare originali, usare esportazioni lossless, mantenere indici e palette separatamente, registrare versione e parametri degli strumenti. Mai scrivere nelle sorgenti. Non distribuire output proprietari. Il processo di importazione delle future lingue deve usare metadati espliciti; nessuna conversione audio lossy o sintesi.

## Prove di runtime e decompilazione

Usare copie dei dati in `work`, mai i file originali come cartella del runtime. In questi esempi i binari ufficiali sono già stati scaricati localmente; sostituire i percorsi se necessario. Tutti gli output sono proprietari e ignorati da Git.

```powershell
python tools/run_projectorrays.py --source "C:\RetroPC\CASTELO\CASTELLO" --rays "third_party\downloads\projectorrays-0.2.0.exe" --work "work\rays\nuova-prova"
python tools/scummvm_smoke.py --scummvm "third_party\scummvm\scummvm-2026.4.0-win32-x86_64\scummvm.exe" --game-copy "work\scummvm\game" --work "work\scummvm\nuova-prova" --video windows --seconds 12
```

Creare prima `work/scummvm/game` come copia isolata completa del CD. Il backend Windows è stato riprodotto con `--video windows` e finestra nascosta; la prova SDL dummy è instabile nell'ambiente e una terminazione al timeout non prova da sola un caricamento riuscito. Usare una nuova directory di output per ogni prova ProjectorRays, altrimenti file di una prova precedente possono alterare i conteggi. Le versioni e gli hash sono in RESEARCH.md.

Per acquisire frame locali, aggiungere `--capture-frames`: produce molti PNG proprietari nella directory `work` indicata. Per investigare un movie senza seguire il flusso normale, aggiungere `--start-movie CASTELLO/GRILLOX.DIR`; l'avvio diretto non inizializza necessariamente lo stato impostato dai movie precedenti. Il successo del wrapper indica solo il riscontro del marker nei log, non fedeltà o interattività.

Per un test interattivo sul computer Windows, dalla radice del progetto eseguire `powershell -ExecutionPolicy Bypass -File tools/launch_scummvm.ps1`. Il comando usa la copia in `work/scummvm/game`, apre ScummVM con audio reale e salva configurazione, salvataggi e screenshot in `work/scummvm/interactive`; i log si trovano in una sottocartella distinta `sessions/<data-id>/` per ogni avvio. Le cartelle sorgenti originali non vengono usate. Selezionare una lingua, annotare schermata, suoni e problemi; Alt+S salva uno screenshot. Il launcher è stato provato in modalità automatica con audio e video virtuali, ma non interattivamente dall'agente.

Verifica byte per byte basata su SHA-256 della vista ISO: `python tools/compare_iso_contents.py --iso "C:\RetroPC\Castelo.iso" --source "C:\RetroPC\CASTELO" --output reports/iso-contents.json`. Non modifica sorgenti, richiede `tar` libarchive e scrive solo il report.

Audit dei percorsi assoluti, dopo la decompilazione locale: `python tools/audit_lingo_paths.py --scripts work/rays/repro/output --source "C:\RetroPC\CASTELO" --output reports/absolute-audio-paths.json`. Non pubblicare i log o gli script proprietari.

Per diagnostica audio riproducibile: `powershell -ExecutionPolicy Bypass -File tools/launch_scummvm.ps1 -AudioDiagnostics -Work work/scummvm/audio-diagnostics`. Tracce dettagliate e log sono salvati localmente in quella directory e possono crescere rapidamente; non includerli in Git. Non eseguire il gioco direttamente dal CD originale.

Per la build Windows sperimentale locale con sostituzione degli handler in memoria, se già compilata in `work/scummvm-win-build`, avviare dalla radice:

```powershell
powershell -ExecutionPolicy Bypass -File tools/launch_scummvm.ps1 -ScummVM work/scummvm-win-build/scummvm-v2.exe -GameCopy work/scummvm/game -Work work/scummvm/runtime-trial-v2-interactive -GameId director:dentrostcastle -AudioDiagnostics
```

Questa prova usa la copia dei dati non modificata e conserva configurazione e log separati dalla versione già testata. L'ID sperimentale è necessario per attivare le sostituzioni; il launcher continua a usare `director:director` se non viene specificato. La build è un prototipo locale con dipendenze opzionali ridotte, non una distribuzione pronta; vedi RESEARCH.md. All'avviso di supporto incompleto di ScummVM, confermare per procedere con la prova.

ScummVM dispone già di un menu accessibile durante il gioco con `Ctrl+F5`: in **Options** sono presenti impostazioni tra cui il volume. Vedi la [documentazione ufficiale](https://docs.scummvm.org/en/v2026.4.0/use_scummvm/the_launcher.html). L'efficacia dei singoli controlli con questa build e con il gioco resta da verificare; il codice Director usa il tipo effetti anche per gli stream audio di `playFile`, quindi non si può assumere una separazione indipendente tra musica, voci ed effetti.

La successiva build di laboratorio con PNG e FreeType, se già compilata localmente, si avvia con una configurazione separata:

```powershell
powershell -ExecutionPolicy Bypass -File tools/launch_scummvm.ps1 -ScummVM work/scummvm-win-png-build/scummvm.exe -GameCopy work/scummvm/game -Work work/scummvm/runtime-font-interactive -GameId director:dentrostcastle -AudioDiagnostics
```

È una prova separata: la versione precedente rimane disponibile. Prima di questa build, gli screenshot diagnostici non erano supportati; con PNG attivo sono stati effettuati solo i confronti limitati descritti in RESEARCH.md. L'utente ha confermato il suono del gatto e la leggibilità del menu; non è una verifica completa dell'audio o della grafica.

Per ricreare un esperimento isolato di risoluzione del suono del gatto: `python tools/prepare_cat_probe.py --source "C:\RetroPC\CASTELO" --workspace work --target work/scummvm/cat-probe/game --manifest work/scummvm/cat-probe/manifest.json`. Usare una nuova destinazione vuota: lo script non sovrascrive una destinazione esistente e non aggiunge l'alias se ENG e ITA non sono identici. L'esperimento duplica localmente il CD per isolarsi dalla sessione in corso, non altera le sorgenti e resta fuori Git. Avvio: `powershell -ExecutionPolicy Bypass -File tools/launch_scummvm.ps1 -GameCopy work/scummvm/cat-probe/game -Work work/scummvm/cat-probe/logs -AudioDiagnostics`.

Il launcher interattivo usa OpenGL per default; `-GraphicsMode surfacesdl` seleziona il backend software. È stata osservata una inizializzazione intermittente fallita di quest'ultimo (`SDL_BlitSurface failed`), quindi la soluzione OpenGL richiede comunque verifica sull'interfaccia dell'utente.

Esperimento alternativo senza alias audio: `python tools/prepare_lingo_probe.py --source "C:\RetroPC\CASTELO" --workspace work --target work/scummvm/lingo-probe/game --manifest work/scummvm/lingo-probe/manifest.json`. Richiede una destinazione nuova e riconosce soltanto gli hash specificati; crea una copia completa isolata e modifica otto handler, senza scrivere sulle sorgenti. Non è una patch di produzione né è testata su altre edizioni. Avviare con `powershell -ExecutionPolicy Bypass -File tools/launch_scummvm.ps1 -GameCopy work/scummvm/lingo-probe/game -Work work/scummvm/lingo-probe/interactive -AudioDiagnostics`.

Dopo aver preparato la copia Lingo, verificarne tutti i file con `python tools/verify_lingo_probe.py --source "C:\RetroPC\CASTELO" --candidate work/scummvm/lingo-probe/game`. Per riassumere un log diagnostico locale: `python tools/analyze_audio_log.py --log work/scummvm/lingo-probe/en-figure/scummvm.log --output reports/audio-en-figure.json`. Un percorso risolto nel log non è da solo prova che il suono sia stato ascoltato.

Per investigare uno sprite a frame specifici senza azioni dell'utente: `python tools/scummvm_score_scan.py --scummvm third_party/scummvm/scummvm-2026.4.0-win32-x86_64/scummvm.exe --game-copy work/scummvm/lingo-probe/game --work work/scummvm/lingo-probe/scan-esempio --movie CASTELLO/SCENA2A.DIR --frames 1 901 --script-ids 183 278`. L'output deve essere una directory nuova. Gli avvii diretti saltano stato e palette, non sono test di gameplay; i log devono restare locali.

Da questa versione il launcher conserva ogni nuovo avvio in una directory distinta `sessions/<data-id>/` sotto la directory `-Work`: `scummvm.log`, `stdout.log` e `stderr.log` non vengono sovrascritti da avvii successivi. Le sessioni anteriori usavano file direttamente in `-Work`. Tutti questi log rimangono locali. Per confrontare i dump ProjectorRays preparati nei percorsi di ricerca: `python tools/compare_decompiled.py --original work/rays/repro/output --modified work/scummvm/lingo-probe/decompiled`.

Per il confronto statico dei decompilati delle varianti: `python tools/compare_script_variants.py --scripts work/rays/repro/output`. Il programma confronta i file locali senza esportarne il contenuto; ripetere con `--scripts work/scummvm/lingo-probe/decompiled` per la copia modificata.

Per costruire il grafo statico parziale dai dump locali: `python tools/build_movie_graph.py --scripts work/rays/repro/output --source "C:\RetroPC\CASTELO" --output reports/movie-graph.json`. Le destinazioni dinamiche e il significato dei collegamenti non sono verificati; il report resta locale.

Per ripulire periodicamente i frame intermedi rigenerabili: `python tools/prune_frames.py` elenca il totale senza modifiche; `python tools/prune_frames.py --apply` rimuove solo frame intermedi automatici in `work/scummvm/**/dumps`, preservando estremi, riferimenti, log e screenshot utente. Non elimina copie del gioco o sorgenti.

La copia cat-only e gli input duplicati del primo passaggio ProjectorRays sono stati rimossi dopo confronto degli hash; si conservano i manifest e i risultati. Possono essere rigenerati con i rispettivi strumenti in nuove directory di lavoro. La copia Lingo usata per il gioco è stata ricontrollata dopo la pulizia.
