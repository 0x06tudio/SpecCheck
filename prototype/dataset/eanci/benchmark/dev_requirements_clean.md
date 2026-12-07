# Specifica dei Requisiti — Modulo eANCI (Set Dev, Baseline Pulita)

Documento di specifica in formato Markdown derivato dai 12 Casi d'Uso del sottoinsieme `dev` (`split.json`, seed 42) del sistema comunale **eANCI**, riformulato in stile propositivo per il confronto semantico nel PoC di SpecCheck.

---

## 1. Autenticazione e Gestione Credenziali

### RF-DEV-01 — Accesso al sistema per gli Impiegati
Il sistema deve fornire un modulo di autenticazione per il profilo Impiegato, presentando un form di login con campi nome utente e password, verificando la validità delle credenziali rispetto ai dati memorizzati e abilitando la sessione operativa solo in caso di riscontro positivo. In presenza di credenziali non valide deve attivare la gestione dati errati (`DatiErrati`), mentre in caso di indisponibilità applicativa deve delegare a `ServizioNonDisponibile`.

### RNF-DEV-01 — Vincoli sintattici su credenziali Impiegato
Lo username dell'impiegato deve esistere nel sistema, non essere vuoto, avere lunghezza inferiore a 30 caratteri ed essere composto dai caratteri `[a..zA..Z0..9 .-_]`. La password deve esistere nel sistema, avere lunghezza compresa tra 8 e 15 caratteri ed appartenere all'alfabeto `[a..zA..Z0..9.-_ * +!?,:; àèéìòù]`.

### RF-DEV-02 — Aggiornamento indirizzo e-mail Amministratore
Un amministratore già autenticato deve poter accedere alla vista di modifica e-mail, inserire un nuovo indirizzo tramite apposito form e confermarne il salvataggio persistente nel sistema. Eventuali errori nei dati devono attivare `DatiErrati`, mentre guasti tecnici devono invocare `ServizioNonDisponibile`.

### RF-DEV-03 — Cambio password per l'Impiegato
Un impiegato autenticato deve poter richiedere il cambio password compilando un form che richiede sia la password corrente sia la nuova password e confermando l'operazione. Il sistema deve notificare l'avvenuta modifica e respingere mediante `DatiErrati` una vecchia password errata o una nuova password di lunghezza inferiore a 8 caratteri, gestendo eventuali guasti tramite `ServizioNonDisponibile`.

### RF-DEV-04 — Recupero password Cittadino
Un cittadino deve poter avviare la procedura di recupero password inserendo il proprio nome utente e il codice della carta d'identità; previa verifica della correttezza dei dati, il sistema deve inviare la password all'indirizzo e-mail registrato del cittadino. In caso di dati assenti o non validi deve attivare `DatiErrati`, e in caso di malfunzionamenti `ServizioNonDisponibile`.

### RNF-DEV-02 — Validazione parametri di recupero password Cittadino
Lo username fornito per il recupero deve essere associato al possessore della carta d'identità, esistere nel sistema, non essere vuoto, avere lunghezza inferiore a 30 caratteri e contenere solo `[a..zA..Z0..9 .-_]`. Il codice della carta d'identità deve essere presente nel sistema, rispettare il formato `XXnnnnnnn` (2 lettere seguite da 7 cifre) ed avere lunghezza esattamente pari a 9 caratteri.

---

## 2. Anagrafica Cittadini

### RF-DEV-05 — Inserimento nuovo Cittadino da parte dell'Impiegato
Un impiegato autenticato deve poter aprire la maschera di registrazione anagrafica, inserire i dati del nuovo cittadino e sottomettere la richiesta. Il sistema deve verificare che il cittadino non sia già registrato nel database prima di completare l'inserimento; in caso di duplicato/matricola già esistente deve richiamare `DatiErrati`, e per guasti tecnici `ServizioNonDisponibile`.

### RNF-DEV-03 — Vincoli sui campi anagrafici del Cittadino
Nella registrazione di un cittadino:
- nome, cognome e luogo di nascita devono usare caratteri `[a..zA..Z ' àéèìòù]`, non essere vuoti e avere lunghezza inferiore a 30 caratteri;
- il Codice Fiscale deve rispettare la normativa vigente ed avere lunghezza fissa di 16 caratteri;
- la data di nascita deve essere una data reale nel formato numerico `gg/mm/aaaa` (giorno 1–31, mese 1–12, anno dal 1900 ad oggi);
- l'indirizzo e-mail deve avere formato `x@x.x`, non essere vuoto e avere lunghezza inferiore a 30 caratteri;
- l'identificativo del Nucleo Familiare deve esistere nel sistema, contenere esclusivamente cifre ed essere maggiore di 0.

---

## 3. Pratiche Amministrative e Carte d'Identità

### RF-DEV-06 — Visualizzazione elenco pratiche del Cittadino
Un cittadino autenticato deve poter accedere alla propria area pratiche (Carte d'Identità e Cambi di Residenza) per visualizzare le pratiche che lo riguardano, con la possibilità di avviare dalla stessa vista la modifica (`ModificaPratica`) o la cancellazione (`CancellaPratica`), oltre alla gestione guasti `ServizioNonDisponibile`.

### RF-DEV-07 — Modifica di una pratica non inizializzata
A estensione della visualizzazione pratica, un cittadino autenticato deve poter modificare i dati di una pratica (Carta d'Identità o Cambio Residenza) purché non sia già stata inizializzata: il sistema espone il form di modifica, acquisisce i nuovi dati e salva le variazioni, delegando a `ServizioNonDisponibile` in caso di errori tecnici.

### RF-DEV-08 — Cancellazione di una pratica non inizializzata
A estensione della visualizzazione pratica, un cittadino autenticato deve poter richiedere la cancellazione di una pratica (Carta d'Identità o Cambio Residenza) non ancora inizializzata; il sistema deve chiedere conferma esplicita e, solo dopo la conferma dell'utente, eliminare la pratica (lasciando la possibilità di annullare senza conferma o gestire guasti via `ServizioNonDisponibile`).

### RF-DEV-09 — Gestione rifiuto richiesta Carta d'Identità
A estensione della richiesta carta d'identità, un impiegato autenticato deve poter consultare la notifica ricevuta, esaminare la richiesta del cittadino, rifiutare la procedura qualora rilevi errori nei dati e far inviare dal sistema una notifica via e-mail al cittadino richiedente con l'esito negativo.

### RF-DEV-10 — Richiesta rinnovo Carta d'Identità
Un cittadino autenticato deve poter avviare il rinnovo della propria carta d'identità tramite apposito comando; il sistema deve trasmettere la richiesta all'impiegato competente e produrre il documento necessario affinché il cittadino si presenti allo sportello per completare il rinnovo, invocando `ServizioNonDisponibile` in caso di indisponibilità.

### RF-DEV-11 — Segnalazione smarrimento Carta d'Identità
Un cittadino autenticato deve poter segnalare lo smarrimento della carta d'identità tramite apposito comando; il sistema deve inoltrare immediatamente la notifica all'impiegato competente e predisporre il documento per l'ufficio, prevedendo che il cittadino si rechi allo sportello con copia della denuncia di smarrimento e gestendo eventuali indisponibilità via `ServizioNonDisponibile`.

---

## 4. Certificati Anagrafici e di Stato Civile

### RF-DEV-12 — Richiesta certificati per terze persone
Un cittadino autenticato deve poter selezionare la tipologia di certificato desiderata (anagrafico o di stato civile), compilare il form con i dati della persona interessata, far memorizzare al sistema i dati del richiedente e dell'interessato, visualizzare l'anteprima del certificato, scegliere modalità di pagamento e spedizione e ricevere l'invio del certificato da parte del sistema (gestendo eventuali errori con `ServizioNonDisponibile`).

### RNF-DEV-04 — Motivazione per richiesta certificato per non parenti
Qualora il cittadino richiedente non sia un parente stretto della persona interessata, il sistema deve richiedere e acquisire una motivazione valida della richiesta del certificato nei dati inseriti.
