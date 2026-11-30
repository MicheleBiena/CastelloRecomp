# Registro delle verifiche

Ambiente nativo: ScummVM 2026.4.0 Windows x64, projector e dati della copia portoghese identificata in RESEARCH.md, copia Lingo sperimentale senza alias. Reference: DOSBox-X con Windows 3.1, provata dall'utente. I risultati dell'utente sono riportati come tali; la verifica non copre il gioco intero.

| Caso | Risultato | Limite |
|---|---|---|
| Avvio e scelta lingua | ScummVM ha caricato projector e menu; l'utente ha proseguito nel gioco | Fallback Director, non ancora detection specifica |
| Gatto, SCENA2A script 182 | Udibile in inglese e portoghese; l'utente riferisce stesso suono e comportamento in DOSBox-X | Variante script 261 non coperta con certezza |
| Figura nella finestra, script 176 / DOREMIFA | Udibile in entrambe le lingue; log indicano i rispettivi file; l'utente riferisce stesso suono e comportamento nella reference | Variante script 260 non coperta con certezza |
| Maiale, script 192 | Udibile in entrambe le lingue; i log indicano i rispettivi file | Nessun confronto specifico con la reference |
| Porta, SCENA2B script 166 | Animazione e cigolio; log inglese risolve il file; l'utente riferisce stesso comportamento nella reference | Variante SC2BDA5 non coperta con certezza |
| Porta, SC2BDA5 | Percorso naturale raggiunto e cigolio confermato dall'utente; log risolve PORTA2B | La prova usa lo script 62 non modificato, non il 166 modificato |
| Api, SCENA2A / API1 | L'utente conferma suono e animazione; il log English selezionava API1; l'utente conferma lo stesso ritardo e durata percepita in DOSBox-X | La verifica non misura tempi al millisecondo; il primo log è stato sovrascritto da un successivo avvio |
| Integrità dati | 1.613 file ISO e directory verificati con SHA-256; la copia modificata è uguale salvo le 16 variazioni previste | Solo vista ISO esposta da tar/libarchive |
| Movie/script | Tre movie modificati caricati; i 293 script decompilati corrispondono salvo gli otto handler previsti | Non è una prova di correttezza di tutti i runtime o una decompilazione completa |

Gli avvii diretti al frame non ricostruiscono necessariamente lo stato del gioco: servono a investigare, non a verificare il gameplay. I dati proprietari, screenshot, log e copie sono locali e ignorati da Git.

I successivi controlli utili sono coprire le varianti 260 e 261 e SC2BDA5 nel percorso naturale, identificare gli eventuali ulteriori problemi della partita completa e confrontare con la reference prima di decidere se proporre una modifica upstream. Non assumere che un'assenza di avvisi sia prova di compatibilità completa.

L'ipotesi di attivare le varianti 260 e 261 cliccando durante l'animazione del cavallo non è confermata: l'utente ha verificato che in quella fase gli input sono disattivati. Il log mostra il ritorno alla base prima del successivo clic sul gatto, gestito dallo script 182. La sola presenza di uno sprite in un frame non prova che sia interattivo.

Confronto statico aggiuntivo: i decompilati delle coppie 176/260 e 182/261 sono rispettivamente identici. SCENA2B e SC2BDA5 hanno decompilati identici per gli script 166 e 177 e per il gestore audio 60, sia prima sia dopo la modifica. Questo non sostituisce un test interattivo dello stato e delle transizioni della variante.

Sono state osservate separatamente, con avvio forzato e audio virtuale, le transizioni SCENA5 ? BIVIO ? BIVIO3 ? BIVIO4 ? SC2BDA5. Non è un percorso interattivo completo e non prova lo stato delle variabili o gli hotspot effettivamente disponibili.

Il percorso naturale verso SC2BDA5 descritto in RESEARCH.md è stato confermato dall'utente e dai log. La porta ha usato lo script 62 non modificato: il 166 della variante resta senza prova interattiva.

## Build Windows con correzione in memoria, seconda versione

Il 30 novembre l'utente riferisce che gatto e figura nella finestra sono udibili sia in portoghese sia in inglese. Il log della sessione mostra le chiamate ai rispettivi file GATTO e DOREMIFA nelle directory ITA e ENG e la loro risoluzione; non mostra la successiva chiamata legacy per questi due nomi. La prova usa la copia dei dati invariata e l'ID sperimentale ScummVM. Non è un nuovo confronto diretto con DOSBox-X e non copre gli altri handler della build.

L'utente riferisce inoltre che il controllo **SFX volume** sembra influire su tutto l'audio. L'osservazione riguarda la sessione svolta; non dimostra che tutti i suoni del gioco siano classificati allo stesso modo. I log restano locali in `work/scummvm/runtime-trial-v2-interactive/sessions/`.

## Build Windows con PNG e FreeType

Il 1° dicembre, alla richiesta di verificare gatto e leggibilità del menu, l'utente conferma entrambi. Il log mostra la risoluzione di `Suoni/Eng/Scena2/GATTO.AIF` e non mostra la chiamata legacy del gatto. Non risultano prove dichiarate della lingua portoghese o di altri hotspot su questa build. Non si tratta di un confronto grafico interattivo completo.

Successivi clic sintetici nella build Linux/backend null e con avvii forzati mostrano: SCENA2A@1, maiale/script 192, chiamata al gestore localizzato senza chiamata legacy; SC2BDA5@115, porta/script 166, chiamata al gestore localizzato senza chiamata legacy. La lingua non è inizializzata e l'audio è virtuale; le prove non dimostrano ascolto, timing o raggiungibilità naturale. Due tentativi analoghi sulle api non hanno raggiunto lo script 183 perché il clic è arrivato dopo il ritorno alla base: risultati inconcludenti. Log locali in `reports/runtime-audio-coverage` e `reports/runtime-audio-coverage-timed`.
