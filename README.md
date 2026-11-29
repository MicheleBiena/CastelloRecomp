# CastelloRecomp

Ricerca e preservazione di *Dentro il Castello*, con l'obiettivo futuro di eseguire i dati originali su Windows x64 senza Windows 3.1 né DOSBox. Il progetto è in fase investigativa: ScummVM avvia il gioco nativamente, mentre non esiste ancora un engine autonomo. I file originali devono essere forniti dall'utente e restano fuori dal repository.

Con Python 3.9 e tar disponibili, dalla radice del progetto:

```powershell
python tools/inventory.py --source 'C:\RetroPC\CASTELO' --iso 'C:\RetroPC\Castelo.iso' --output reports
python tools/compare_iso.py --source 'C:\RetroPC\CASTELO' --iso 'C:\RetroPC\Castelo.iso' --output reports/iso-comparison.json
python tools/extract_projector.py 'C:\RetroPC\CASTELO\CASTELO.EXE' work/projector/startup.dir
```

I percorsi sono esempi configurabili; i report sono locali e ignorati da Git. Il movie estratto è un segmento grezzo: contiene offset assoluti e non è stato ancora reso autonomamente caricabile. Vedi [stato](docs/STATUS.md), [ricerca](docs/RESEARCH.md), [formati](docs/FILE_FORMATS.md) e [architettura](docs/ARCHITECTURE.md).

## Stato della prova ScummVM

ScummVM 2026.4.0 ha eseguito questa copia su Windows x64. Una correzione sperimentale dei percorsi audio opera solo su una nuova copia locale e riconosce tre movie mediante SHA-256; non è una patch universale. L'utente ha confrontato quattro interazioni con DOSBox-X con esito positivo, ma scene e puzzle non sono ancora verificati completamente. I comandi per creare, verificare e avviare la copia sono in [pipeline](docs/ASSET_PIPELINE.md); la ricerca è in [RESEARCH.md](docs/RESEARCH.md). ScummVM e ProjectorRays devono essere ottenuti separatamente dalle loro fonti ufficiali; questo repository non contiene i loro binari né gli asset del gioco.

Il [registro delle verifiche](docs/VALIDATION.md) distingue i casi provati dall'utente e le varianti ancora da verificare.

I dati per una futura identificazione ScummVM sono in [DETECTION.md](docs/DETECTION.md).
