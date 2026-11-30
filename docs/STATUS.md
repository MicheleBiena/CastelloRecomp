# Stato al 2026-12-01

ScummVM 2026.4.0 esegue il gioco su Windows x64 senza DOSBox o Windows 3.1, usando il rilevamento generico Director 5.0.1r26. L'utente riferisce che il gioco sembra funzionare; il log conferma diverse scene e GIOCO5. Non esiste un engine autonomo e la copertura completa non è ancora verificata.

## Audio e correzione sperimentale

Otto handler in tre movie eseguivano una seconda chiamata audio verso un vecchio percorso assoluto; ScummVM fermava il canale dopo l'avvio localizzato. Una copia sperimentale termina quegli handler prima della chiamata difettosa, conservando il percorso localizzato. Il tool accetta solo tre movie con hash noti, non cambia gli originali, modifica 16 byte e genera un manifest locale.

L'utente ha provato gatto e maiale in entrambe le lingue; la figura nella finestra usa file DOREMIFA diversi in inglese e portoghese ed è udibile in entrambe. L'utente riferisce che gatto, figura, porta e api hanno stesso suono e comportamento nella reference DOSBox-X, incluso il timing delle api. Tutti i risultati e i limiti sono in VALIDATION.md; non è una verifica di tutti i puzzle o dell'intero gioco.

Una seconda prova locale sostituisce gli otto handler in memoria attraverso ScummVM, mantenendo invariati i movie della copia di test. In una build Linux senza interfaccia, tutti gli handler vengono caricati e compilati; un controllo sperimentale dell'MD5 dell'intero movie evita la sostituzione se il file differisce. Un clic simulato sul gatto esegue l'handler corretto e raggiunge il gestore audio senza eseguire il vecchio percorso, diversamente dal controllo generico. L'avvio diretto non inizializza la lingua, quindi non prova l'ascolto. I confronti precedenti dell'utente si riferiscono alla copia Lingo modificata.

Successivamente è stata compilata una build Windows x64 locale di prova: riconosce la copia invariata, avvia SCELTA e carica tutti gli otto handler in memoria nei tre movie avviati direttamente. La copia usata corrisponde agli originali per tutti i 1.613 file confrontati tramite SHA-256. Le dipendenze opzionali sono ridotte. Comando e limiti in ASSET_PIPELINE.md e RESEARCH.md.

Nella prima prova interattiva di questa build, l'utente non sente gatto e figura in entrambe le lingue; riferisce che per la figura il sottofondo si abbassa. Il log mostra che nel percorso normale i movie sono caricati senza il prefisso della prova precedente: gli handler non sono stati sostituiti e la chiamata legacy interrompe l'audio. Una seconda build locale gestisce anche tale percorso; su Windows è stata verificata la transizione SCENA1@736 → SCENA2A e il caricamento degli handler. Su Linux, un clic sintetico dopo la stessa transizione raggiunge il gestore audio senza eseguire il percorso legacy.

Nella successiva prova interattiva della seconda build, l'utente conferma gatto e figura udibili in entrambe le lingue. I log mostrano i quattro file localizzati e non mostrano per questi nomi la chiamata legacy successiva. L'utente riferisce inoltre che SFX volume sembra influire su tutto l'audio provato. Vedi VALIDATION.md per i limiti.

La build Windows sperimentale non ha supporto PNG: un tentativo di acquisire screenshot diagnostici ha prodotto un avviso e nessun frame della build sperimentale. Non è stato quindi possibile eseguire il confronto grafico previsto. Dopo anteprima, `tools/prune_frames.py --apply` ha rimosso 17 frame intermedi rigenerabili della prova, conservando estremi e log.

Una successiva build di laboratorio separata abilita PNG, zlib e FreeType. A parità di avvio diretto, 19 frame della scena SCENA2A e 19 della schermata SCELTA coincidono byte per byte con quelli della build ScummVM ufficiale. Gli otto handler sono caricati sui tre movie attesi e scartati sui movie modificati. L'utente riferisce che in questa build il gatto si sente e il menu è leggibile; il log conferma il file inglese del gatto. Le altre scene, le dipendenze opzionali e la resa complessiva restano da verificare. Fonte e limiti in RESEARCH.md.

Con clic sintetici su frame forzati e audio virtuale, la versione Linux di laboratorio ha inoltre eseguito il gestore localizzato del maiale e lo script 166 della porta SC2BDA5 senza eseguire il vecchio percorso audio. Per le api il clic non ha raggiunto lo sprite nel frame forzato: prova inconcludente, non difetto dimostrato. Vedi VALIDATION.md.

Una variante locale separata collega una sola DLL zlib; si avvia anche in una cartella che non contiene la seconda DLL e carica gli handler nella transizione diagnostica. Altri 75 frame campionati in quattro scene coincidono con ScummVM ufficiale, ma sono avvii forzati e non verificano il gameplay completo. La variante non è ancora stata provata interattivamente; fonti e risultati in RESEARCH.md.

Il tentativo di cliccare gatto e figura durante l'animazione del cavallo non ha attivato le varianti previste: l'utente ha osservato input disattivati. I loro script decompilati coincidono a coppie con gli handler già testati, ma la loro accessibilità in altri stati resta da verificare. Anche gli script audio di SCENA2B e SC2BDA5 coincidono; il percorso naturale della seconda variante non è stato verificato.

## Integrità e ricerca

I 1.613 file estratti corrispondono per dimensioni e SHA-256 alla vista ISO letta da tar/libarchive; non sono state verificate viste alternative o directory vuote. Nella copia sperimentale tutti i 1.613 file corrispondono agli originali o alle modifiche previste; su 293 script decompilati dei tre movie cambiano soltanto gli otto previsti. I dati proprietari restano locali e ignorati da Git.

Il grafo statico parziale individua due chiamate a MERLI.DIR, assente dalla vista ISO. Un salto diagnostico diretto al frame 180 di BIVIO3 non risolve il file; non è dimostrato che il punto sia raggiungibile giocando normalmente o produca un difetto visibile. I frame adiacenti 175-179, avviati direttamente, passano invece a CELLE o CELDA5; dai frame 180-181, dopo il tentativo fallito, il test passa a SALABAN. Gli avvii forzati non provano l'accessibilità naturale.

Prossimi passi: verificare scene, puzzle e varianti nel percorso naturale; investigare MERLI solo se se ne dimostra la raggiungibilità; valutare detection e correzione ScummVM specifiche e obblighi di distribuzione. La patch locale resta sperimentale e legata a questa copia. Ogni sessione del launcher conserva i log separatamente.

Il grafo usa soltanto destinazioni letterali nel secondo argomento di `go`/`play`; non interpreta un singolo argomento come movie e non classifica nomi concatenati o calcolati. Il conteggio rimane 370 collegamenti, 368 abbinati e due al nome assente.

L'analisi dei dump BIVIO/BIVIO3 non ha trovato un `go("merli")` locale; gli avvii diagnostici dei frame vicini non provano comunque che MERLI sia irraggiungibile. Quattro transizioni verso SC2BDA5 sono state osservate con frame forzati separati, non tramite navigazione interattiva completa.

Preparata una scheda per futura detection ScummVM: MD5 tail e SHA-256 di projector e SCELTA.DIR in DETECTION.md; il primo valore coincide col fallback. Una build locale Linux con backend null riconosce i due file e la copia Lingo con una voce sperimentale. Se il secondo file cambia, Director presenta la voce come corrispondenza parziale sconosciuta insieme al fallback: non è un controllo di unicità. Nessun contributo è stato inviato upstream e la build non verifica la riproduzione su Windows.

Pulizia del 30 novembre: rimossi frame intermedi rigenerabili, la copia ProjectorRays duplicata, gli input Director identici alle sorgenti e la vecchia copia cat-only. Prima delle ultime rimozioni sono stati confrontati hash e nomi; manifest, log, risultati e copia Lingo corrente sono conservati. Una nuova verifica conferma 1.613 file nella copia Lingo senza differenze inattese.

Una successiva esecuzione di `tools/prune_frames.py` prima senza e poi con `--apply` non ha individuato ulteriori frame intermedi da rimuovere; log e riferimenti sono conservati.

Il percorso naturale attraverso SCENA5, BIVIO, BIVIO3 e BIVIO4 fino a SC2BDA5 è stato confermato dall'utente e dal log; porta e audio funzionano nella prova. Il clic ha attivato lo script 62 non modificato, non lo script 166 della variante, che rimane non verificato interattivamente. Gli screenshot di riferimento sono conservati localmente e i frame intermedi sono stati ripuliti.
