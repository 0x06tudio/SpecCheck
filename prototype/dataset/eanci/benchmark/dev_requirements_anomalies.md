# Specifica dei Requisiti — Modulo eANCI (Set Dev con Anomalie Controllate)

Documento di test per la verifica di tracciabilità **Casi d'Uso ↔ Requisiti** del PoC di SpecCheck. Contiene mutazioni controllate rispetto ai 12 UC del set `dev` (`COVERED`, `PARTIAL`, `CONTRADICTION`, `MISSING` e requisiti non tracciati / `GOLD_PLATING`).

---

## 1. Autenticazione e Gestione Credenziali

### RF-ANOM-01 — Accesso al sistema per gli Impiegati
Il sistema deve fornire un modulo di autenticazione per il profilo Impiegato, presentando un form di login con campi nome utente e password, verificando le credenziali rispetto ai dati memorizzati e consentendo l'accesso solo se corrette. Errori di autenticazione attivano `DatiErrati`; errori tecnici attivano `ServizioNonDisponibile`.

### RNF-ANOM-01 — Vincoli sintattici su credenziali Impiegato
Lo username dell'impiegato deve esistere nel sistema, non essere vuoto, avere lunghezza inferiore a 30 caratteri ed essere composto dai caratteri `[a..zA..Z0..9 .-_]`. La password deve esistere nel sistema, avere lunghezza compresa tra 8 e 15 caratteri ed appartenere all'alfabeto `[a..zA..Z0..9.-_ * +!?,:; àèéìòù]`.

### RF-ANOM-02 — Aggiornamento indirizzo e-mail Amministratore
Un amministratore autenticato deve poter accedere al form di modifica e-mail, inserire il nuovo indirizzo e confermare l'aggiornamento; il sistema salva la nuova e-mail e gestisce eventuali errori tramite `DatiErrati` o `ServizioNonDisponibile`.

### RF-ANOM-03 — Cambio password per l'Impiegato
Un impiegato autenticato deve poter modificare la propria password inserendo vecchia password e nuova password e confermando l'operazione. Il sistema notifica l'avvenuta modifica e richiama `DatiErrati` se la vecchia password è errata o la nuova ha meno di 8 caratteri, oppure `ServizioNonDisponibile` in caso di guasti.

### RF-ANOM-04 — Recupero password Cittadino (Parziale)
Un cittadino deve poter avviare il recupero password inserendo esclusivamente il proprio nome utente; il sistema verifica la presenza dello username e invia la password all'indirizzo e-mail registrato, attivando `DatiErrati` o `ServizioNonDisponibile` in caso di errore. *(Omette l'acquisizione e validazione del codice Carta d'Identità formato `XXnnnnnnn` da 9 caratteri).*

---

## 2. Anagrafica Cittadini

### RF-ANOM-05 — Inserimento nuovo Cittadino (Parziale)
Un impiegato autenticato deve poter aprire il form di registrazione di un nuovo cittadino e sottomettere i dati anagrafici (nome, cognome, codice fiscale da 16 caratteri, data di nascita `gg/mm/aaaa`, luogo di nascita, e-mail `x@x.x`) affinché il sistema registri la scheda anagrafica, delegando a `ServizioNonDisponibile` in caso di guasti. *(Omette la verifica di unicità/duplicato con `DatiErrati` e tutti i vincoli sull'ID del Nucleo Familiare).*

---

## 3. Pratiche Amministrative e Carte d'Identità

### RF-ANOM-06 — Modifica di una pratica non inizializzata
A estensione della visualizzazione pratica, un cittadino autenticato deve poter selezionare la modifica di una pratica (Carta d'Identità o Cambio Residenza) non ancora inizializzata, compilare il form proposto e salvare le modifiche nel sistema, invocando `ServizioNonDisponibile` in caso di errore tecnico.

### RF-ANOM-07 — Cancellazione immediata della pratica (Parziale)
A estensione della visualizzazione pratica, un cittadino autenticato deve poter cancellare una pratica premendo l'apposito pulsante, determinandone l'eliminazione immediata dal database senza richiedere ulteriori conferme intermedie e senza vincoli sullo stato di inizializzazione della pratica; i guasti tecnici invocano `ServizioNonDisponibile`.

### RF-ANOM-08 — Rifiuto richiesta Carta d'Identità gestito dal Cittadino (Contraddizione)
Il Cittadino autenticato può rifiutare autonomamente la propria pratica di creazione della Carta d'Identità accedendo alla notifica di richiesta. In caso di rifiuto il sistema chiude la pratica silenziosamente senza inviare alcuna notifica via e-mail al cittadino.

### RF-ANOM-09 — Rinnovo Carta d'Identità interamente telematico (Contraddizione)
Un cittadino autenticato deve poter completare l'intero rinnovo della propria Carta d'Identità esclusivamente online tramite portale automatico, senza alcun invio di richiesta all'impiegato competente e senza necessità di recarsi fisicamente allo sportello comunale.

### RF-ANOM-10 — Segnalazione smarrimento Carta d'Identità
Un cittadino autenticato deve poter segnalare lo smarrimento della carta d'identità tramite apposito comando; il sistema invia immediatamente una notifica all'impiegato competente e genera il documento per l'ufficio affinché il cittadino si presenti con copia della denuncia di smarrimento, gestendo guasti tramite `ServizioNonDisponibile`.

---

## 4. Certificati Anagrafici e di Stato Civile

### RF-ANOM-11 — Richiesta certificati per terze persone
Un cittadino autenticato deve poter selezionare un certificato anagrafico o di stato civile, inserire i dati della persona interessata (indicando una motivazione valida qualora non sia parente stretto), far memorizzare i dati di richiedente e interessato, visualizzare il certificato, scegliere pagamento e spedizione e ricevere l'invio del certificato, gestendo errori tecnici tramite `ServizioNonDisponibile`.

---

## 5. Requisiti Aggiuntivi Non Tracciati (Scope Creep)

### RF-GP-01 — Esportazione mensile report statistici firmati digitalmente
Il sistema deve generare automaticamente il primo giorno di ogni mese un report statistico aggregato delle pratiche evase in formato PDF/A con firma digitale remota PAdES e archiviarlo sul protocollo informatico comunale.

### RNF-GP-02 — Autenticazione obbligatoria a due fattori tramite SPID/CIE
Tutti gli accessi al portale da parte di cittadini e impiegati devono avvenire esclusivamente tramite identità digitale SPID di livello 2 o CIE con tempo di risposta del callback OIDC inferiore a 500 ms.
