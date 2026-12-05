# Ghid de dezvoltare și continuitate pentru agenți AI

Acest document completează [AGENTS.md](../AGENTS.md). Este destinat persoanelor care întrețin proiectul și agenților de programare, nu participanților la atelier. Instrucțiunile sunt valabile și pentru copiile independente ale șablonului; datele conferinței descriu ediția originală, nu o cerință pentru toate adaptările.

## Alegerea arhitecturii

Structura descrisă mai jos reflectă implementarea actuală, nu o restricție permanentă asupra tehnologiilor utilizate. Administratorul fiecărei copii poate opta pentru alte biblioteci, generatoare de prezentări sau mecanisme de publicare. Pentru o astfel de schimbare, analizați impactul asupra accesibilității, utilizării în browser, exportului offline, securității și întreținerii. Actualizați instrucțiunile și testele odată cu implementarea aleasă.

## Identitate vizuală și adaptări

Consultați [DESIGN.md](../DESIGN.md) pentru paleta, tipografia, componentele și regulile vizuale ale ediției originale. Într-un fork, într-o copie creată din șablon sau într-un proiect derivat, acestea sunt doar o referință opțională. Administratorul poate alege o identitate vizuală complet diferită și poate înlocui documentul DESIGN.md cu propriile reguli. Păstrați atribuirea legală a materialelor reutilizate, fără a confunda atribuirea cu obligativitatea păstrării siglelor. Verificați drepturile de utilizare și evitați sugerarea unei afilieri inexistente.

## Harta proiectului

| Loc | Responsabilitate |
| --- | --- |
| README.md, docs/index.html | Intrarea în atelier și traseul participanților |
| 01-materiale/ | Acces la prezentări |
| 02-exercitii/ | Activități ghidate, inclusiv 02b-rezolvare-conflicte.md |
| 03-modele-didactice/ | Exemple fictive, editabile; cerinta-conflict.md este o bază deliberat neschimbată pentru exercițiul cu două PR-uri |
| 04-proiecte-acasa/ | Proiecte de aprofundare |
| 05-resurse/ | GitHub Skills, Education, Copilot, Markdown, AI, acces, bibliografie |
| docs/prezentare/slide-uri.md | Sursa prezentării principale și notele formatorului |
| docs/prezentare/seminar-exemplu.md | Prezentarea demonstrativă |
| docs/seminar/ghid.md | Ghidul online demonstrativ |
| docs/assets/site.js | Renderer Markdown comun, validare URL, legături către repository, încărcare surse |
| docs/assets/qr.js și docs/assets/vendor/qrcode.js | Coduri QR locale, rezolvarea adreselor relative și encoder MIT fixat la o revizie upstream |
| docs/assets/deck.js | Parsare, navigare, cuprins, note, editor local, export sursă |
| docs/assets/base.css, deck.css, brand/ | Aspect, accesibilitate, resurse grafice locale |
| tools/export-offline.py | Export autonom HTML, fără dependențe |
| .github/workflows/pages.yml, tools/pages_preview.py | Publicare agregată și autorizarea previzualizărilor |
| tests/test_pages_preview.py | Teste unitare pentru autorizare, cu API simulat |
| organizare/ | Agenda, întreținere, configurare și securitate |

## Contractul prezentării

- Un slide începe cu un titlu de nivel 1. Metadatele opționale de la început au forma `<!-- section: 08 / Exemplu; layout: cards -->`.
- Separatorul este `---` pe un rând propriu, în afara blocurilor de cod și notelor. Primul paragraf simplu poate deveni subtitlu. Titlurile de nivel 2 delimitează casete; citatele devin mesaje de reținut.
- Aspecte acceptate: cover, quote, cards, steps, files, compare, numbers, table, code, activity. Folosiți puține casete și texte scurte. Notele sunt între `<!-- notes` și `-->`, pe rânduri distincte.
- Rendererul nu este o implementare completă CommonMark. Consultați [prezentari-html.md](../05-resurse/prezentari-html.md). Nu presupuneți că HTML brut, tabele complicate sau liste imbricate vor fi afișate corect.
- Linkurile de tip ../../ din prezentare sunt interpretate ca legături către fișiere GitHub; cele către resurse publicate pe site trebuie să rămână relative. Verificați comportamentul în producție, preview, offline și în copii ale șablonului.
- Nu tratați notele ascunse ca informații private. Sunt accesibile în sursa Markdown.

- Extensia Markdown `[QR: Etichetă](../bibliografie/)` rezolvă URL-ul din contextul paginii curente, generează SVG prin DOM, fără HTML brut sau API extern. Versiunea statică păstrează linkul textual. Exportul offline include encoderul și licența; `--site-url` configurează destinația publică. Nu transformați QR în imagine generată de un serviciu extern.

## Publicare: contracte de păstrat

Site-ul oficial provine din directorul docs al ramurii implicite. GitHub Actions publică un singur artefact cu site-ul oficial și directoarele preview/pr-N/. Scriptul reconstruiește agregatul; nu există o ramură gh-pages obligatorie. Detaliile actuale ale autorizării și limitele sunt în [pages-preview.md](pages-preview.md).

Preview-ul utilizează HTML, CSS și JS din ramura de încredere și sursele autorizate de text de la SHA-ul PR-ului: docs/prezentare/slide-uri.md, docs/prezentare/seminar-exemplu.md, docs/seminar/ghid.md și 05-resurse/bibliografie.md (numai dacă pagina bibliografiei există în ramura de încredere). Acestea sunt salvate ca JSON pentru consum de către renderer; nu ca documente HTML navigabile. Imaginile raster PNG/JPEG/WebP/GIF din docs/assets/ sunt sincronizate din arborele Git imuabil, cu validarea căii, modului 100644, extensiei, structurii/semnăturii, identității blobului și limitelor de resurse. Codul, SVG și alte fișiere nu sunt preluate din PR. Consultați ghidul Pages pentru limite și depanarea startup_failure. Metadatele cda-preview-ref și cda-preview-number identifică versiunea, iar cda-repository și cda-default-branch configurează legăturile. Păstrați linkurile către SHA și separarea producției de preview. Nu promiteți că o modificare a designului din PR este afișată în preview.

Politica GitHub și setările administratorului pot împiedica declanșarea automată; documentați alternativa manuală autorizată, nu eliminarea protecțiilor. Toate preview-urile publicate trebuie tratate ca publice. noindex nu oferă control de acces.

## Verificări

Din rădăcina repository-ului:

```bash
python3 -m unittest discover -s tests
node --check docs/assets/site.js
node --check docs/assets/deck.js
python3 tools/export-offline.py
python3 tools/export-offline.py --demo seminar-offline.html
python3 -m http.server 8000 --directory docs
```

Node este opțional pentru verificarea sintaxei, nu o dependență a site-ului. Serverul local este o comandă de dezvoltare, nu un serviciu necesar utilizatorilor. Verificați în browser pagina principală, /prezentare/, /prezentare/seminar-exemplu.html și /seminar/. Deschideți separat exporturile offline fără server. Exportatorul înlocuiește anumite taguri HTML prin potriviri exacte: dacă schimbați tagurile de includere CSS sau JS, actualizați și testați exportatorul. Nu introduceți dependențe de rețea pentru afișarea offline.

### Înainte de a propune o modificare

- Verificați numărul slide-urilor, delimitarea notelor, legăturile și agenda; actualizați referințele numerice din ghidul formatorului. Durata originală este 150 de minute; activitățile suplimentare pot deveni opționale.
- Verificați toate slide-urile afectate la 1366×768 și 1920×1080, plus un ecran îngust; urmăriți textul tăiat și suprapunerile. Verificați navigarea, tastatura, cuprinsul, notele separate și editorul local.
- Dacă se schimbă publicarea, testați permisiunile și evenimentele în unit tests, apoi într-o copie demonstrativă: PR intern, actualizare, închidere, merge, draft, fork extern, revocarea accesului, execuții concurente. Nu modificați producția pentru a testa. Confirmați că tokenul real poate verifica permisiunile; testele simulate nu demonstrează acest lucru.
- Verificați că nicio propunere externă nu alocă runner pentru Pages, că nu anulează o publicare internă și că nu primește comentariu automat. Verificați că preview-ul nu poate publica cod neaprobat.
- Raportați verificările efectuate și cele neefectuate. Nu prezentați un deployment sau un test neexecutat ca reușit.

## Utilizare cu asistenți AI

Codex folosește AGENTS.md ca punct principal de orientare. Claude Code primește aceleași instrucțiuni prin CLAUDE.md, iar Copilot prin .github/copilot-instructions.md și AGENTS.md acolo unde clientul le acceptă. Pentru ChatGPT obișnuit sau orice alt asistent, furnizați acces la repository și cereți explicit citirea AGENTS.md și a fișierelor relevante înainte de lucru. Nu presupuneți încărcarea automată în orice client.

Exemplu de cerere: „Citește AGENTS.md și ghidurile relevante din proiect. Verifică ramura actuală și PR-urile deschise, apoi implementează cerința într-un PR separat. Păstrează arhitectura și regulile de securitate. Raportează ce ai testat.”

Referințe: [Codex – instrucțiuni și fluxuri de lucru](https://developers.openai.com/cookbook/examples/codex/iterating-development-workflows-with-codex), [Claude Code – funcționare](https://code.claude.com/docs/en/how-claude-code-works), [Copilot – instrucțiuni personalizate](https://docs.github.com/en/copilot/reference/custom-instructions-support).
