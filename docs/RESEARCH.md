# Ricerca: risultati e limiti

Data: 2026-11-29. Analisi statica di `C:\RetroPC\CASTELO`; 1.613 file, 75 movie, 1.287 file audio e 246 PCT. ISO SHA-256 `645359ac53edab08ca2d2e5c92d8520af44cb4bc0ff3cbd1546cc0420a306842`. L'elenco ISO ottenuto con tar coincide con la directory per nomi case-insensitive; contenuti, attributi, eventuali viste alternative del filesystem e directory vuote non sono verificati.

## Director

Il projector contiene stringhe `Director Player 5.0` e `Macromedia Director 5.0.1`: forte identificazione del runtime, non il 4.0 indicato dal template INI. Tutti i 75 movie esterni hanno VWCF con campo versione 0x04c1, nell'intervallo Director 5 secondo [i limiti nel sorgente ScummVM](https://github.com/scummvm/scummvm/blob/master/engines/director/types.h); questo non prova una specifica sottoversione editor. I contenitori sono 44 RIFX/MV93 e 31 XFIR/39VM. Le 75 mappe sono leggibili e le loro voci valide corrispondono agli header senza errori di confine. Tra le voci: 3.280 Lscr totali, Lctx, Lnam, VWSC, CASt, BITD, CLUT: evidenza di struttura di script, score, cast, bitmap e palette, non prova di decompilazione o recupero completo. Necessario interpretare relazioni, contenuti, eventi, frame e XObjects; nessuna equivalenza funzionale è stata dimostrata.

Il projector NE importa KERNEL, USER, GDI, KEYBOARD, WIN87EM, COMMDLG, MMSYSTEM, SHELL. Il riferimento al contenitore finale permette di estrarre 22.862 byte di movie incorporato; la mappa contiene offset assoluti nel projector, quindi la sola estrazione grezza NON produce un movie autonomo verificato. Non confondere occorrenze di firme interne con header validi. I file Macintosh non sono identificati oltre al nome.

## Strumenti esistenti

[ScummVM Director](https://github.com/scummvm/scummvm/tree/master/engines/director) tratta Director 5 e presenta supporto a parser, Lingo, score e palette. Ricerca per titoli e `castelo`/`castello` nella [tabella di detection](https://raw.githubusercontent.com/scummvm/scummvm/master/engines/director/detection_tables.h) senza corrispondenza; non è una verifica esaustiva per alias o varianti. ScummVM non era inizialmente nel PATH; le prove successive con la build 2026.4.0 sono descritte sotto e nel registro di validazione. Engine GPL-3.0-or-later; valutare conseguenze prima di distribuire modifiche.

[ProjectorRays](https://github.com/ProjectorRays/ProjectorRays) documenta decompilazione e ricostruzione di file modificabili, licenza MPL-2.0; Il README non specifica con precisione la copertura Director 5; la release 0.2.0 è stata provata sui movie di questa copia, come documentato sotto. Non presumere che tutti i 3.280 chunk siano decompilabili. [LibreShockwave](https://github.com/LibreShockwave/LibreShockwave), [DirectorCastRipper](https://github.com/n0samu/DirectorCastRipper) e [director-files-extract](https://github.com/n0samu/director-files-extract) meritano prove comparative e verifica licenze/versioni. [unpacker.py](https://github.com/59de44955ebd/unpacker.py) è un candidato, ma nessuna compatibilità con questo projector è stata dimostrata. Nessun codice esterno è stato integrato.

[DirPlayer](https://github.com/igorlira/dirplayer-rs) è un emulatore Shockwave Rust GPL-3.0 con applicazione standalone e debugger; la copertura del nostro Director 5, Lingo, audio e projector non è verificata. Non dedurre compatibilità dal linguaggio. Gli strumenti di terze parti usati per le prove sono scaricati localmente in third_party, esclusa da Git.

## Ulteriori incognite

Riferimenti letterali SUONI/ITA/ENG rilevati nei 75 file (ricerca grezza, possibili falsi positivi); selezione lingua e XObjects non interpretati. Audio portoghese/inglese è riferito dall'utente, non verificato con ascolto; non è dimostrato che ITA derivi da una precedente edizione italiana. Nessuna trascrizione. Vedi LOCALIZATION.md. Non sono stati confrontati screenshot, output, puzzle o fedeltà con l'ambiente legacy.

## Prove del 2026-11-29

- ScummVM 2026.4.0 Windows x64, ZIP ufficiale SHA-256 `fb60cfc0828ed86ef24a60c04b9390676493ab85892d81c56d1de90367d56736`, coincidente con checksum pubblicato. `--detect` sulla copia isolata segnala `director-win-fallback`, Director 5.0.1r26 e variante sconosciuta, tail MD5 `e332843c6d359c12edbeb18819ba7fde` (non SHA-256 completo).
- Un'esecuzione headless con SDL dummy, audio dummy e `--gfx-mode=surfacesdl` ha caricato `CASTELO.EXE`, eseguito il movie iniziale e registrato il passaggio a `CASTELLO/SCELTA.DIR`, poi è stata interrotta al timeout di 8 secondi. Non abbiamo osservato output video/audio. Il log è locale `work/scummvm/run.log`. Le ripetizioni sono instabili: alcune non raggiungono il movie e producono `SDL_BlitSurface failed`; non attribuire ancora l'errore al gioco. `tools/scummvm_smoke.py` segnala il successo solo quando il log contiene il caricamento di SCELTA, altrimenti ritorna errore. Prossimo passo: prova con vero backend video e input.
- ProjectorRays 0.2.0, release ufficiale, SHA-256 del binario `e9814428ee503cf129b6f5cff54524177b7bdd63201a9095d8d19433535c70db` (identificativo locale, non checksum ufficiale verificato). Su copie di tutti i 75 movie `--dump-scripts` è terminato con codice 0, producendo 2.952 `.ls` e 2.952 `.lasm`. Ciò non dimostra correttezza semantica né copertura di tutte le 3.280 voci Lscr; verificare eventuali contenuti vuoti, duplicati e bytecode non decompilato. Su `7PORTEX.DIR`, aggiungere `--dump-json` ha causato exit 0xc0000005 dopo output parziale; senza tale opzione i due campioni RIFX e XFIR funzionano. Output e script restano in work, fuori Git.
- Negli script decompilati di SCELTA, alcuni handler `mouseUp` assegnano a `versione` 1 o 2. Un handler del movie 7PORTEX usa `versione=1` per Suoni/Ita e `versione=2` per Suoni/Eng, scegliendo separatori Windows o Macintosh in base a machineType. È evidenza statica della selezione; non è un test di ascolto o equivalenza.

Una successiva prova con backend video Windows e finestra nascosta ha raggiunto di nuovo SCELTA.DIR; il wrapper con `--video windows` ha riprodotto il risultato (timeout dopo 12 secondi). Audio ancora dummy, nessuna osservazione di pixel o interazioni. I log sono in `work/scummvm/run-windows.log` e `work/scummvm/repro-win/`.

Controllo preliminare dei 2.952 `.ls`: 2.949 contengono un handler `on`, 3 sono vuoti; la ricerca semplice di indicatori testuali di opcode sconosciuti non ha trovato corrispondenze. Questa verifica non garantisce la correttezza della decompilazione. Nessuno dei 75 processi ha prodotto testo su stderr nel secondo passaggio.

## Verifica grafica

ScummVM 2026.4.0, backend Windows e audio dummy, debugflag `screenshot`: sono stati acquisiti frame locali 640×480 della transizione dal projector a SCELTA. Il frame di SCELTA mostra due pulsanti: Português ed English. Acquisizione con `tools/scummvm_smoke.py --video windows --capture-frames`; le immagini rimangono in `work` e non vanno pubblicate.

Avviando direttamente `CASTELLO/GRILLOX.DIR` con `--start-movie`, il renderer ha mostrato una sequenza che passa dal logo Porto Editora a vari personaggi medievali. I frame 100 e 300 differiscono: prova di avanzamento visivo, non di fedeltà del timing. Questo avvio diretto salta SCELTA e non dimostra la scelta della lingua o gli stati iniziali normali. Sono stati inviati messaggi mouse Win32 alla finestra di test, anche dopo la comparsa dei pulsanti: non si è osservato cambio scena. Il meccanismo di input automatico non è stato validato, quindi non è una prova di un difetto del gioco o di ScummVM. Sono necessari clic reali e confronto con DOSBox-X; audio ancora non verificato (driver dummy).

## Riscontro interattivo dell'utente

L'utente riferisce che il gioco sembra pienamente funzionante su ScummVM. Il log locale mostra caricamento di SCELTA, GRILLOY, SCENA1, SCENA2A, SCENA3, SCENA5, GAT, GIOSTRA e GIOCO5. Il controllo non equivale a un completamento esaustivo o a un confronto della fedeltà.

Il log riporta due fallimenti di apertura per i percorsi assoluti legacy `c:\castle\cd\scena2\doremifa.aif` e `c:\castle\cd\scena2\gatto.aif`. File omonimi sono presenti nelle cartelle ENG e ITA di SUONI/SCENA2; gli script decompilati contengono sia chiamate ai percorsi assoluti sia chiamate attraverso un gestore audio. Non si può ancora dedurre che i suoni manchino effettivamente: è necessario riprodurre le interazioni e confrontare l'audio con la reference. Non modificare le risorse originali.

## Audit ISO e percorsi audio

Il confronto SHA-256 in streaming di tutti i 1.613 file regolari dell'ISO rispetto ai file estratti ha dato 1.613 corrispondenze; nessun file locale supplementare. La prova usa la vista esposta dal tar/libarchive installato, non verifica viste alternative del filesystem o directory vuote. Dettagli in `reports/iso-contents.json`, ignorato da Git.

`tools/audit_lingo_paths.py` ha rilevato 8 occorrenze di 5 percorsi audio assoluti in SCENA2A, SCENA2B e SC2BDA5. Per i cinque nomi in SUONI/SCENA2, GATTO, API1, MAIALE e PORTA2B sono identici tra le directory di lingua; DOREMIFA differisce (ENG 3,718 s; ITA 3,406 s). Le corrispondenze per nome non provano che gli asset siano l'obiettivo originale dei percorsi assoluti. Gli script decompilati mostrano anche una chiamata su enterFrame tramite `suona`, che seleziona la cartella secondo la variabile `versione`. L'ordine degli eventi e l'audio effettivo sono da confrontare in esecuzione.

La lettura del [sorgente Director ScummVM](https://github.com/scummvm/scummvm/blob/master/engines/director/sound.cpp) mostra che `playFile` tenta di aprire il file, quindi ferma il canale prima di passare lo stream al mixer; questo è il comportamento del sorgente master consultato, da riconfermare per la build 2026.4.0. Non basta a dedurre se un altro handler riproduca successivamente il suono. Non è stata applicata alcuna patch.

## Diagnosi del gatto e prova isolata

L'utente riferisce assenza del suono. Il log diagnostico mostra due chiamate consecutive sul canale 2: prima il gestore localizzato risolve `SUONI/ENG/SCENA2/GATTO.AIF`, poi il vecchio percorso assoluto fallisce e il canale viene fermato. L'ordine osservato spiega il silenzio segnalato; non è ancora un confronto con il comportamento originale in DOSBox-X.

È stata preparata una copia sperimentale indipendente con `tools/prepare_cat_probe.py`, aggiungendo `SCENA2/GATTO.AIF` soltanto dopo aver verificato che le copie ENG e ITA sono identiche SHA-256 (`7956933ceb7d90351f5f9fdf0d58bb26a257d3e97266cfda0d732d6e54c2082e`). Una prova ScummVM di risoluzione generica del vecchio percorso ha trovato l'alias. Questo test ha usato il percorso come start-movie, non ha riprodotto audio né simulato il clic: la verifica interattiva dell'alias è ancora necessaria. Nessuna modifica ai dati originali; nessun alias per DOREMIFA, che varia con la lingua.

### Risultato interattivo alias gatto

L'utente riferisce che il suono del gatto si sente correttamente con la copia sperimentale. Il log della prova English conferma che il percorso localizzato viene risolto, poi il vecchio percorso viene risolto su `SCENA2/GATTO.AIF`; in tale prova non compare il precedente errore di apertura del gatto. La prova interessa questo effetto e questa copia, non conferma altri hotspot o le differenze rispetto a DOSBox-X. L'alias riavvia il file sul canale, quindi occorre controllare timing e comportamento della reference prima di considerarlo una correzione definitiva.

Nel codice [ScummVM Director](https://github.com/scummvm/scummvm/blob/master/engines/director/lingo/lingo-patcher.cpp) esistono meccanismi di patch per handler specifici del gioco; sono una pista per una correzione che mantenga la scelta della lingua, ma non sono stati provati o integrati qui. Non rimuovere chiamate dagli script senza verificare eventi e comportamento originale.

## Esperimento: eliminare la seconda chiamata audio

Per questa precisa copia portoghese è stata preparata una copia isolata con 8 handler modificati in SCENA2A, SCENA2B e SC2BDA5. Negli otto casi lo script originale passa prima a un frame che usa il gestore localizzato e poi, al ritorno, esegue una chiamata audio a un vecchio percorso assoluto. La prova sostituisce soltanto la seconda chiamata con la fine dell'handler; la selezione lingua continua a dipendere dal gioco. Questa è una correzione sperimentale, non un'affermazione sul comportamento in DOSBox-X.

Il tool `tools/prepare_lingo_probe.py` accetta solo i tre SHA-256 noti, verifica i confini della mmap, identificativi dei cast, struttura e impronta degli handler e i percorsi attesi prima di creare una nuova copia. Modifica 16 byte complessivi nei tre file, senza variare la lunghezza; produce un manifest locale con offset e hash. La struttura Lscr è stata studiata anche usando il [sorgente ProjectorRays 0.2.0](https://github.com/ProjectorRays/ProjectorRays/tree/v0.2.0/src/director), MPL-2.0; nessun codice del progetto esterno è stato copiato.

ProjectorRays ha riletto i tre movie modificati: nei confronti degli 8 script decompilati, l'unica riga rimossa è la seconda chiamata. ScummVM ha caricato la schermata iniziale e, con avvio diretto, tutti e tre i movie modificati. Un frame 640x480 di SCENA2A (numero 100) confrontato in RGB con la copia non modificata è identico; non dimostra identità degli altri frame. Test unitari: controlli su hash, byte previsti e rifiuto di dati non riconosciuti. Non sono ancora stati provati clic, suoni, entrambe le lingue o fedeltà al timing.

### Prova interattiva patch Lingo: inglese

L'utente riferisce che gli animali provati sembrano funzionare. Il log della prova mostra, tra gli altri, due chiamate localizzate per GATTO e una per MAIALE, con risoluzione ai file ENG, e non contiene fallimenti di apertura ai vecchi percorsi SCENA2. Sono apparsi anche caricamenti per mucca, cavallo e gallo; non tutti questi usano gli handler modificati. Non sono stati verificati in quella sessione API1, DOREMIFA o PORTA2B, né la lingua portoghese. Questa prova non sostituisce il confronto con la reference.

### Verifica portoghese e individuazione hotspot DOREMIFA

L'utente riferisce che sente tutti i suoni provati. Il log portoghese mostra risoluzione dei file da SUONI/ITA/SCENA2, inclusi GATTO e MAIALE, senza tentativi falliti sul vecchio percorso nella sessione. Non risultano ancora chiamate per DOREMIFA.

Un avvio diretto di SCENA2A con il canale ScummVM `images` al livello 5 ha associato lo score script 176, che richiama il percorso legacy DOREMIFA, allo sprite con bounding box (122, 213)-(140, 250) a 640x480: la figura nella finestra sulla sinistra del gatto nella schermata esterna. Lo start diretto non inizializza necessariamente la lingua, perciò identifica il bersaglio ma non verifica audio. In entrambe le lingue occorre cliccare quel punto passando dalla scelta normale e verificare il log e l'ascolto.

La prova interattiva sulla figura nella finestra ha confermato che l'utente sente il suono in portoghese; il log mostra la chiamata a DOREMIFA e la risoluzione di `CASTELLO/SUONI/ITA/SCENA2/DOREMIFA.AIF`, senza la successiva chiamata al vecchio percorso. La stessa interazione in inglese non è ancora stata verificata.

La stessa figura è stata provata dall'utente in inglese: il suono si sente e il log mostra `CASTELLO/SUONI/ENG/SCENA2/DOREMIFA.AIF`, diverso dalla versione portoghese, senza successiva chiamata al percorso assoluto. Le due lingue sono quindi verificate per questo hotspot nella copia sperimentale; rimane il confronto con DOSBox-X.

## Confronto con la reference e integrità della copia

L'utente ha confrontato gatto e figura nella finestra con la versione in DOSBox-X/Windows 3.1 e riferisce stesso suono e comportamento. Il test è un riscontro dell'utente su questi due hotspot, non su tutte le scene.

`tools/verify_lingo_probe.py` ha confrontato tutti i 1.613 file della copia con il CD: nessun file mancante, aggiuntivo o diverso oltre alle modifiche Lingo pianificate. Confrontando gli script decompilati dei tre movie si trovano 293 script in ciascuna versione, nessuna aggiunta o rimozione e soltanto gli 8 handler previsti differenti. Gli script e i log restano locali.

### Prova della porta

L'utente riferisce che la porta si apre con animazione e cigolio nella copia con patch. Il log della prova English contiene la chiamata al gestore localizzato e la risoluzione di `CASTELLO/SUONI/ENG/SCENA2/PORTA2B.AIF`; non risultano file audio non aperti nella sessione. La prova conferma l'interazione osservata, ma non ancora l'equivalenza rispetto a DOSBox-X né la variante SC2BDA5.

L'utente ha confrontato l'apertura della porta e il cigolio con DOSBox-X, riferendo comportamento identico. Il log della prova nativa conferma PORTA2B inglese. Non è ancora verificata la variante SC2BDA5.

### Localizzazione del controllo API1

Una scansione di 41 frame campionati di SCENA2A mediante ScummVM ha localizzato lo score script 183 (che richiama `api1.aif`) al frame di partenza 901 e successivi campioni fino a 976: bbox logico (42,264)-(95,295). Il marker `Grillo` inizia al frame 887; lo score script 278, che fa `go("grillo")`, è associato nella scena iniziale al pulsante della mascotte in alto a destra. Questo suggerisce di attivare la mascotte e cercare l'hotspot sopra la tettoia sinistra. Avvii diretti ai frame non ricostruiscono necessariamente palette o stato; il percorso e l'audio devono essere confermati interattivamente. Scansione riproducibile con `tools/scummvm_score_scan.py`; output e screenshot proprietari restano locali.

Nella sessione bee-check il log mostra che l'utente ha raggiunto SCENA2A: è la stessa scena del gatto già provata. L'indicazione precedente di cercare una nuova scena era ambigua. Al momento della verifica il pulsante della mascotte è in alto a destra; il possibile hotspot API1 nel frame Grillo si trova presso il tetto della tettoia sinistra. La sequenza dal gameplay normale non è ancora stata confermata.

### Prova delle api e timing

L'utente conferma che l'hotspot API funziona nella copia sperimentale: sente prima l'audio, poi vede partire le api, e il suono termina quando escono di scena. Non sa ancora se il ritardo sia presente nella reference. Il log mostra il passaggio a `api` e la risoluzione del file inglese `API1.AIF` alle 18:16:00 e il ritorno al frame `base` alle 18:16:06; i timestamp hanno precisione di un secondo. Il file AIFF originale ha durata circa 5,655 s. Questi dati sono compatibili con la durata riportata ma non dimostrano sincronizzazione o fedeltà dell'avvio.

Confrontati in tutti e tre i movie originali e modificati: i chunk VWSC (score), VWLB (marker), CLUT e BITD (bitmap) hanno hash identici. La modifica cambia solo i byte previsti negli handler Lscr, ma questo non esclude effetti indiretti sul timing di esecuzione: occorre confronto interattivo con DOSBox-X.

L'utente ha confrontato il timing delle api con DOSBox-X e riferisce che suono e animazione si comportano esattamente allo stesso modo. Il log originale della prima prova nativa era stato sovrascritto da un successivo avvio nella stessa directory; i risultati erano già stati registrati sopra. Per evitare ulteriori perdite il launcher ora crea una cartella `sessions/<data-id>/` distinta per ogni esecuzione; i log precedenti in radice restano invariati. Il comportamento è stato verificato con due avvii simulati e un avvio reale automatizzato.

### Varianti ancora da coprire

Un'ispezione dei frame avviati direttamente associa, in SCENA2A, il controllo del cavallo allo script 191 e alla bbox (191,385)-(235,461) nel frame iniziale. Lo script effettua `go("cavallo")`; a partire da frame campionati nell'intervallo 826-876, gli sprite della figura e del gatto sono associati agli script modificati 260 e 261. Gli avvii diretti non riproducono necessariamente tutti gli stati del gioco, quindi bisogna verificare con input normale se sia possibile cliccare tali sprite durante l'animazione. La variante SC2BDA5 è raggiunta da uno script del movie BIVIO4, ma il percorso interattivo completo non è ancora stato verificato.

Verifica successiva: l'utente riferisce che durante l'animazione gli input sono disattivati. Il log della prova mostra il cavallo, poi ritorno a `base`, quindi clic sul gatto gestito dallo script 182. L'ipotesi precedente che 260/261 fossero cliccabili durante il cavallo non è dimostrata e non va proposta come percorso verificato. La disattivazione degli input nella reference originale è un ricordo dell'utente, non ancora un confronto documentato.

### Confronto delle varianti senza nuovi test interattivi

Il confronto dei dump ProjectorRays originali mostra che gli script 176/260 e 182/261 di SCENA2A sono rispettivamente identici. Fra SCENA2B e SC2BDA5 sono identici i decompilati dello score script 166, dello score script 177 che avvia l'audio localizzato e del movie script 60 contenente il gestore audio. Le stesse cinque coppie coincidono dopo la patch. `tools/compare_script_variants.py` riproduce il confronto. Questo rafforza la verifica della trasformazione, ma non prova accessibilità, eventi o stato di ciascuna variante in gioco.

Analisi statica delle diramazioni: SCENA2A può passare a SCENA5, quindi BIVIO, BIVIO3, BIVIO4 e SC2BDA5. Scansioni dei frame individuano potenziali hotspot, ma nessuno ha ancora verificato questo intero percorso con input reale. Non guidare l'utente attraverso una sequenza presentata come certa prima di tale verifica.

## Riferimenti letterali tra movie e MERLI

`tools/build_movie_graph.py` ha trovato 370 collegamenti distinti espliciti con nomi letterali in chiamate decompilate `go`/`play`: 368 sono abbinati a file del CD e due sono riferimenti allo stesso `MERLI.DIR`, da BIVIO e BIVIO3. Il file non compare né nella directory estratta né nella vista ISO confrontata. Lo score script 36 di entrambi i movie lo nomina.

Un avvio diretto diagnostico di BIVIO3 al frame 180 (marker `merli`), con audio virtuale e modalità veloce, ha effettivamente tentato la risoluzione del nome senza trovare il file; il log mostra il fallimento e la prosecuzione del caricamento dei frame successivi. Questo salto artificiale non dimostra che il frame sia raggiungibile dalla navigazione normale, né che provochi un difetto visibile. Non ricostruire il movie mancante o modificare il gioco sulla base di questa sola osservazione. Il grafo non comprende nomi calcolati, chiamate indirette o tutti i possibili eventi; i 368 abbinamenti non sono prova di completa funzionalità.

Per SC2BDA5, i riferimenti statici suggeriscono un percorso attraverso SCENA5, BIVIO, BIVIO3 e BIVIO4; alcune coordinate sono state esaminate avviando frame isolati, non con navigazione completa. Resta una pista di ricerca, non una procedura confermata da richiedere all'utente.

Il 30 novembre la prova artificiale dei frame vicini di BIVIO3 ha mostrato passaggi a CELLE per 175-177 e CELDA5 per 178-179; i frame 180-181 tentano MERLI e poi passano a SALABAN. La scansione diretta non dimostra che si possa arrivare naturalmente al frame 180. I log sono locali in `work/scummvm/lingo-probe/merli-neighbour-frames`.

Il grafo ora considera solo un secondo argomento letterale nelle chiamate `go`/`play` a due argomenti: un singolo argomento identifica un frame, e concatenazioni o nomi calcolati non vengono classificati come collegamenti certi. La correzione del criterio non cambia il risultato di questa scansione: 370 collegamenti, dei quali due al nome assente. La semantica è stata confrontata con il [sorgente ScummVM Director](https://github.com/scummvm/scummvm/blob/master/engines/director/lingo/lingo-builtins.cpp). Il risultato resta parziale e non prova raggiungibilità.

### Ulteriore analisi autonoma dei percorsi

I dump ProjectorRays contengono 57 script per 57 chunk Lscr di BIVIO e 50 per 50 di BIVIO3; l'uguaglianza dei conteggi non garantisce decompilazione corretta. In questi dump non compare un salto letterale `go("merli")` locale; i frame immediatamente precedenti al marker, provati separatamente, indirizzano a CELLE o CELDA5. Questo rende plausibile che il riferimento sia inattivo, ma non esclude chiamate calcolate, comportamento dello score o altri percorsi. Nessuna modifica proposta senza un percorso naturale riproducibile.

Quattro prove separate con avvio forzato di frame e audio virtuale confermano le transizioni SCENA5@431 verso BIVIO, BIVIO@113 verso BIVIO3, BIVIO3@226 verso BIVIO4 e BIVIO4@42 verso SC2BDA5. Una scansione statica ha individuato i corrispondenti sprite di navigazione in alcuni frame. Poiché lo stato iniziale e i clic non sono riprodotti da questi avvii, la sequenza interattiva completa verso la variante della torre rimane da verificare; non inferire che gli input siano disponibili durante le animazioni.

### Ipotesi di percorso verso SC2BDA5

L'esame dei decompilati, delle bbox e dei quattro passaggi con frame forzati suggerisce il percorso seguente, non ancora provato come sequenza di clic reali: dalla scena del mercato (`SCENA2A`), icona della torre blu nella barra a destra verso `SCENA5`; nella scena della torre, apertura in basso a destra verso `BIVIO`; nel primo corridoio arco sinistro verso `BIVIO3`; nel secondo arco destro verso `BIVIO4`; nel terzo arco sinistro verso `SC2BDA5` parte2; infine bordo inferiore della scena verso parte1. Ogni passo deve rispettare gli eventuali blocchi degli input nelle animazioni. I frame avviati direttamente non ricreano necessariamente lo stato normale e non dimostrano la disponibilità degli hotspot.

### Verifica interattiva del percorso verso SC2BDA5

Il 30 novembre l'utente riferisce che il percorso e la porta funzionano. Il log della sessione mostra in successione `SCENA5`, `BIVIO`, `BIVIO3`, `BIVIO4`, `SC2BDA5`, e la chiamata localizzata a `SUONI/ENG/SCENA2/PORTA2B.AIF`, senza errori sul percorso legacy. Il clic sulla porta ha eseguito lo score script 62, che non era fra quelli modificati; non compare una chiamata a 166. La prova conferma navigazione e audio nel caso osservato, non l'esecuzione interattiva dello script 166 modificato. Il suo decompilato e il gestore audio rimangono identici ai corrispondenti di SCENA2B, come documentato sopra.

### Detection specifica: prova locale

La build ufficiale ScummVM 2026.4.0 compilata localmente per Linux/WSL con backend `null` rileva inizialmente il projector come Director generico. Una modifica sperimentale nella copia separata e ignorata dei sorgenti usa projector e `CASTELLO/SCELTA.DIR` con tail MD5 e rileva correttamente la cartella di prova e la copia Lingo. Modificando un byte del secondo file in un'altra copia, il detector segnala una variante sconosciuta ma presenta comunque l'ID specifico come corrispondenza parziale e anche il fallback. Il comportamento dipende dall'accettazione Director delle varianti sconosciute: le impronte non sono un filtro di sicurezza né dimostrano unicità. Dettagli e limiti in DETECTION.md; nessun test interattivo su questa build o contributo upstream.

### Sostituzione sperimentale degli handler in memoria

Il sorgente ScummVM 2026.4.0 applica `patchScriptHandler` anche agli script Director 4/5 caricati dal bytecode; il meccanismo compila e sostituisce gli handler in memoria. Nella copia locale separata del sorgente sono state aggiunte otto sostituzioni con la sola chiamata `go` corrispondente agli handler già studiati. La build Linux/WSL con backend `null`, usando l'ID sperimentale della detection e la copia dei dati non modificata, ha caricato e compilato sei handler per SCENA2A e uno ciascuno per SCENA2B e SC2BDA5. Gli SHA-256 dei tre movie nella copia sono invariati prima e dopo. L'avvio diretto della scena non riproduce una sessione normale: nessun clic o suono è stato verificato in questa build.

L'ID di detection dipende da altri due file e può inoltre apparire come corrispondenza parziale: non basta a distinguere varianti dei tre movie. La prova locale è stata quindi estesa con un controllo MD5 dell'intero movie prima della sostituzione, usando `e22d06eabdf22147ff9c00576e335e50`, `3e9914f554747bba2c839e626c6a7e72` e `63441fb532e7c092b8eea53890bb1dd7` rispettivamente per SCENA2A, SCENA2B e SC2BDA5. I tre movie invariati passano; sui tre della precedente copia Lingo modificata la build segnala la discrepanza e salta tutte le otto sostituzioni. MD5 qui è un controllo pratico di variante, non una garanzia crittografica. I log sono in `reports/runtime-handler-trial/`, esclusi da Git.

Un successivo clic sintetico generato dal backend `null` nella scena SCENA2A avviata direttamente al frame 1 raggiunge lo score script 182 del gatto. Con l'ID sperimentale il log mostra `go("gatto")`, la chiamata al gestore `suona` e il ritorno dall'handler senza il percorso legacy; nel controllo con ID Director generico, il medesimo clic raggiunge il gestore e poi tenta il percorso legacy, che fallisce. Poiché l'avvio diretto non inizializza la variabile di lingua, il test non verifica quale file audio venga aperto né l'ascolto. Il backend modificato serve solo alla simulazione e non riproduce l'interazione utente o la temporizzazione del sistema originale.

Questa soluzione resta un prototipo locale: controlli, costo del calcolo, identificazione, comportamento in caso di errore e obblighi GPL richiedono revisione. In questa fase non erano ancora stati confrontati ascolto, lingue o timing rispetto all'originale. Non confondere questa prova con i precedenti test interattivi sulla copia Lingo. L'avviso di supporto non completo è stato disattivato solo nella configurazione isolata del test automatico, perché il backend `null` non consente di rispondere al dialogo.

### Build Windows sperimentale

È stata poi compilata una build x64 per Windows dal sorgente locale modificato, usando MinGW estratto dai pacchetti Ubuntu in `work` senza installazione di sistema e SDL 2.32.10 dalla [release ufficiale](https://github.com/libsdl-org/SDL/releases/tag/release-2.32.10); l'archivio MinGW SDL ha SHA-256 `83a5d74012311edc3c0d40ea6faecbe57ad692aa033fa5dc273cc937e3938ff2`, uguale al digest della release. La build contiene il solo engine Director e ha dipendenze opzionali ridotte, fra cui zlib assente: non equivale alla distribuzione ufficiale completa.

L'eseguibile Windows parte, riconosce l'ID sperimentale, raggiunge SCELTA in una prova automatica con audio virtuale e carica tutti gli otto handler sui tre movie invariati avviati direttamente. La copia `work/scummvm/game` è stata confrontata con la sorgente originale: 1.613 file per parte, nessuna differenza SHA-256. I log automatici sono in `reports/windows-runtime-trial`, esclusi da Git. L'avviso di supporto incompleto è stato disattivato soltanto nella configurazione delle prove automatiche. La successiva prova interattiva è documentata sotto.

### Risultato interattivo e seconda build

L'utente riferisce che gatto e figura rimangono senza audio in inglese e portoghese; per la figura il sottofondo si abbassa. Nel log della sessione si osservano la risoluzione dell'audio localizzato e poi la chiamata legacy fallita: il codice originale è ancora eseguito. La causa individuata è la corrispondenza del nome del movie: con avvio diretto `CASTELLO/SCENA2A.DIR` la prova precedente usava il prefisso `CASTELLO`, mentre il normale cambio scena carica `scena2a.dir` con percorso corrente vuoto. Il controllo automatico precedente non copriva tale transizione.

La seconda build `scummvm-v2.exe` aggiunge i nomi senza prefisso alle voci locali, mantenendo il controllo dell'MD5 completo di ciascun movie. Su Windows l'avvio forzato di SCENA1 al frame 736 passa a SCENA2A con percorso corrente vuoto e registra la compilazione di tutti e sei gli handler della scena; sono stati verificati anche i tre movie con nome non qualificato. Un clic sintetico dopo la stessa transizione su Linux/backend null esegue lo script del gatto e il gestore audio senza la successiva chiamata legacy. Un tentativo di simulare il clic sulla finestra Windows nascosta non ha attivato l'evento: non è un test interattivo riuscito. Le prove forzate non inizializzano la lingua e non verificano l'ascolto. Log in `reports/windows-runtime-trial-v2`.

Nella prova interattiva successiva l'utente conferma l'audio del gatto e della figura in entrambe le lingue. Il log mostra chiamate e risoluzioni per GATTO e DOREMIFA in `Suoni/Ita/Scena2` e `Suoni/Eng/Scena2`, senza successive chiamate al vecchio percorso per quei nomi. L'utente riferisce che il controllo SFX volume sembra modificare tutto l'audio. La prova non copre tutti gli handler né sostituisce un confronto completo con la reference; registro in VALIDATION.md.

### Controlli del volume

Nel sorgente ScummVM 2026.4.0, `DirectorSound::playFile`, `playStream` e `playMCI` passano gli stream al mixer come `kSFXSoundType`; `Engine::syncSoundSettings` applica a quel tipo il livello SFX. Questo spiega perché il controllo SFX può regolare sia sottofondo sia voci/effetti che passano da quei metodi, coerentemente con l'osservazione dell'utente. Non dimostra che ogni eventuale altro percorso audio del gioco sia incluso. Un futuro controllo unico può sfruttare il menu esistente; controlli indipendenti per musica e voci richiederebbero identificazione affidabile delle sorgenti e verifica delle variazioni di volume volute dal gioco, senza presumere che i canali Director siano categorie fisse.

Nel log della prova Windows della seconda build compaiono inoltre avvisi di caricamento del tema ScummVM e di supporto TrueType non disponibile. Sono coerenti con le dipendenze ridotte della compilazione, ma non dimostrano da soli differenze grafiche visibili nel gioco. Il menu ha permesso all'utente di provare il volume; la resa dei font e del tema resta da confrontare prima di considerare questa build pronta per una distribuzione.

Un tentativo successivo di confrontare frame di SCENA2A@1 avviata direttamente nella build ufficiale e nella sperimentale non ha prodotto un confronto: la prima genera PNG diagnostici, la seconda segnala che il supporto PNG non è compilato. Questo impedisce anche l'uso di quel percorso diagnostico di screenshot nella build sperimentale. Non dedurre da tale assenza una differenza nei frame del gioco. I log restano in `work/scummvm/runtime-frame-comparison`; dopo anteprima sono stati eliminati 17 frame intermedi rigenerabili con `tools/prune_frames.py`, conservando gli estremi. Prima di distribuire la build occorre valutare librerie, provenienza e obblighi e ripetere i confronti.

### Build con PNG e FreeType, 1 dicembre 2026

Una nuova build Windows locale separata, `work/scummvm-win-png-build/scummvm.exe`, abilita PNG, zlib e FreeType2 oltre alle caratteristiche della precedente prova; non sostituisce `scummvm-v2.exe`. Usa i pacchetti [MSYS2 zlib 1.4-2](https://packages.msys2.org/packages/mingw-w64-x86_64-zlib) e [libpng 1.6.59-2](https://packages.msys2.org/packages/mingw-w64-x86_64-libpng), scaricati e verificati con SHA-256 rispettivamente `2a065fb3311d6c08bd2c7431a092b912ade08a83954474e06ea4eb0479d908cd` e `8cf4e17ed9f592d23a5d1f1f8875c6a8da42eaf7772a997908565e94131cfc20`. FreeType proviene dal [mirror ufficiale](https://github.com/freetype/freetype), tag `VER-2-15-0`, commit `37515cf56ba3349656049edbed89ffc6f6466f2d`; è stato compilato staticamente disattivando le sue integrazioni opzionali zlib, bzip2, PNG, HarfBuzz e Brotli. Le fonti e i binari sono locali e non sono nel repository.

La build parte e `--version` riporta PNG, zlib e FreeType2. Nel confronto automatico con la build ufficiale ScummVM 2026.4.0, entrambi usando lo stesso backend grafico, copia dati e avvio diretto, 19 screenshot PNG di SCENA2A@1 e 19 di SCELTA@200 hanno nomi e SHA-256 identici tra build; il confronto è con ScummVM ufficiale, non con DOSBox-X. L'avvio diretto e i 38 frame non coprono stato naturale, altre schermate, font nel menu ScummVM o fedeltà complessiva. Log ed estremi dei frame restano in `work/scummvm/runtime-frame-font-comparison` e `work/scummvm/runtime-language-font-comparison`.

Nella transizione forzata SCENA1@736 → SCENA2A, la build carica i sei handler previsti; avvii diretti verificano tutti e otto gli handler nei tre movie. Una controprova sui movie della copia Lingo modificata mostra il rifiuto di tutte e otto le sostituzioni per differenza nell'MD5. Questi test usano audio virtuale e non verificano l'ascolto interattivo. Dopo anteprima, sono stati rimossi 170 frame intermedi rigenerabili conservando estremi e log. La build importa sia `libz-1.dll` sia `zlib1.dll` tramite dipendenze diverse: questo e gli obblighi di distribuzione di ScummVM, SDL, zlib, libpng e FreeType richiedono revisione prima di distribuire. FreeType offre FTL o GPL-2.0-or-later; non viene assegnata una licenza al progetto.

Una prova automatica separata con avvio normale, backend Windows/OpenGL e audio virtuale raggiunge SCELTA; nessun clic o suono è stato verificato in tale avvio. Il comando per una successiva prova interattiva, con dati e log isolati, è riportato in ASSET_PIPELINE.md.

L'utente ha successivamente confermato che il gatto si sente e il menu è leggibile nella build con PNG/FreeType; il log mostra la risoluzione del gatto inglese e nessuna chiamata al vecchio percorso del gatto. L'esito riguarda tale interazione, non tutte le lingue o i suoni della nuova build.

Con la stessa logica di patch, clic sintetici nel backend Linux `null` raggiungono lo script 192 del maiale su SCENA2A@1 e lo script 166 della porta su SC2BDA5@115, chiamano i rispettivi gestori localizzati e non eseguono i percorsi legacy. Gli avvii forzati non inizializzano la lingua e non verificano ascolto o accessibilità naturale. Per le api, il frame SCENA2A@901 è tornato alla base prima del clic; due prove non hanno raggiunto lo script 183 e sono inconcludenti. I dettagli e i percorsi dei log sono in VALIDATION.md.

### Variante con una sola zlib

Una variante di laboratorio distinta collega esplicitamente l'import library `libzlib1.dll.a` del pacchetto zlib verificato, invece di `libz.dll.a`: l'eseguibile importa `zlib1.dll`, usata anche da libpng, e non importa `libz-1.dll`. In una cartella isolata con l'eseguibile, SDL2, libpng, zlib1 e libwinpthread, `--version` funziona e la transizione forzata SCENA1@736 → SCENA2A carica gli handler attesi. La modifica è nei flag locali di collegamento, non ancora in una procedura riproducibile pronta per la distribuzione; l'utente non ha provato interattivamente questa variante.

Un confronto ripetuto e registrato con la build ufficiale, da avvii diretti con lo stesso backend e audio virtuale, ha prodotto PNG byte-identici: 18 per SCENA2B@1 e 19 ciascuno per SC2BDA5@115, CUCINA@1 e CELLE@1, 75 in totale. I report di nomi e SHA-256 sono in `reports/runtime-broader-frames.json`, ignorato da Git. I dati non dimostrano l'equivalenza delle animazioni intere, di altre scene o dell'esecuzione naturale. Dopo anteprima sono stati rimossi 168 frame intermedi del primo ciclo e 134 della ripetizione, conservando estremi e log.
