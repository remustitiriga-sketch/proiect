# Previzualizări pentru pull request-uri

## Pe scurt, pentru cadrele didactice

Imaginați-vă că un coleg căruia i-ați acordat drept de editare propune o schimbare la suportul de seminar. Înainte de a o distribui studenților, puteți deschide un link separat pentru a vedea cum arată materialul. Discutați propunerea și acceptați-o numai după verificare. Cititorii din exterior pot trimite sugestii din propriile copii (fork-uri), dar nu pot modifica proiectul nostru și nu declanșează publicarea automată. [Cine poate modifica materialele?](../05-resurse/acces-si-colaborare.md)

Funcția este pregătită în șablon. Nu trebuie să programați. Pentru proiectele publice, publicarea cu instrumentele standard GitHub este gratuită. Detaliile tehnice și estimările pentru conturile plătite sunt pentru aprofundare.

## Activare (o singură dată)

1. Creați un repository din șablon folosind **Use this template** sau integrați workflow-ul într-un proiect existent.
2. În Settings → Pages → Build and deployment, selectați **GitHub Actions**.
3. În Settings → Environments → github-pages, permiteți publicarea numai din ramura implicită. Verificați [drepturile de acces și regulile proiectului](../05-resurse/acces-si-colaborare.md). Nu este necesar un PAT sau o cheie de acces suplimentară.
4. În Actions, selectați workflow-ul **GitHub Pages — production and PR previews** și porniți-l manual din ramura implicită.

Versiunea oficială păstrează adresa existentă. Un PR #12 eligibil are preview la `/preview/pr-12/`, inclusiv `prezentare/` și `seminar/`. Fiecare publicare reconstruiește site-ul complet; nu este necesară ramura gh-pages. Aceasta ar dubla stocarea fără a oferi un avantaj în cazul unui deployment prin artefactul Pages.

## Comportament

- Push în ramura implicită: publicarea versiunii oficiale și regenerarea preview-urilor active.
- Deschiderea, actualizarea sau redeschiderea unui PR intern, fără statut de draft, de către o persoană cu drept de scriere: previzualizare actualizată.
- PR-urile din fork-uri externe: sarcinile Pages sunt ignorate înainte de alocarea unui runner; nu se publică preview și nu se postează comentarii automate.
- Închiderea, integrarea ori transformarea în draft: eliminarea preview-ului.
- Comentariu unic, actualizat de bot după publicarea reușită, cu linkuri și SHA.
- Linkurile de previzualizare către sursele GitHub indică SHA-ul PR-ului; editorul GitHub devine link de consultare a acelei versiuni.
- Previzualizările au noindex, nofollow și noarchive. Aceste metadate nu sunt control de acces.

## Depanare: preview-ul nu apare după deschiderea unui PR

Dacă verificările CI sunt verzi, dar lipsește comentariul cu linkul de preview, verificați separat workflow-ul **GitHub Pages — production and PR previews** din Actions. În proiectul original, la 4 decembrie 2026, PR #11 a avut două execuții `pull_request_target` cu `startup_failure`, fără joburi alocate, deși autorul avea drept de administrator și PR-ul era intern. Aceasta este compatibilă cu aplicarea politicii GitHub anunțate pentru 2 decembrie 2026; motivul exact trebuie confirmat în detaliile execuției/politicii aplicabile, nu dedus doar din status.

### Soluția imediată, fără schimbarea politicii

1. Deschideți **Actions → GitHub Pages — production and PR previews → Run workflow**.
2. Selectați ramura implicită (de exemplu `main`), nu ramura propunerii, și confirmați.
3. Verificați succesul joburilor build, deploy și notify. După publicare, comentariul botului indică adresa `/preview/pr-N/prezentare/` și SHA-ul propunerii.

Această execuție `workflow_dispatch` reconstruiește site-ul oficial din ramura implicită și toate preview-urile interne eligibile. Nu presupune merge al PR-ului. Un push pe ramura PR-ului nu declanșează publicarea Pages: starea Skipped este normală.

### Restabilirea declanșării automate

Consultați [politica oficială pull_request_target](https://docs.github.com/en/actions/reference/security/securely-using-pull_request_target). Administratorul verifică politicile Actions aplicabile repository-ului și organizației (Settings → Actions; Policies / Policy insights dacă sunt disponibile în cont). Confirmați că blocarea este într-adevăr cauzată de politica privind evenimentele. Dacă planul și politica superioară permit o excepție, autorizați explicit `pull_request_target` numai pentru repository-ul și workflow-ul Pages necesare, folosind cele mai restrânse condiții disponibile. Nu modificați drepturile implicite ale tokenului, protecțiile de checkout sau mediul github-pages. Nu activați evenimentul global pentru proiecte neimplicate. Dacă opțiunea nu este disponibilă, rămâne alternativa manuală din ramura implicită.

Verificați cu un PR intern de test și unul extern: primul trebuie să publice după autorizare, iar al doilea nu trebuie să aloce runner pentru Pages, să publice sau să primească un comentariu automat. Nu înlocuiți pur și simplu triggerul privilegiat cu `pull_request`; cele două evenimente au contexte și drepturi diferite.

## Limite de securitate

Workflow-ul exclude evenimentele din fork-uri și cele care vizează alte ramuri decât cea implicită înainte de alocarea unui runner. Evenimentele ignorate au un grup de concurență separat, astfel încât nu anulează o publicare autorizată aflată în așteptare. Pentru PR-uri interne, o verificare suplimentară consultă dreptul actual de scriere al persoanei care a declanșat evenimentul (inclusiv la reluarea execuției) și al autorului fiecărei propuneri. Dacă permisiunea nu poate fi confirmată, nu se publică. Un eveniment intern care trece filtrul inițial poate aloca un runner pentru verificarea permisiunilor, chiar dacă ulterior publicarea este refuzată. O propunere al cărei autor și-a pierdut accesul este retrasă la următoarea publicare autorizată.

**Politica GitHub pentru `pull_request_target`:** documentația oficială descrie blocarea implicită în anumite repository-uri publice, cu aplicarea politicii anunțată pentru 2 decembrie 2026 în proiectele afectate. Dacă Actions indică un eveniment blocat de politică, administratorul trebuie să evalueze [regulile GitHub](https://docs.github.com/en/actions/reference/security/securely-using-pull_request_target) și, numai dacă este permis și necesar, să autorizeze explicit acest eveniment printr-o politică aplicabilă proiectului. Nu dezactivați protecțiile pentru checkout sau alte repository-uri. Dacă politica nu permite evenimentul, folosiți Run workflow din ramura implicită pentru actualizarea manuală a previzualizărilor interne; publicarea la push în ramura implicită rămâne disponibilă.

GitHub Pages servește preview-urile de pe aceeași origine cu producția. De aceea, workflow-ul folosește pull_request_target, dar execută exclusiv codul aprobat din ramura implicită. Nu face checkout al ramurii PR și nu execută comenzi din contribuții. Numai sursele Markdown autorizate (cele două prezentări, ghidul de seminar și bibliografia, pentru care există o pagină aprobată) sunt preluate din SHA-ul PR-ului, ca date JSON, și interpretate de rendererul aprobat. Pe lângă aceste surse, imaginile raster din `docs/assets/` sunt sincronizate la SHA-ul PR-ului: adăugări, modificări și ștergeri. HTML, CSS, JS, SVG, fonturi și alte fișiere ale PR-ului nu sunt publicate. PR-urile din fork-uri și draft-urile nu primesc preview. Pentru modificări ale interfeței sau ale codului, folosiți testarea locală ori un mediu separat, cu altă origine web.

### Coduri QR și bibliografie

În prezentări, `[QR: Bibliografie și resurse](../bibliografie/)` generează un cod QR local în browser, folosind aceeași adresă ca linkul accesibil. Adresa relativă păstrează directorul preview-ului, de exemplu `/preview/pr-11/bibliografie/`; în producție indică pagina oficială `/bibliografie/`, raportată la rădăcina site-ului proiectului. Nu este necesar un serviciu QR extern. Previzualizarea folosește exclusiv encoderul și rendererul aprobate din ramura implicită; o modificare a codului QR dintr-un PR trebuie integrată separat înainte de a fi disponibilă în preview. Bibliografia provine din sursa autorizată `05-resurse/bibliografie.md`, preluată la SHA-ul PR-ului și livrată ca JSON doar dacă șablonul paginii există deja în ramura implicită. Preview-urile dispar după închiderea PR-urilor; distribuiți codul din versiunea oficială pentru acces ulterior.

### Imagini în preview

Formate permise: PNG, JPEG (.jpg/.jpeg), WebP și GIF. Folosiți nume de fișiere și directoare ASCII (litere, cifre, punct, cratimă, underscore; fiecare componentă începe cu literă sau cifră), de exemplu `docs/assets/instructional/exemplu.png`. Dintr-un slide Markdown folosiți `![Descriere](../assets/instructional/exemplu.png)`.

Scriptul verifică arborele Git la SHA-ul imuabil al PR-ului, acceptă numai bloburi obișnuite cu modul 100644, validează calea, extensia, semnătura/containerul, dimensiunea și identitatea blobului. Limite: 2 MB per imagine, 100 de imagini raster în snapshot și 20 MB de imagini noi/modificate per preview (MB zecimali). Un PNG are și verificări de structură, CRC și dimensiuni. Aceste verificări nu constituie decodare integrală sau scanare antimalware. Imaginile identice cu cele aprobate nu sunt descărcate din nou. Un fișier raster absent din snapshot este eliminat numai din preview. Dacă validarea eșuează, preview-ul respectiv este indisponibil, nu parțial publicat. Codul și celelalte resurse rămân cele aprobate; producția nu este modificată de overlay.

Modificarea scriptului trebuie să ajungă în ramura implicită printr-un PR revizuit înainte ca funcția să se aplice altor PR-uri. Un PR care modifică scriptul nu își poate activa singur noul comportament.

Preview-urile sunt publice. Nu introduceți date personale ori materiale confidențiale. Nu utilizați linkuri sau imagini externe nesigure. Modificările ghidurilor din afara docs sunt consultabile prin linkurile către SHA-ul PR-ului.

Workflow-ul este inclus în șablon și funcționează în orice repository creat din acesta. Proprietarul, numele repository-ului și ramura implicită sunt determinate automat din contextul GitHub Actions. Nu este necesară modificarea codului sau configurarea unui PAT. GitHub nu copiază setările Pages odată cu șablonul; fiecare proprietar trebuie să activeze GitHub Actions ca sursă Pages o singură dată. Disponibilitatea Pages depinde de plan și de vizibilitatea repository-ului.

## Limite, durată și costuri

*Pentru aprofundare și administrarea proiectului; nu este necesar să parcurgeți această secțiune în timpul atelierului.*

Referință: documentația oficială GitHub consultată la 2 decembrie 2026. Condițiile comerciale și limitele pot fi actualizate.

### GitHub Pages

- Site publicat: maximum 1 GB, inclusiv toate preview-urile active. Dimensiunea recomandată a repository-ului sursă este tot 1 GB.
- Trafic: limită flexibilă de 100 GB/lună.
- Deployment: timeout după 10 minute. Timpul de așteptare în coadă și pregătirea artefactului sunt etape distincte.
- Limita flexibilă de 10 build-uri/oră nu se aplică publicării printr-un workflow GitHub Actions personalizat, precum cel din șablon. Pot exista alte limitări de serviciu și de API.

### GitHub Actions: buget de calcul, nu număr fix de publicări

Runner-ele standard găzduite de GitHub sunt gratuite în repository-uri publice; documentația de facturare menționează și utilizarea pentru GitHub Pages ca gratuită. Runner-ele mai mari sunt facturabile. În repository-uri private, pentru execuțiile facturabile, consumul se deduce din bugetul lunar de calcul al titularului, comun și altor utilizări eligibile. Nu presupuneți că fiecare job al unui workflow mixt este scutit; consultați secțiunea Usage a execuției și Billing & licensing. GitHub Free nu oferă Pages pentru repository-uri private.

La tariful Linux standard de 0,006 USD/minut, tabelul de mai jos arată echivalentul orientativ al bugetului inclus și numărul teoretic de execuții **facturabile** dacă întregul buget este disponibil pentru ele. Nu reprezintă o cotă de publicări Pages gratuite și nu include alte costuri.

| Plan GitHub | Buget calcul/lună | Echivalent Linux | 3 min/execuție | 5 min/execuție | 10 min/execuție |
| --- | ---: | ---: | ---: | ---: | ---: |
| Free (personal / organizație) | 12 USD | 2.000 min | 666 | 400 | 200 |
| Pro | 18 USD | 3.000 min | 1.000 | 600 | 300 |
| Team | 18 USD | 3.000 min | 1.000 | 600 | 300 |
| Enterprise Cloud | 300 USD | 50.000 min | 16.666 | 10.000 | 5.000 |

Formula: număr de execuții = partea întreagă din bugetul rămas / (0,006 USD × minute facturabile pe execuție). Minutele fiecărui job se rotunjesc în sus separat. De exemplu, build 35 s + deploy 70 s + notify 25 s = 4 minute facturabile dacă toate trei sunt taxate, adică 0,024 USD/execuție. Durata efectivă în browser poate fi mai mare din cauza cozilor și propagării.

### Exemple pentru atelier (ipoteze, nu măsurători)

| Scenariu | Build | Deploy | Notify | Total rotunjit dacă facturabil |
| --- | ---: | ---: | ---: | ---: |
| Site mic, puține PR-uri | 30 s | 60 s | 30 s | 3 min |
| Mai multe preview-uri | 90 s | 90 s | 30 s | 5 min |
| Execuție mai lentă | 180 s | 300 s | 90 s | 10 min |

Un PR deschis, două actualizări și integrarea sa pot produce până la cinci execuții de publicare (opened, două synchronize, closed și push în ramura implicită), înainte de comasarea execuțiilor în așteptare. La 5 minute facturabile/execuție, exemplul înseamnă până la 25 minute sau 0,15 USD. În repository-ul public al atelierului, runner-ele standard nu consumă bugetul lunar de calcul.

Fiecare execuție reconstruiește versiunea oficială și toate preview-urile eligibile, nu câte un deployment separat per PR. Mai multe preview-uri cresc dimensiunea artefactului și numărul de apeluri API. De exemplu, dacă site-ul are 2 MB, 20 preview-uri similare înseamnă aproximativ 42 MB în total. Închideți PR-urile abandonate, grupați corecturile într-un commit, folosiți editorul local pentru modificări minore și verificați Usage în Actions. Workflow-ul serializează publicările și poate comasa execuțiile în așteptare. Evitați să considerați minutele incluse în abonament o limită garantată pentru site.

### Documentație oficială

- [GitHub Pages limits](https://docs.github.com/en/pages/getting-started-with-github-pages/github-pages-limits)
- [GitHub Actions billing](https://docs.github.com/en/billing/concepts/product-billing/github-actions)
- [Actions runner pricing](https://docs.github.com/en/billing/reference/actions-runner-pricing)
- [Actions limits](https://docs.github.com/en/actions/reference/limits)
- [Viewing job execution time](https://docs.github.com/en/actions/how-tos/monitor-workflows/view-job-execution-time)
- [Concurrency](https://docs.github.com/en/actions/concepts/workflows-and-actions/concurrency)

## Verificare

- Deschideți două PR-uri cu modificări diferite în slide-uri; verificați că ambele linkuri sunt accesibile și site-ul oficial nu se schimbă.
- Adăugați un commit într-un PR; verificați actualizarea aceluiași comentariu și a preview-ului.
- Închideți un PR; verificați dispariția directorului și păstrarea celuilalt preview.
- Integrați un PR; verificați publicarea conținutului oficial și retragerea preview-ului.
- Verificați adăugarea, înlocuirea și ștergerea imaginilor raster dintr-un PR intern; imaginile din producție rămân neschimbate.
- Verificați că un PR cu modificări JS/HTML/CSS/SVG nu poate publica acele fișiere și că imaginile invalide, legăturile simbolice și limitele depășite sunt respinse.
- Deschideți un PR din fork; verificați că joburile Pages apar ca Skipped sau că evenimentul este blocat de politică, fără runner, publicare ori comentariu automat. Verificați că o publicare internă în așteptare nu este anulată.
- Verificați un PR intern al cărui autor nu mai are drept de scriere; la următoarea publicare autorizată acesta nu trebuie să mai aibă preview.

Dacă publicarea eșuează, consultați Actions. Ultima versiune publicată rămâne disponibilă până la o publicare reușită. Pentru revenire la publicarea simplă, dezactivați workflow-ul și selectați Deploy from a branch, ramura implicită / docs.
