# Indice Casi d'Uso eANCI

Totale casi d'uso normalizzati: **139**

| ID | Artefatto | Nome | Formalismo | Attori | Include | Estende |
| :--- | :--- | :--- | :---: | :--- | :--- | :--- |
| [UC-EA-001](UC-EA-001.md) | `EA1` | AutenticazioneAmministratore | `L2` | ACT-AMMINISTRATORE | UC-EA-138, UC-EA-139 | - |
| [UC-EA-002](UC-EA-002.md) | `EA2` | AutenticazioneCittadino | `L2` | ACT-CITTADINO | UC-EA-138, UC-EA-139 | - |
| [UC-EA-003](UC-EA-003.md) | `EA3` | AutenticazioneImpiegato | `L2` | ACT-IMPIEGATO | UC-EA-138, UC-EA-139 | - |
| [UC-EA-004](UC-EA-004.md) | `EA4` | CancellazioneCittadino | `L2` | ACT-IMPIEGATO | UC-EA-139 | - |
| [UC-EA-005](UC-EA-005.md) | `EA5` | CancellazioneImpiegato | `L2` | ACT-AMMINISTRATORE | UC-EA-024, UC-EA-139 | - |
| [UC-EA-006](UC-EA-006.md) | `EA6` | InserimentoCittadino | `L2` | ACT-IMPIEGATO | UC-EA-138, UC-EA-139 | - |
| [UC-EA-007](UC-EA-007.md) | `EA7` | InserimentoImpiegato | `L2` | ACT-AMMINISTRATORE | UC-EA-138, UC-EA-139 | - |
| [UC-EA-008](UC-EA-008.md) | `EA8` | LogoutAmministratore | `L2` | ACT-AMMINISTRATORE | - | - |
| [UC-EA-009](UC-EA-009.md) | `EA9` | LogoutCittadino | `L2` | ACT-CITTADINO | - | - |
| [UC-EA-010](UC-EA-010.md) | `EA10` | LogoutImpiegato | `L2` | ACT-IMPIEGATO | - | - |
| [UC-EA-011](UC-EA-011.md) | `EA11` | ModificaCittadino | `L2` | ACT-IMPIEGATO | UC-EA-139 | - |
| [UC-EA-012](UC-EA-012.md) | `EA12` | ModificaEMailAmministratore | `L2` | ACT-AMMINISTRATORE | UC-EA-138, UC-EA-139 | - |
| [UC-EA-013](UC-EA-013.md) | `EA13` | ModificaEMailCittadino | `L2` | ACT-CITTADINO | UC-EA-138, UC-EA-139 | - |
| [UC-EA-014](UC-EA-014.md) | `EA14` | ModificaEMailImpiegato | `L2` | ACT-IMPIEGATO | UC-EA-138, UC-EA-139 | - |
| [UC-EA-015](UC-EA-015.md) | `EA15` | ModificaImpiegato | `L2` | ACT-AMMINISTRATORE | UC-EA-024, UC-EA-139 | - |
| [UC-EA-016](UC-EA-016.md) | `EA16` | ModificaPasswordAmministratore | `L2` | ACT-AMMINISTRATORE | UC-EA-138, UC-EA-139 | - |
| [UC-EA-017](UC-EA-017.md) | `EA17` | ModificaPasswordCittadino | `L2` | ACT-CITTADINO | UC-EA-138, UC-EA-139 | - |
| [UC-EA-018](UC-EA-018.md) | `EA18` | ModificaPasswordImpiegato | `L2` | ACT-IMPIEGATO | UC-EA-138, UC-EA-139 | - |
| [UC-EA-019](UC-EA-019.md) | `EA19` | RecuperaPasswordCittadino | `L2` | ACT-CITTADINO | UC-EA-138, UC-EA-139 | - |
| [UC-EA-020](UC-EA-020.md) | `EA20` | RecuperoPasswordAmministratore | `L2` | ACT-AMMINISTRATORE | UC-EA-138, UC-EA-139 | - |
| [UC-EA-021](UC-EA-021.md) | `EA21` | RecuperoPasswordImpiegato | `L2` | ACT-IMPIEGATO | UC-EA-138, UC-EA-139 | - |
| [UC-EA-022](UC-EA-022.md) | `EA22` | RegistrazioneCittadino | `L2` | ACT-CITTADINO | UC-EA-138, UC-EA-139 | - |
| [UC-EA-023](UC-EA-023.md) | `EA23` | RegistrazioneCittadino | `L2` | ACT-CITTADINO | UC-EA-138, UC-EA-139 | - |
| [UC-EA-024](UC-EA-024.md) | `EA24` | RicercaImpiegato | `L2` | ACT-AMMINISTRATORE | UC-EA-138, UC-EA-005, UC-EA-015, UC-EA-139 | - |
| [UC-EA-025](UC-EA-025.md) | `EA25` | CambioDiResidenza | `L2` | ACT-CITTADINO, ACT-IMPIEGATO | UC-EA-139 | - |
| [UC-EA-026](UC-EA-026.md) | `EA26` | CambioDiResidenzaAltroComune | `L2` | ACT-CITTADINO, ACT-IMPIEGATO | UC-EA-139 | - |
| [UC-EA-027](UC-EA-027.md) | `EA27` | CambioStatoDiFamiglia | `L2` | ACT-CITTADINO, ACT-IMPIEGATO | UC-EA-139 | - |
| [UC-EA-028](UC-EA-028.md) | `EA28` | CancellaPratica | `L2` | ACT-CITTADINO | UC-EA-139 | UC-EA-041 |
| [UC-EA-029](UC-EA-029.md) | `EA29` | ModificaPratica | `L2` | ACT-CITTADINO | UC-EA-139 | UC-EA-041 |
| [UC-EA-030](UC-EA-030.md) | `EA30` | RichiestaCartaDiIdentita | `L2` | ACT-CITTADINO, ACT-IMPIEGATO | UC-EA-032, UC-EA-031, UC-EA-139 | - |
| [UC-EA-031](UC-EA-031.md) | `EA31` | RichiestaCartaDiIdentitàAccettata | `L2` | ACT-IMPIEGATO, ACT-CITTADINO | - | UC-EA-030 |
| [UC-EA-032](UC-EA-032.md) | `EA32` | RichiestaCartaDiIdentitàRifiutata | `L2` | ACT-IMPIEGATO, ACT-CITTADINO | - | UC-EA-030 |
| [UC-EA-033](UC-EA-033.md) | `EA33` | RichiestaCertificati | `L2` | ACT-CITTADINO | UC-EA-138, UC-EA-139 | - |
| [UC-EA-034](UC-EA-034.md) | `EA34` | RichiestaCertificatiTerzi | `L2` | ACT-CITTADINO | UC-EA-139 | - |
| [UC-EA-035](UC-EA-035.md) | `EA35` | RichiestaDiMatrimonio | `L2` | ACT-CITTADINO, ACT-IMPIEGATO | UC-EA-139 | - |
| [UC-EA-036](UC-EA-036.md) | `EA36` | RichiestaStatoDiFamiglia | `L2` | ACT-CITTADINO | UC-EA-139 | - |
| [UC-EA-037](UC-EA-037.md) | `EA37` | RinnovoCardaD'identita | `L2` | ACT-CITTADINO, ACT-IMPIEGATO | UC-EA-139 | - |
| [UC-EA-038](UC-EA-038.md) | `EA38` | SmarrimentoCartaD'identita | `L2` | ACT-CITTADINO, ACT-IMPIEGATO | UC-EA-139 | - |
| [UC-EA-039](UC-EA-039.md) | `EA39` | SmarrimentoTesseraElettorale | `L2` | ACT-CITTADINO, ACT-IMPIEGATO | UC-EA-139 | - |
| [UC-EA-040](UC-EA-040.md) | `EA40` | RichiestaTesseraElettorale | `L2` | ACT-CITTADINO, ACT-IMPIEGATO | UC-EA-139 | - |
| [UC-EA-041](UC-EA-041.md) | `EA41` | VisualizzazionePratica | `L2` | ACT-CITTADINO | UC-EA-028, UC-EA-029, UC-EA-139 | - |
| [UC-EA-042](UC-EA-042.md) | `EA42` | PraticaAccettata | `L2` | ACT-IMPIEGATO, ACT-CITTADINO | UC-EA-139, UC-EA-049, UC-EA-048, UC-EA-058, UC-EA-045, UC-EA-050, UC-EA-047, UC-EA-057 | - |
| [UC-EA-043](UC-EA-043.md) | `EA43` | PraticaRespinta | `L2` | ACT-IMPIEGATO, ACT-CITTADINO | UC-EA-139, UC-EA-049, UC-EA-048, UC-EA-058, UC-EA-045, UC-EA-050, UC-EA-047, UC-EA-057 | - |
| [UC-EA-044](UC-EA-044.md) | `EA44` | VisualizzaPraticheAttesaImpiegato | `L2` | ACT-IMPIEGATO | UC-EA-054, UC-EA-139 | - |
| [UC-EA-045](UC-EA-045.md) | `EA45` | AccoglienzaNotturna | `L2` | ACT-UTENTE, ACT-UFFICIO-SERVIZI-SOCIALI | UC-EA-138, UC-EA-139 | - |
| [UC-EA-046](UC-EA-046.md) | `EA46` | AssegnoMalattia | `L2` | ACT-UTENTE | UC-EA-139 | - |
| [UC-EA-047](UC-EA-047.md) | `EA47` | AssistenzaAlloggiativi | `L2` | ACT-UTENTE, ACT-UFFICIO-SERVIZI-SOCIALI | UC-EA-138, UC-EA-139 | - |
| [UC-EA-048](UC-EA-048.md) | `EA48` | AssistenzaDomiciliare | `L2` | ACT-UTENTE, ACT-UFFICIO-SERVIZI-SOCIALI | UC-EA-138, UC-EA-139 | - |
| [UC-EA-049](UC-EA-049.md) | `EA49` | AssistenzaEconomica | `L2` | ACT-UTENTE, ACT-UFFICIO-SERVIZI-SOCIALI | UC-EA-138, UC-EA-139 | - |
| [UC-EA-050](UC-EA-050.md) | `EA50` | AssistenzaRagazzeMadriMinori | `L2` | ACT-UTENTE, ACT-UFFICIO-SERVIZI-SOCIALI | UC-EA-138, UC-EA-139 | - |
| [UC-EA-051](UC-EA-051.md) | `EA51` | AssistenzaResidenziale | `L2` | ACT-UTENTE, ACT-ASL | UC-EA-138, UC-EA-139 | - |
| [UC-EA-052](UC-EA-052.md) | `EA52` | FondiVittimeUsura | `L2` | ACT-UTENTE | UC-EA-139 | - |
| [UC-EA-053](UC-EA-053.md) | `EA53` | IndennitaAccompagnamento | `L2` | ACT-UTENTE | UC-EA-036, UC-EA-033, UC-EA-139 | - |
| [UC-EA-054](UC-EA-054.md) | `EA54` | MostraPraticaAttesaImpiegato | `L2` | ACT-IMPIEGATO | UC-EA-044, UC-EA-042, UC-EA-043, UC-EA-139 | - |
| [UC-EA-055](UC-EA-055.md) | `EA55` | PianoZonaAssistenza | `L2` | ACT-UTENTE | UC-EA-139 | - |
| [UC-EA-056](UC-EA-056.md) | `EA56` | QualificaReduceGuerra | `L2` | ACT-UTENTE | UC-EA-033, UC-EA-139 | - |
| [UC-EA-057](UC-EA-057.md) | `EA57` | RilascioParcheggioDisabili | `L2` | ACT-UTENTE, ACT-COMANDO-VIGILI-URBANI | UC-EA-138, UC-EA-139 | - |
| [UC-EA-058](UC-EA-058.md) | `EA58` | ServizioMobilitaDisabili | `L2` | ACT-UTENTE, ACT-UFFICIO-SERVIZI-SOCIALI | UC-EA-138, UC-EA-139 | - |
| [UC-EA-059](UC-EA-059.md) | `EA59` | CancellaIscrizioneNewsInformagiovani | `L2` | ACT-CITTADINO | UC-EA-139 | - |
| [UC-EA-060](UC-EA-060.md) | `EA60` | CancellazioneCardGiovani | `L2` | ACT-CITTADINO | UC-EA-138, UC-EA-139 | - |
| [UC-EA-061](UC-EA-061.md) | `EA61` | CardAnnullata | `L2` | ACT-CITTADINO | - | UC-EA-065 |
| [UC-EA-062](UC-EA-062.md) | `EA62` | EliminazionePrenotazioneColloquio | `L2` | ACT-CITTADINO | - | UC-EA-071 |
| [UC-EA-063](UC-EA-063.md) | `EA63` | InformazioniConsultorioGiovani | `L2` | ACT-CITTADINO | UC-EA-069, UC-EA-071 | - |
| [UC-EA-064](UC-EA-064.md) | `EA64` | InformazioniInformagiovani | `L2` | ACT-CITTADINO | UC-EA-139 | - |
| [UC-EA-065](UC-EA-065.md) | `EA65` | IscrizioneCardGiovani | `L2` | ACT-CITTADINO | UC-EA-139, UC-EA-138, UC-EA-061 | - |
| [UC-EA-066](UC-EA-066.md) | `EA66` | IscrizioneNewsInformagiovani | `L2` | ACT-CITTADINO | UC-EA-139, UC-EA-068 | - |
| [UC-EA-067](UC-EA-067.md) | `EA67` | ModificaPrenotazioneColloquio | `L2` | ACT-CITTADINO | - | UC-EA-071 |
| [UC-EA-068](UC-EA-068.md) | `EA68` | NewsAnnullato | `L2` | ACT-CITTADINO | - | UC-EA-066 |
| [UC-EA-069](UC-EA-069.md) | `EA69` | PrenotazioneColloquio | `L2` | ACT-CITTADINO | UC-EA-139, UC-EA-070 | UC-EA-063 |
| [UC-EA-070](UC-EA-070.md) | `EA70` | PrenotazioneColloquioAnnullato | `L2` | ACT-CITTADINO | - | UC-EA-069 |
| [UC-EA-071](UC-EA-071.md) | `EA71` | VisualizzazionePrenotazioneConsultorio | `L2` | ACT-CITTADINO | UC-EA-067 | - |
| [UC-EA-072](UC-EA-072.md) | `EA72` | CancellaInformazione | `L2` | ACT-IMPIEGATO | UC-EA-139 | - |
| [UC-EA-073](UC-EA-073.md) | `EA73` | InformazioniBiblioteche | `L2` | ACT-CITTADINO | - | - |
| [UC-EA-074](UC-EA-074.md) | `EA74` | InformazioniEventiNelTerritorio | `L2` | ACT-CITTADINO | - | - |
| [UC-EA-075](UC-EA-075.md) | `EA75` | InformazioniMusei | `L2` | ACT-CITTADINO | - | - |
| [UC-EA-076](UC-EA-076.md) | `EA76` | InformazioniPromozioneTerritoriale | `L2` | ACT-CITTADINO | - | - |
| [UC-EA-077](UC-EA-077.md) | `EA77` | InserimentoInformazione | `L2` | ACT-IMPIEGATO | UC-EA-139 | - |
| [UC-EA-078](UC-EA-078.md) | `EA78` | ModificaInformazione | `L2` | ACT-IMPIEGATO | UC-EA-139 | - |
| [UC-EA-079](UC-EA-079.md) | `EA79` | VisualizzaInformazioni | `L2` | ACT-CITTADINO | UC-EA-139 | - |
| [UC-EA-080](UC-EA-080.md) | `EA80` | Comunicazioni | `L2` | ACT-CITTADINO, ACT-IMPIEGATO | UC-EA-138, UC-EA-139 | - |
| [UC-EA-081](UC-EA-081.md) | `EA81` | DefinizioneIllecitiEdilizi | `L2` | ACT-CITTADINO, ACT-IMPIEGATO | UC-EA-138, UC-EA-139 | - |
| [UC-EA-082](UC-EA-082.md) | `EA82` | DichiarazioneSostitutivaAttoNotorieta | `L2` | ACT-CITTADINO, ACT-IMPIEGATO | UC-EA-138, UC-EA-139 | - |
| [UC-EA-083](UC-EA-083.md) | `EA83` | VisionePianoRegolatore | `L2` | ACT-CITTADINO | UC-EA-139 | - |
| [UC-EA-084](UC-EA-084.md) | `EA84` | PresentareProgettoEdilizio | `L2` | ACT-CITTADINO, ACT-IMPIEGATO | UC-EA-138, UC-EA-139 | - |
| [UC-EA-085](UC-EA-085.md) | `EA85` | RicercaFascicoloEdilizio | `L2` | ACT-CITTADINO | UC-EA-138, UC-EA-139, UC-EA-087 | - |
| [UC-EA-086](UC-EA-086.md) | `EA86` | RichiestaAutorizzazioni | `L2` | ACT-CITTADINO, ACT-IMPIEGATO | UC-EA-138, UC-EA-139 | - |
| [UC-EA-087](UC-EA-087.md) | `EA87` | RichiestaCopiaFascicoloEdilizio | `L2` | ACT-CITTADINO, ACT-IMPIEGATO | UC-EA-085, UC-EA-139 | - |
| [UC-EA-088](UC-EA-088.md) | `EA88` | RichiestaDefinizioneCondono | `L2` | ACT-CITTADINO, ACT-IMPIEGATO | UC-EA-138, UC-EA-139 | - |
| [UC-EA-089](UC-EA-089.md) | `EA89` | RichiestaNumeroCivico | `L2` | ACT-CITTADINO, ACT-IMPIEGATO | UC-EA-138, UC-EA-139 | - |
| [UC-EA-090](UC-EA-090.md) | `EA90` | RichiestaServizioCatastale | `L2` | ACT-CITTADINO, ACT-IMPIEGATO | UC-EA-138, UC-EA-139 | - |
| [UC-EA-091](UC-EA-091.md) | `EA91` | RilascioCertificati | `L2` | ACT-CITTADINO, ACT-IMPIEGATO | UC-EA-138, UC-EA-139 | - |
| [UC-EA-092](UC-EA-092.md) | `EA92` | VisioneCircolari | `L2` | ACT-CITTADINO | UC-EA-139 | - |
| [UC-EA-093](UC-EA-093.md) | `EA93` | AggiornaAnalisiAmbientali | `L2` | ACT-IMPIEGATO | UC-EA-139 | - |
| [UC-EA-094](UC-EA-094.md) | `EA94` | AggiornaBandiEConcorsi | `L2` | ACT-IMPIEGATO | UC-EA-139 | - |
| [UC-EA-095](UC-EA-095.md) | `EA95` | AggiornaCondizioniAtmosferiche | `L2` | ACT-IMPIEGATO | UC-EA-139 | - |
| [UC-EA-096](UC-EA-096.md) | `EA96` | AttivitàUtili | `L2` | ACT-CITTADINO | UC-EA-098, UC-EA-110 | UC-EA-139 |
| [UC-EA-097](UC-EA-097.md) | `EA97` | BandiEConcorsi | `L2` | ACT-CITTADINO | - | UC-EA-139 |
| [UC-EA-098](UC-EA-098.md) | `EA98` | Boschi | `L2` | ACT-CITTADINO | - | UC-EA-139 |
| [UC-EA-099](UC-EA-099.md) | `EA99` | CheTempoFa | `L2` | ACT-CITTADINO | - | UC-EA-139 |
| [UC-EA-100](UC-EA-100.md) | `EA100` | ComeDiventareVolontari | `L2` | ACT-CITTADINO | UC-EA-103 | UC-EA-139 |
| [UC-EA-101](UC-EA-101.md) | `EA101` | Comitato | `L2` | ACT-CITTADINO | - | UC-EA-139 |
| [UC-EA-102](UC-EA-102.md) | `EA102` | DownloadIscrizione | `L2` | ACT-CITTADINO | UC-EA-113 | UC-EA-139 |
| [UC-EA-103](UC-EA-103.md) | `EA103` | DownloadModulo | `L2` | ACT-CITTADINO | UC-EA-100 | UC-EA-139 |
| [UC-EA-104](UC-EA-104.md) | `EA104` | GestioneModifiche | `L2` | ACT-IMPIEGATO | UC-EA-095, UC-EA-093, UC-EA-094 | UC-EA-139 |
| [UC-EA-105](UC-EA-105.md) | `EA105` | Incendi | `L2` | ACT-CITTADINO | - | UC-EA-139 |
| [UC-EA-106](UC-EA-106.md) | `EA106` | MonitoraggioIdro-pluviometrico | `L2` | ACT-CITTADINO | - | UC-EA-139 |
| [UC-EA-107](UC-EA-107.md) | `EA107` | MonitoraggioVulcanico | `L2` | ACT-CITTADINO | - | UC-EA-139 |
| [UC-EA-108](UC-EA-108.md) | `EA108` | NumeriUtili | `L2` | ACT-CITTADINO | - | UC-EA-139 |
| [UC-EA-109](UC-EA-109.md) | `EA109` | ProtezioneCivile | `L2` | ACT-CITTADINO | - | UC-EA-139 |
| [UC-EA-110](UC-EA-110.md) | `EA110` | Rifiuti | `L2` | ACT-CITTADINO | UC-EA-115 | UC-EA-139 |
| [UC-EA-111](UC-EA-111.md) | `EA111` | Rischi | `L2` | ACT-CITTADINO | UC-EA-105, UC-EA-117, UC-EA-114, UC-EA-112, UC-EA-106 | UC-EA-139 |
| [UC-EA-112](UC-EA-112.md) | `EA112` | SanitarioAntropico | `L2` | ACT-CITTADINO | - | UC-EA-139 |
| [UC-EA-113](UC-EA-113.md) | `EA113` | ServizioCivile | `L2` | ACT-CITTADINO | UC-EA-102 | UC-EA-139 |
| [UC-EA-114](UC-EA-114.md) | `EA114` | Sismico | `L2` | ACT-CITTADINO | - | UC-EA-139 |
| [UC-EA-115](UC-EA-115.md) | `EA115` | VisualizzaRisultatiTossicologiciAmbientali | `L2` | ACT-CITTADINO, ACT-UTENTEREGISTRATO | - | UC-EA-139 |
| [UC-EA-116](UC-EA-116.md) | `EA116` | Volontariato | `L2` | ACT-CITTADINO | UC-EA-100 | UC-EA-139 |
| [UC-EA-117](UC-EA-117.md) | `EA117` | Vulcanico | `L2` | ACT-CITTADINO | UC-EA-107 | UC-EA-139 |
| [UC-EA-118](UC-EA-118.md) | `EA118` | CalcolaImporto | `L2` | ACT-CITTADINO | UC-EA-119, UC-EA-138, UC-EA-139 | - |
| [UC-EA-119](UC-EA-119.md) | `EA119` | CalcolaImportoNonRiuscito | `L2` | ACT-CITTADINO | - | UC-EA-118 |
| [UC-EA-120](UC-EA-120.md) | `EA120` | ContestaMulta | `L2` | ACT-CITTADINO | UC-EA-139 | UC-EA-125 |
| [UC-EA-121](UC-EA-121.md) | `EA121` | ICI | `L2` | ACT-CITTADINO | UC-EA-126, UC-EA-139 | - |
| [UC-EA-122](UC-EA-122.md) | `EA122` | IPPA | `L2` | ACT-CITTADINO | UC-EA-126, UC-EA-139 | - |
| [UC-EA-123](UC-EA-123.md) | `EA123` | IRPEF | `L2` | ACT-CITTADINO | UC-EA-126, UC-EA-139 | - |
| [UC-EA-124](UC-EA-124.md) | `EA124` | Modulistica | `L2` | ACT-CITTADINO | UC-EA-139 | - |
| [UC-EA-125](UC-EA-125.md) | `EA125` | PagamentoMulte | `L2` | ACT-CITTADINO | UC-EA-126, UC-EA-120, UC-EA-138, UC-EA-139 | - |
| [UC-EA-126](UC-EA-126.md) | `EA126` | PagamentoNonRiuscito | `L2` | ACT-CITTADINO | - | UC-EA-121, UC-EA-123, UC-EA-134, UC-EA-135, UC-EA-122, UC-EA-125 |
| [UC-EA-127](UC-EA-127.md) | `EA127` | RicercaVerbaliMulte | `L2` | ACT-CITTADINO | UC-EA-139 | - |
| [UC-EA-128](UC-EA-128.md) | `EA128` | RichiestaIPPA | `L2` | ACT-CITTADINO, ACT-IMPIEGATO | UC-EA-129, UC-EA-130, UC-EA-138 | - |
| [UC-EA-129](UC-EA-129.md) | `EA129` | RichiestaIPPAAccettata | `L2` | ACT-IMPIEGATO | UC-EA-128 | - |
| [UC-EA-130](UC-EA-130.md) | `EA130` | RichiestaIPPARifiutata | `L2` | ACT-IMPIEGATO | UC-EA-128 | - |
| [UC-EA-131](UC-EA-131.md) | `EA131` | RichiestaTOSAP | `L2` | ACT-CITTADINO, ACT-IMPIEGATO | UC-EA-132, UC-EA-133, UC-EA-139, UC-EA-138 | - |
| [UC-EA-132](UC-EA-132.md) | `EA132` | RichiestaTOSAPAccettata | `L2` | ACT-IMPIEGATO | UC-EA-131 | - |
| [UC-EA-133](UC-EA-133.md) | `EA133` | RichiestaTOSAPRifiutata | `L2` | ACT-IMPIEGATO | UC-EA-131 | - |
| [UC-EA-134](UC-EA-134.md) | `EA134` | TIA | `L2` | ACT-CITTADINO | UC-EA-126, UC-EA-139 | - |
| [UC-EA-135](UC-EA-135.md) | `EA135` | TOSAP | `L2` | ACT-CITTADINO | UC-EA-126, UC-EA-139 | - |
| [UC-EA-136](UC-EA-136.md) | `EA136` | Modulistica | `L2` | ACT-CITTADINO | UC-EA-139 | - |
| [UC-EA-137](UC-EA-137.md) | `EA137` | ConsultazioneHelpOn-Line | `L2` | ACT-CITTADINO | - | - |
| [UC-EA-138](UC-EA-138.md) | `EA138` | DatiErrati | `L2` | ACT-CITTADINO | - | - |
| [UC-EA-139](UC-EA-139.md) | `EA139` | ServizioNonDisponibile | `L2` | ACT-CITTADINO | - | - |
