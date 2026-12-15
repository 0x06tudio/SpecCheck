<div align="center">
  <img src="Assets/SpecCheck_Logo.png" alt="SpecCheck Logo" width="220" />
  <h1>SpecCheck</h1>
  <p>
    <strong>Verifica automatizzata della tracciabilità end-to-end da Casi d'Uso a Requisiti e Codice Sorgente per OpenCode</strong>
  </p>
  <p>
    <em>Progetto di Ingegneria del Software (A.A. 2026/2027) — Università degli Studi di Padova</em><br />
    <em>Capitolato C9 proposto da Zucchetti S.p.A.</em>
  </p>
</div>

---

## Panoramica del progetto

Con la diffusione dello sviluppo assistito da Large Language Models (*agentic coding*), la generazione del codice sorgente ha raggiunto velocità elevate, spostando il vero collo di bottiglia dalla scrittura alla **verifica** della correttezza semantica e funzionale rispetto alle specifiche iniziali.

**SpecCheck** nasce per colmare questo divario estendendo l'agente di *harness* **OpenCode** con un sistema integrato di controllo della tracciabilità end-to-end. Il sistema non si occupa di generare codice applicativo, bensì di validare in modo strutturato che:
1. Ogni **caso d'uso** raccolto in fase di analisi trovi effettiva corrispondenza nelle **specifiche dei requisiti**.
2. Il **codice sorgente** implementi fedelmente il comportamento definito dai **requisiti** e dai **casi d'uso** di partenza.

---

## Funzionalità principali

* **Analisi dei Casi d'Uso:** acquisizione dei diagrammi dei casi d'uso (formati testuali/strutturati come Mermaid o XMI e relative immagini) e della documentazione descrittiva associata.
* **Allineamento Casi d'Uso → Requisiti:** confronto semantico tra casi d'uso e specifiche dei requisiti per verificare la copertura completa e segnalare eventuali incongruenze o omissioni.
* **Verifica Requisiti → Codice Sorgente:** ispezione del comportamento del programma a partire dal codice sorgente e confronto con quanto prescritto dalle specifiche formali.
* **Dashboard di Tracciabilità e Discrepanze:** reportistica sullo stato di avanzamento dell'implementazione (tramite interfaccia TUI su terminale ed eventuale vista grafica HTML) con evidenza immediata delle discrepanze rilevate.
* **Installazione Unificata:** distribuzione del pacchetto come prodotto unico installabile tramite script dedicato (`bash` / `PowerShell`).

---

## Architettura

SpecCheck estende **OpenCode** combinando componenti dichiarativi e strumenti deterministici:

| Componente | Ruolo nel sistema |
| :--- | :--- |
| **Skills** | Definiscono i workflow di analisi, confronto semantico e validazione tra artefatti (casi d'uso, specifiche e codice). |
| **Tools** | Forniscono capacità operative per il parsing strutturato dei file di progetto, dei diagrammi e dei sorgenti. |
| **Commands** | Espongono comandi rapidi invocabili dall'utente all'interno dell'ambiente OpenCode. |
| **Plug-in / Dashboard** | Elabora in modo deterministico lo stato della tracciabilità e presenta il riepilogo delle discrepanze. |

---

## Struttura della repository

```text
SpecCheck/
├── Assets/          # Logo e risorse grafiche
├── commands/        # Comandi personalizzati per OpenCode
├── plugins/         # Plugin OpenCode moderno
├── prototype/       # Implementazione del PoC, dati, documenti e test
├── scripts/         # Installer e sidecar PowerShell/Bash
├── skills/          # Workflow riutilizzabili per OpenCode
└── tools/           # Tool legacy/compatibilità OpenCode
```

## Verifica rapida del PoC

Dalla radice del repository, installare le dipendenze minime e lanciare i
controlli sugli artefatti versionati e i test:

```powershell
python -m pip install -r prototype/requirements.txt
python prototype/scripts/check.py
python -m pytest -q
```

In ambienti POSIX usare `python3` se `python` non è disponibile. Per i comandi
del flusso UC → requisiti, i benchmark NLI opzionali e il test OpenCode con un
modello locale, vedere la [guida del prototipo](prototype/README.md).

I test che leggono il corpus originale eANCI richiedono `EANCI_PATH`; senza i
file sorgente esterni vengono saltati. Il PoC non implementa ancora la verifica
semantica completa requisiti → codice descritta tra gli obiettivi del prodotto.
