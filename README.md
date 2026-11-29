# CastelloRecomp

Ricerca e preservazione di *Dentro il Castello*, con l'obiettivo futuro di eseguire i dati originali su Windows x64 senza Windows 3.1 né DOSBox. Il progetto è in fase investigativa: non esiste ancora un port giocabile. I file originali devono essere forniti dall'utente e restano fuori dal repository.

Con Python 3.9 e tar disponibili, dalla radice del progetto:

```powershell
python tools/inventory.py --source 'C:\RetroPC\CASTELO' --iso 'C:\RetroPC\Castelo.iso' --output reports
python tools/compare_iso.py --source 'C:\RetroPC\CASTELO' --iso 'C:\RetroPC\Castelo.iso' --output reports/iso-comparison.json
python tools/extract_projector.py 'C:\RetroPC\CASTELO\CASTELO.EXE' work/projector/startup.dir
```

I percorsi sono esempi configurabili; i report sono locali e ignorati da Git. Il movie estratto è un segmento grezzo: contiene offset assoluti e non è stato ancora reso autonomamente caricabile. Vedi [stato](docs/STATUS.md), [ricerca](docs/RESEARCH.md), [formati](docs/FILE_FORMATS.md) e [architettura](docs/ARCHITECTURE.md).
