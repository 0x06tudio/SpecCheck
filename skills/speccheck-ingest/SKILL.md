---
name: speccheck-ingest
description: Acquisisce e controlla i casi d'uso di un progetto (Mermaid, PlantUML, XMI, schede Markdown e, in via sperimentale, diagrammi PNG/JPEG) nella rappresentazione intermedia di SpecCheck. Usala quando l'utente vuole caricare, aggiornare, ispezionare o validare i casi d'uso.
license: MIT
compatibility: opencode
---

# SpecCheck — Acquisizione dei casi d'uso

## Formati supportati

| Formato | Come viene letto |
| --- | --- |
| Mermaid `.mmd` (flowchart con attori `([Attore])`, archi `-.->|include|`, `usecase-beta`) | parser deterministico |
| PlantUML `.puml` (`actor`, `usecase`, `..> : <<include>>`, `<|--`) | parser deterministico |
| XMI 2.x (export di tool UML) | parser deterministico |
| Schede Markdown (`# UC-01 — Nome`, sezioni Attori/Precondizioni/Flusso principale/…, anche in inglese) | parser deterministico |
| Immagini PNG/JPEG | **sperimentale**: trascrizione da parte del modello (vedi sotto) |

## Flusso

1. `speccheck_parse_artifacts` sulla cartella o sul file indicato (o sui
   percorsi di `.speccheck/config.json`).
2. Riporta all'utente: numero di casi d'uso, attori, relazioni, UC aggiunti /
   modificati / rimossi rispetto all'acquisizione precedente, file scartati
   con il motivo, avvisi di sicurezza.
3. `speccheck_lint` per i controlli di completezza e coerenza; elenca prima gli
   errori bloccanti.
4. Per dubbi o lacune (es. caso d'uso senza scenario testuale, direzione di una
   relazione incerta) **fai domande mirate all'utente** e proponi il testo della correzione, senza modificare i file dei casi d'uso; quando l'utente li ha corretti, ripeti i passi 1–3. Fa eccezione la trascrizione Mermaid di un'immagine, che è un file prodotto da SpecCheck e puoi correggere con le risposte confermate.

## Diagrammi in formato immagine (sperimentale)

Se l'utente fornisce un'immagine e il modello in uso supporta la visione:

1. Leggi l'immagine e trascrivi **solo** ciò che vedi in un file Mermaid
   accanto all'immagine (es. `diagramma.png` → `diagramma.mmd`), con
   l'intestazione obbligatoria:

   ```text
   %% speccheck: extraction=vlm confidence=0.6 source=diagramma.png
   flowchart LR
     ACT_CLIENTE([Cliente])
     UC01(UC-01 Effettua ordine)
     ACT_CLIENTE --> UC01
   ```

2. Non inventare attori, casi d'uso o relazioni: se un elemento è illeggibile
   scrivilo come commento `%% dubbio: ...` e chiedi conferma all'utente.
3. Esegui `speccheck_parse_artifacts`: gli elementi risultano marcati
   `extraction_method = vlm` con la confidenza dichiarata.
4. Ricorda all'utente che l'acquisizione da immagine va verificata a mano.

Se il modello non supporta immagini, dillo e chiedi un formato testuale.
