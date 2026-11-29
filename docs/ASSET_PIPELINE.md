# Pipeline asset

Le procedure attuali sono analisi, non una pipeline di esportazione completa. Vedi README per comandi. `inventory.py` legge sorgenti, calcola hash e metadati, e rigenera report; `compare_iso.py` confronta nomi usando tar, non byte; `extract_projector.py` estrae il segmento incorporato in work, con SHA-256 e offset. Gli offset interni del segmento non sono rilocati e non si garantisce che sia apribile autonomamente. Non è stata estratta grafica o audio convertito.

Pipeline futura: manifest sorgente con hash e offset, conservare originali, usare esportazioni lossless, mantenere indici e palette separatamente, registrare versione e parametri degli strumenti. Mai scrivere nelle sorgenti. Non distribuire output proprietari. Il processo di importazione delle future lingue deve usare metadati espliciti; nessuna conversione audio lossy o sintesi.
