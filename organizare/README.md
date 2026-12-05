# Pentru formator – pregătire și desfășurare

## Înainte de atelier

1. Verificați [repository-ul publicat](https://github.com/etamade-com/uvt-cda-github-pentru-educatie) și opțiunea Settings → General → Template repository, astfel încât participanții să își poată crea propriile copii.
2. În Settings → General → Features, activați Issues dacă doriți discuții ulterioare. Nu acordați tuturor participanților drept de editare asupra repository-ului original.
3. Materialele didactice originale sunt licențiate [CC BY 4.0](../LICENSE-CONTENT.md), iar codul [MIT](../LICENSE). Verificați dreptul de publicare pentru toate materialele adăugate, inclusiv notele și resursele terților. Menționați autorul și sursa și respectați drepturile asupra siglelor.
4. Verificați [site-ul atelierului](https://etamade-com.github.io/uvt-cda-github-pentru-educatie/), [ghidul de seminar](https://etamade-com.github.io/uvt-cda-github-pentru-educatie/seminar/) și [prezentarea](https://etamade-com.github.io/uvt-cda-github-pentru-educatie/prezentare/) pe proiector. Configurarea Pages este descrisă în [documentația tehnică](intretinere.md).
5. Testați crearea unui proiect prin **Use this template** într-un repository separat. Ulterior, puteți șterge sau arhiva copia de test. Creați un commit, deschideți un pull request și integrați modificarea prin merge. Activați Pages prin GitHub Actions în copia de test. Verificați drepturile de editare și mediul Pages; consultați [ghidul de acces](../05-resurse/acces-si-colaborare.md). Pregătiți din timp un PR intern cu o modificare în `docs/prezentare/slide-uri.md`, verificați comentariul automat, deschideți preview-ul și comparați-l cu versiunea oficială. Verificați actualizarea la commit și retragerea după închidere. Consultați [ghidul de preview-uri](pages-preview.md).
6. Distribuiți linkul repository-ului original și invitați participanții să își creeze și să își verifice contul GitHub înainte de atelier, în măsura posibilităților. Nu condiționați participarea de activarea GitHub Education sau Copilot.

## Agenda flexibilă (150 de minute)

| Interval | Activitate | Obiectiv |
| --- | --- | --- |
| 10:15–10:45 | Introducere, istoria Git, DPPD, Education și AI | Context și motivație |
| 10:45–11:00 | Cont și copie din șablon | Fiecare participant își creează propriul proiect |
| 11:00–11:20 | Exercițiul 1 | Markdown, commit și istoric |
| 11:20–11:45 | Exercițiul 2 | Branch, PR, feedback, merge |
| 11:45–11:50 | Pauză | Pauză și sprijin individual |
| 11:50–12:00 | Bonus PDF–Markdown–AI | Conversie și verificare; opțional |
| 12:00–12:10 | Exercițiul 2b | Două PR-uri și rezolvarea unui conflict în browser |
| 12:10–12:25 | GitHub Pages + prezentarea HTML | Demonstrație: ghidul, sursa slide-urilor și preview-ul PR |
| 12:25–12:35 | Rezervă / miniproiect cu AI / întrebări | Recuperăm pașii rămași |
| 12:35–12:45 | Proiecte pentru acasă și concluzii | Transfer în activitatea didactică |

**Notă:** prezentarea HTML are 47 de slide-uri și urmărește această agendă. Slide-urile 32–35 prezintă construirea, versionarea, revizuirea prin preview și limitele de publicare. Dacă timpul este limitat, folosiți butonul **Cuprins** pentru a omite exemplele opționale. Anexele 46–47 sunt pentru aprofundare.

## Organizarea activităților pentru cel puțin 12 participanți

Lucrați în minimum șase perechi. Fiecare își păstrează contul propriu; colegii se ajută și își explică pașii. După exercițiul 1, verificați rapid dacă majoritatea a găsit istoricul. Dacă nu, demonstrați din nou, fără a trece la activitățile opționale. Pentru feedback, un comentariu verbal bine formulat este preferabil unei întârzieri provocate de configurarea accesului la un proiect privat.

## Dacă timpul devine insuficient

- La 11:20, dacă încă se creează conturi: treceți la o demonstrație a PR-ului în proiectul formatorului; participanții continuă ulterior.
- La 11:45: prioritizați înțelegerea commit-ului și a PR-ului. Nu este obligatoriu ca fiecare participant să fi integrat deja modificarea.
- La 12:00: dacă timpul este limitat, demonstrați conflictul cu două PR-uri pregătite din timp. Nu așteptați fiecare participant.
- La 12:10: arătați un site deja publicat dacă Pages întârzie. Nu întrerupeți activitatea întregului grup pentru fiecare publicare.
- La 12:35: treceți obligatoriu la proiecte, recapitulare și întrebări.

Dacă nu funcționează internetul, deschideți fișa Markdown într-un editor local, comparați oral două variante și folosiți exportul HTML offline sau serverul local indicat în [documentația tehnică](intretinere.md). Regenerați exportul după schimbările sursei prin `python3 tools/export-offline.py`. Dacă nu este disponibil un instrument AI, discutați exemplul fără a-l utiliza.

## Demonstrația unui conflict (12:00–12:10)

Pregătiți în copia demonstrativă cele două PR-uri din [exercițiul 2b](../02-exercitii/02b-rezolvare-conflicte.md), fără să le integrați. La slide-urile 27–29, explicați situația, acceptați prima propunere, apoi rezolvați conflictul în a doua. Dacă este necesar, participanții repetă exercițiul acasă. Păstrați regulile de acces și aprobare. Verificați înainte de atelier dacă editorul Resolve conflicts este disponibil.

## Demonstrația prezentării HTML (în intervalul Pages)

1. Porniți prezentarea din browser. Folosiți **F** pentru ecran complet, **N** pentru note și **O** pentru cuprins. Notele apar într-un dialog; opțiunea **Deschide notele într-o fereastră separată** permite mutarea lor pe al doilea monitor. Fereastra se sincronizează cu slide-ul curent. Dacă browserul blochează ferestrele pop-up, utilizați dialogul.
2. La slide-ul 32, apăsați **Sursă**; modificați temporar o propoziție, apoi **Previzualizează**. Arătați că nu s-a modificat repository-ul.
3. Alocați aproximativ 4 minute pentru site și configurarea Pages, 3 minute pentru editorul local și sursa Markdown, 6 minute pentru verificarea unei propuneri înainte de publicare (inclusiv durată și costuri), și 2 minute pentru întrebări. La slide-ul 34, explicați că un cititor poate propune o schimbare fără să primească drept de editare. Deschideți PR-ul intern pregătit din timp, analizați Files changed și comparați preview-ul cu versiunea oficială. Adăugați un commit sau demonstrați unul deja publicat. După merge, arătați versiunea oficială actualizată și retragerea preview-ului, dacă publicarea s-a finalizat. Nu întrerupeți atelierul pentru a aștepta finalizarea unui deployment.
4. Dacă timpul nu permite, lăsați [proiectul P5](../04-proiecte-acasa/p5-prezentare-html.md) pentru acasă.

## Întreținerea repository-ului

Consultați [documentația tehnică](intretinere.md) pentru publicare, testare locală și export offline.

[Înapoi la început](../README.md)
