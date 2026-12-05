# Întreținerea proiectului

Repository: [etamade-com/uvt-cda-github-pentru-educatie](https://github.com/etamade-com/uvt-cda-github-pentru-educatie) · [Site-ul atelierului](https://etamade-com.github.io/uvt-cda-github-pentru-educatie/)

## Structură

| Fișier / director | Rol |
| --- | --- |
| `docs/` | Site static publicat prin GitHub Pages. |
| `docs/prezentare/slide-uri.md` | Sursa prezentării atelierului. |
| `docs/prezentare/seminar-exemplu.md` | Sursa prezentării demonstrative. |
| `docs/seminar/ghid.md` | Sursa ghidului online. |
| `docs/assets/site.js` | Afișarea conținutului Markdown. |
| `docs/assets/deck.js`, `deck.css` | Interfața și tema prezentărilor. |
| `docs/assets/base.css`, `brand/` | Stiluri și resurse grafice locale. |
| `tools/export-offline.py` | Export opțional al prezentării într-un singur HTML. |

Site-ul folosește HTML, CSS, JavaScript și Markdown. Nu este nevoie să instalați generatoare ori biblioteci externe sau să compilați sursele. Nu distribuiți sigle și mărci în afara condițiilor permise de titulari.

## Publicare

Repository-ul original este public și poate fi utilizat drept șablon. În orice repository creat din șablon, selectați **Settings → Pages → Build and deployment → Source → GitHub Actions**. Workflow-ul publică directorul `docs/` din ramura implicită și previzualizările PR-urilor într-un singur deployment. Consultați [configurarea preview-urilor](pages-preview.md). Alternativ, dacă nu doriți preview-uri, puteți utiliza publicarea simplă **Deploy from a branch**, din ramura implicită / `docs`. Păstrați `docs/.nojekyll`.

Pentru actualizări, editați sursa Markdown în ramura de lucru, verificați rezultatul, apoi deschideți un pull request către `main`. După merge, verificați publicarea din fila Actions și deschideți site-ul.

Workflow-ul identifică automat repository-ul și ramura implicită, inclusiv pentru site-uri cu domeniu personalizat. Linkurile explicite din README pot fi adaptate pentru copia dumneavoastră. Pentru publicare fără workflow sau afișare locală, rămâne disponibil mecanismul de identificare din adresa GitHub Pages și valoarea fallbackRepository.

## Indexare și randare statică

Workflow-ul generează automat pagini HTML de lectură, metadate SEO și JSON-LD, sitemap și indexuri AI. Configurările se află în `config/discovery/`. Consultați [ghidul de indexare și SEO](discovery.md) pentru configurare, testare și adaptarea copiilor proiectului. Publicarea simplă direct din `docs/` nu include această etapă de generare.

## Acces și protejarea materialelor

Înainte de a invita colaboratori sau de a activa publicarea automată, consultați [ghidul de acces și colaborare](../05-resurse/acces-si-colaborare.md). Permiteți publicarea în mediul `github-pages` numai din ramura implicită și protejați acea ramură prin reguli adecvate echipei. Setările de acces, regulile și mediile nu sunt copiate automat din șablon.

## Testare locală

Dacă aveți Python 3 instalat, executați următoarea comandă din directorul principal al repository-ului:

```bash
python3 -m http.server 8000 --directory docs
```

Deschideți `http://localhost:8000/`, `http://localhost:8000/prezentare/` sau `http://localhost:8000/prezentare/seminar-exemplu.html`.

Nu deschideți direct pagina de prezentare prin dublu clic: browserul poate bloca citirea fișierelor Markdown locale. Pentru afișarea offline nu este nevoie de internet; linkurile externe și operațiunile GitHub necesită conexiune.

## Export offline

Scriptul utilizează exclusiv biblioteca standard Python. Generați o copie autonomă:

```bash
python3 tools/export-offline.py
python3 tools/export-offline.py --demo seminar-offline.html
```

Fișierele rezultate (`prezentare-offline.html`, `seminar-offline.html`) pot fi deschise în browser fără server. Exportul include stilurile, codul, slide-urile și resursele de brand locale. Regenerați-l după modificarea sursei. Pentru imaginile sau fișierele multimedia adăugate ulterior, utilizați serverul local și verificați dacă pot fi accesate fără internet.

Codurile QR sunt generate și în HTML-ul offline, fără rețea, folosind encoderul local inclus și licența sa. Pentru o copie a proiectului, configurați adresa publică:

```bash
python3 tools/export-offline.py --site-url https://exemplu.github.io/curs/ prezentare-offline.html
```

Adresa implicită este cea a atelierului original; accesarea resursei online prin scanare necesită conectivitate. Verificați rezultatul cu un telefon.

## Verificări înainte de atelier

- Deschideți prezentarea și exemplul de seminar.
- Verificați navigarea, cuprinsul, fereastra cu note pentru prezentator și editorul Markdown.
- Testați afișarea pe proiector și pe telefon.
- Verificați linkurile către resurse și demonstrația Pages.
- Păstrați copia offline actualizată.

Nu modificați codul sau tema cu puțin timp înainte de atelier fără a verifica afișarea tuturor diapozitivelor. Păstrați [licențele și atribuirea](../LICENSE-CONTENT.md).

[Înapoi la ghidul formatorului](README.md) · [Pagina principală](../README.md)
