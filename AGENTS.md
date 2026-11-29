# Istruzioni per gli agenti

Obiettivo: preservare comportamento e risorse originali; nessuna ricostruzione approssimativa o engine anticipato. Repository: questa directory (`C:\RetroPC\Recomp Project`); sorgenti originali locali `C:\RetroPC\CASTELO` e `C:\RetroPC\Castelo.iso`, esclusivamente in lettura. Non modificare Windows 3.1, driver, ISO o file originali. Usare percorsi configurabili, salvare esperimenti solo qui.

Non committare ISO, eseguibili storici, asset, script decompilati, output proprietari o dati grezzi. Reports, work, extracted e third_party sono ignorati; verificare sempre `git status` e il contenuto prima di un commit. Non assegnare licenza né integrare codice terzo senza esaminarne provenienza e obblighi. Distinguere osservazioni, ipotesi e test mancanti. `ITA` contiene secondo l'utente audio portoghese: non usarlo come codice lingua. Non generare doppiaggio.

ScummVM è la soluzione preferita: avvio e prova interattiva sono stati osservati; fedeltà, audio e copertura completa restano da verificare. Aggiornare docs/STATUS.md e ricerca a ogni scoperta. Testare con sorgenti parametrizzate, verificare controlli su dimensioni e offset; confrontare fedeltà con DOSBox-X solo quando possibile e non dichiarare test non effettuati. Non eseguire binari storici direttamente sull'host.

Pulire periodicamente solo duplicati verificati e frame intermedi rigenerabili, mantenendo log, screenshot di riferimento, risultati e copie necessarie ai test. Su Windows verificare i percorsi risolti prima di rimozioni ricorsive; usare `tools/prune_frames.py` per i frame di debug, prima senza e poi, se appropriato, con `--apply`. Non cancellare dati originali o lavoro dell'utente.
