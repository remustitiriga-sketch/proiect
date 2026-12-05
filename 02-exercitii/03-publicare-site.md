# 3. Publicăm site-ul unui seminar

**20 de minute | opțional | demonstrație sau lucru individual**

Vom transforma un ghid de seminar într-o pagină pe care studenții o pot deschide printr-un link. Nu trebuie să programați sau să instalați nimic. Modelul este deja pregătit.

## Pasul 1 — Personalizăm pagina

Deschideți [docs/seminar/ghid.md](../docs/seminar/ghid.md) în proiectul propriu, apoi selectați pictograma de editare. Modificați titlul și adăugați o cerință pentru un seminar pe care îl predați.

Salvați modificarea în `main`, cu mesajul `Adaptez ghidul seminarului`, dacă regulile proiectului permit. Dacă ramura principală este protejată, creați o ramură de lucru și acceptați propunerea conform regulilor proiectului. Pagina HTML `docs/seminar/index.html` afișează automat conținutul fișierului Markdown printr-un script local, fără să modificați codul.

## Pasul 2 — Activăm GitHub Pages

Folosiți un repository public cu date fictive (în planul gratuit, publicarea dintr-un repository privat poate să nu fie disponibilă). Nu faceți public un repository privat care conține materiale reale sau date sensibile. În acel caz, urmăriți demonstrația formatorului sau folosiți un nou proiect public, exclusiv demonstrativ.

1. Deschideți **Settings → Pages** în proiectul propriu.
2. La **Build and deployment → Source**, selectați **GitHub Actions**.
3. În fila **Actions**, selectați **GitHub Pages — production and PR previews**, apoi **Run workflow** din ramura implicită (de regulă `main`). Dacă este necesar, verificați permisiunile mediului `github-pages` conform [ghidului de configurare](../organizare/pages-preview.md).
4. Așteptați publicarea. Dacă procesul durează, continuați celelalte activități. În fila **Actions** puteți urmări stadiul publicării. Adresa site-ului apare în **Settings → Pages**.
5. Deschideți adresa afișată. De regulă, va fi `https://UTILIZATOR.github.io/NUME-REPOSITORY/` (exemplu de structură, nu link funcțional). Din pagina principală, alegeți **Seminar demonstrativ** sau adăugați `/seminar/` la adresă.

**Înainte de publicare:** verificați cui i-ați acordat drept de editare. În setările `github-pages`, permiteți publicarea numai din ramura principală. Numai propunerile interne, trimise și actualizate de persoane autorizate, pot porni publicarea automată. Cititorii externi pot trimite sugestii din propriile copii, dar nu pot porni aceste publicarea. [Ghid de acces și colaborare](../05-resurse/acces-si-colaborare.md).

## Pasul 3 — Propunem o modificare fără a schimba site-ul oficial

1. Editați din nou `docs/seminar/ghid.md`, dar salvați modificarea într-o ramură nouă, de exemplu `revizuire-ghid`.
2. Deschideți un pull request către ramura principală a proiectului propriu. Alegeți **Create pull request**, nu **Create draft pull request**.
3. Dacă publicarea este activată și propunerea este eligibilă, deschideți linkul din comentariul automat: `/preview/pr-N/seminar/`, unde N este numărul PR-ului. Comparați cu `/seminar/`, versiunea oficială.
4. Discutați propunerea, salvați eventualele corecturi în aceeași ramură și verificați actualizarea preview-ului.
5. Integrați propunerea după ce ați verificat rezultatul. Versiunea oficială se actualizează, iar preview-ul este retras. Dacă închideți PR-ul fără merge, versiunea oficială nu preia propunerea.

**Alternativă fără preview-uri:** dacă nu doriți automatizarea, dezactivați workflow-ul Pages și selectați **Deploy from a branch**, ramura implicită / `/docs`. Puteți continua revizuirea în **Files changed** și publica după merge.

**Cât durează?** Publicarea poate necesita câteva minute. În proiectele publice, instrumentele standard de publicare sunt gratuite. Este bine să adunați mai multe corecturi înainte de a le publica. Pentru detalii, consultați [limitele și exemplele de calcul](../organizare/pages-preview.md#limite-durată-și-costuri).

## Verificați dacă ați reușit

- [ ] Am adaptat pagina Markdown și am salvat-o.
- [ ] Am configurat GitHub Actions ca sursă Pages (sau alternativa simplă).
- [ ] Opțional: am comparat preview-ul PR-ului cu versiunea oficială.
- [ ] Am deschis site-ul sau pot verifica starea publicării ulterior.

**De reținut:** GitHub Pages publică fișierele din directorul `docs`, fără a transforma automat toate documentele în pagini web. Fișierul `.nojekyll` permite publicarea directă a surselor, iar JavaScript afișează conținutul Markdown în browser. Pentru a actualiza ghidul, modificați fișierul `docs/seminar/ghid.md` din ramura `main`. GitHub Pages poate publica și conținut dintr-un repository privat, în funcție de plan; acest lucru nu înseamnă că site-ul este privat.

[Documentație oficială: sursa de publicare](https://docs.github.com/en/pages/getting-started-with-github-pages/configuring-a-publishing-source-for-your-github-pages-site)

[Bonus: prezentări HTML versionate](../05-resurse/prezentari-html.md) · [Proiecte pentru acasă](../04-proiecte-acasa/README.md) · [Înapoi la început](../README.md)
