# Localizzazione

Le due cartelle `CASTELLO/SUONI/ITA` ed `ENG` contengono rispettivamente 642 e 630 file AIFF/AIFC, oltre a 129 e 117 candidati PICT. L'utente riferisce doppiaggio portoghese in ITA e inglese in ENG: non verificato indipendentemente. Rappresentare pt → ITA, en → ENG, it → futura edizione solo come metadati di questa copia, non come regola generale.

Nel JSON `language_pairs` confronta nomi e percorsi relativi: 772 chiavi, 746 coppie, 25 solo ITA, una solo ENG, 318 coppie identiche per hash. Include immagini e audio, non solo parlato; una coppia nominale non dimostra equivalenza semantica e identità non implica che sia parlato. La directory supplementare ITA `SCENA4/SCENA4~1` spiega 12 dei 25 file unilaterali. Metadati individuali di codec, durata, canali e dimensioni sono nell'inventario. Gli script decompilati di SCELTA assegnano alla variabile globale `versione` 1 o 2 su mouseUp; 7PORTEX usa 1 per `Suoni/Ita` e 2 per `Suoni/Eng`. Non abbiamo verificato l'intero flusso in esecuzione né l'eventuale italiano residuo; ascoltare campioni per verificare la lingua.

Nella copia sperimentale con patch Lingo, l'utente ha sentito DOREMIFA in entrambe le lingue; i log mostrano selezione ITA per il portoghese ed ENG per l'inglese. Non è ancora un confronto della fedeltà audio con l'ambiente originale.
