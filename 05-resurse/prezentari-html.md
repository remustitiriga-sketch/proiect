# Prezentări didactice în Markdown și HTML

Prezentarea atelierului este chiar o demonstrație a acestei metode. În loc să păstrăm câte un fișier PPTX pentru fiecare an universitar, putem păstra conținutul unei prezentări ca text, îl putem revizui în Git și afișa pe web.

## De ce merită încercat în educație?

- **Actualizare:** putem corecta o cerință, o referință bibliografică sau o explicație; după publicare, studenții folosesc aceeași adresă.
- **Revizuire colegială:** diferențele dintre două ediții sunt vizibile rând cu rând. Un coleg poate propune o adaptare prin pull request.
- **Reutilizare:** conținutul textual poate fi preluat într-o fișă, într-un ghid sau într-o conversație cu AI, dacă drepturile și regulile instituției permit.
- **Trasabilitate:** mesajul commit-ului și istoricul ne ajută să reconstruim modificările. Pentru o ediție stabilă, păstrăm o versiune marcată printr-un tag ori un release sau un link către commit-ul respectiv. Conținutul site-ului se poate modifica ulterior.

Nu este o metodă de predare în sine care garantează învățarea, ci o tehnică de elaborare, colaborare și publicare a suportului didactic. PowerPoint rămâne potrivit pentru prezentări cu elemente vizuale complexe și o structură vizuală fixă.

## Cum este construită prezentarea noastră?

| Fișier | Rol |
| --- | --- |
| [`docs/prezentare/slide-uri.md`](../docs/prezentare/slide-uri.md) | Conținutul prezentării și notele; sursa unică pe care o edităm |
| [`docs/prezentare/index.html`](../docs/prezentare/index.html) | Interfața de prezentare |
| `docs/assets/deck.css` | Aspectul diapozitivelor |
| `docs/assets/deck.js` și `site.js` | Navigarea și afișarea Markdown |
| `docs/.nojekyll` | Permite publicarea fișierelor statice fără conversia implicită Jekyll |

Pentru a adapta materialul nu trebuie să instalați programe sau să scrieți cod. Siglele și stilurile se găsesc local în `docs/assets/brand/` și în CSS. Exemplul de șase slide-uri din [seminar-exemplu.md](../docs/prezentare/seminar-exemplu.md) folosește același mecanism de afișare. Browserul citește fișierul Markdown publicat în același site și îl afișează ca slide-uri. Scriptul local interpretează **o parte a sintaxei Markdown**, descrisă mai jos, nu întreaga specificație CommonMark/GFM. Sunt acceptate titluri, paragrafe, liste simple, liste numerotate, căsuțe de bifat, text aldin și cursiv, linkuri, imagini cu text alternativ și adrese URL acceptate, tabele simple, citate, cod între backticks și blocuri de cod. Evitați listele pe mai multe niveluri, codul HTML introdus direct, tabelele cu caractere `|` în celule și formatarea avansată. Pentru imagini, folosiți URL-uri relative explicite, de exemplu `../assets/imagine.png`, ori adrese HTTPS autorizate.

## Mini-exercițiu: schimbăm un slide

1. Deschideți prezentarea din site și alegeți **Sursă**. Puteți modifica temporar textul slide-ului curent, apoi apăsați **Previzualizează**. Previzualizarea nu modifică repository-ul. Modificările temporare se pierd la reîncărcarea paginii.
2. În copia proprie a repository-ului, deschideți `docs/prezentare/slide-uri.md` și editați un exemplu, de pildă slide-ul „Ce a schimbat studentul după feedback?”. Folosiți un exemplu fictiv din disciplina dumneavoastră. Din site, butonul **Editează pe GitHub** deschide editorul fișierului din ramura `main` (trebuie să aveți permisiune de scriere).
3. Salvați un commit cu mesajul `Adaptez exemplul de obiectiv pentru seminarul meu`. Pentru o revizuire în echipă, lucrați pe o ramură și deschideți un pull request.
4. Analizați diferențele în **Files changed**. Dacă ați activat Pages prin GitHub Actions, deschideți preview-ul din comentariul PR-ului și comparați-l cu prezentarea oficială. Discutați, corectați și integrați propunerea; după publicare, reîncărcați site-ul oficial. Nu este necesar să modificați fișierele HTML sau JavaScript.
5. Dacă ați previzualizat mai multe schimbări în editorul site-ului, opțiunea **Descarcă toate slide-urile (.md)** include și modificările temporare; înlocuiți sursa din copia proprie și salvați-o în GitHub. Nu este o sincronizare automată cu contul GitHub.

## Două tipuri de previzualizare

| Funcție | Unde se vede | Ce se întâmplă cu versiunea oficială |
| --- | --- | --- |
| Sursă → Previzualizează | Numai în browserul dumneavoastră | Rămâne neschimbată; editarea este temporară. |
| Pull request → preview | Adresă publică `/preview/pr-N/prezentare/` | Rămâne neschimbată până la merge și publicare. |

Propunem o modificare, o vedem pe o pagină separată, discutăm cu un coleg și o corectăm. Numai după ce suntem mulțumiți o acceptăm și o publicăm. GitHub se ocupă de partea tehnică; decizia privind materialul ne aparține. Previzualizarea publicată este disponibilă pentru materialele Markdown autorizate și imaginile raster validate, dacă propunerea vine dintr-o ramură a proiectului și este deschisă de un autor cu drept de scriere. Propunerile din fork-uri externe se discută în GitHub, fără publicare automată. [Drepturi de acces](../05-resurse/acces-si-colaborare.md). Modificările de cod sau design nu sunt afișate în preview. [Activare și detalii](../organizare/pages-preview.md).

### Limite și consum

Pentru proiecte publice, publicarea cu instrumentele standard GitHub este gratuită. Ea poate dura câteva minute și are limite tehnice, descrise în ghidul dedicat. Pentru estimări de durată și buget în funcție de plan, consultați [limitele și exemplele de calcul](../organizare/pages-preview.md#limite-durată-și-costuri). Folosiți editorul local pentru corecturi repetate și publicați propunerile când sunt pregătite pentru feedback.

## Cum adăugăm un slide nou?

Deschideți fișierul-sursă complet și separați diapozitivele prin `---`, pe un rând distinct. Începeți fiecare diapozitiv cu un titlu `#`. Primul paragraf este subtitlul; titlurile `##` delimitează casete de conținut. Comentariul opțional `section` stabilește secțiunea, iar `layout` alege aspectul. Un exemplu:

```markdown
<!-- section: Seminar 4; layout: cards -->
# Ce este evaluarea formativă?

La final, studenții vor formula un feedback care indică următorul pas.

## Activitate
Analizați în perechi un caz fictiv.

## Reflecție
Ce informație ar trebui să primească elevul?

> Un feedback util îl ajută pe elev să știe ce are de făcut mai departe.

<!-- notes
Întrebați participanții ce ar schimba în exemplu.
-->
```

Aspecte disponibile: `cover`, `quote`, `cards`, `steps`, `compare`, `files`, `numbers`, `table`, `code`, `activity`. Recomandăm cel mult 3–4 casete pe slide și propoziții scurte. Notele rămân ascunse în prezentarea obișnuită, dar sunt publice în fișierul Markdown. Dacă o prezentare conține informații care nu sunt destinate publicului, nu o publicați prin acest site.

## Coduri QR generate în browser

Pentru a oferi acces rapid la o resursă din prezentare, scrieți:

```markdown
[QR: Bibliografie și resurse](../bibliografie/)
```

Sintaxa extinde un link Markdown obișnuit. Browserul generează codul QR local, fără un serviciu extern. Linkul rămâne accesibil prin tastatură și se poate deschide și fără scanare; varianta de lectură fără JavaScript afișează linkul textual. Păstrați adresele site-ului relative, cu prefixul `./` sau `../`, pentru a funcționa în preview și în copiile șablonului. Pentru resurse externe sunt acceptate adrese HTTP(S). Codul QR dintr-un preview indică resursa din acel preview, nu ediția oficială. Verificați linkul și scanați codul înainte de distribuire. Un cod QR nu garantează disponibilitatea destinației.

În exportul offline, destinațiile relative folosesc adresa publică a atelierului original dacă nu specificați o altă rădăcină cu `python3 tools/export-offline.py --site-url https://exemplu.github.io/curs/ prezentare-offline.html`.

## Reutilizarea prezentărilor

Materialele didactice originale sunt disponibile sub [CC BY 4.0](../LICENSE-CONTENT.md), iar codul sub [MIT](../LICENSE). Menționați autorul și modificările efectuate și includeți linkuri către sursă și licență. Siglele și mărcile nu sunt incluse în licență; înlocuiți-le sau eliminați-le în adaptările pentru care nu aveți dreptul de reutilizare.

## De reținut

O prezentare pe web poate fi actualizată după curs. Dacă studenții trebuie să lucreze după o ediție precisă, indicați data sau versiunea și păstrați o copie a materialului distribuit la momentul respectiv. Verificați întotdeauna lizibilitatea pe proiector și pe telefon.

Pentru testare locală și export offline, consultați [documentația tehnică](../organizare/intretinere.md).

[Înapoi la început](../README.md)
