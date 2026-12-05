# Cine poate modifica materialele noastre?

Un material poate fi public, fără ca oricine să îl poată modifica. Imaginați-vă o carte pe care oricine o poate consulta, dar numai autorii desemnați pot actualiza ediția oficială.

## Ce poate face fiecare persoană?

| Acțiune | Cititor din exterior | Colaborator cu drept de scriere |
| --- | --- | --- |
| Consultă materialele publice | Da | Da |
| Creează o copie în propriul cont (fork) | Da | Da |
| Propune o modificare prin pull request | Da | Da |
| Creează ramuri sau salvează modificări în proiectul nostru | Nu | Da, în limitele regulilor proiectului |
| Publică o previzualizare automată în proiectul nostru | Nu | Da, pentru propunerile interne eligibile |
| Acceptă o modificare în versiunea oficială | Nu | Numai dacă regulile permit |

Un fork este o copie asociată proiectului original, aflată în contul persoanei care a creat-o. Un pull request este o propunere, nu o modificare a originalului. Un cititor poate face modificări în propriul fork și ne poate trimite o propunere. Noi o citim în **Files changed** și decidem dacă o acceptăm. Nu este necesar să îi oferim acces de scriere.

## Configurare: păstrăm controlul asupra proiectului

În copia proprie, deschideți **Settings → Collaborators** (sau **Collaborators and teams**, pentru o organizație).

1. Invitați numai persoane de încredere, dacă aveți nevoie să redactați împreună materiale. Pentru simpla consultare a unui proiect public nu este nevoie de invitație.
2. În proiectele organizației, acordați rolul minim necesar: **Read** pentru consultare, **Triage** pentru organizarea discuțiilor, **Write** pentru redactare. **Maintain** și **Admin** oferă drepturi mai largi. Într-un proiect personal, invitația obișnuită de colaborare acordă drept de scriere; nu o utilizați doar pentru a permite citirea.
3. Dacă proiectul aparține unei organizații, cereți administratorului să verifice și accesul implicit al membrilor (**Base permissions**), echipele și aplicațiile instalate. Un membru poate avea acces printr-o echipă, fără o invitație individuală.
4. Activați autentificarea în doi pași. Nu comunicați parole, coduri de autentificare sau chei de acces.

### Protejăm ediția oficială

Pentru un proiect în care lucrează mai mulți autori, deschideți **Settings → Rules → Rulesets** și creați o regulă pentru ramura implicită (de obicei `main`). Dacă planul permite, activați **Require a pull request before merging**, **Block force pushes** și **Restrict deletions**. Dacă aveți un al doilea autor disponibil, cereți cel puțin o aprobare. Pentru un proiect individual, nu impuneți o aprobare pe care nu o puteți obține: GitHub nu permite aprobarea propriului PR.

Opțional, administratorul poate proteja modificările aduse automatizării prin CODEOWNERS și regula de aprobare obligatorie a responsabilului. Exemplul de regulă este `/.github/workflows/ @UTILIZATOR`, iar pentru scripturi `/tools/pages_preview.py @UTILIZATOR`. Înlocuiți numele cu un responsabil real care are drept de scriere și nu este autorul modificării. Fișierul CODEOWNERS trebuie să fie în ramura protejată. Nu copiați mecanic numele organizației atelierului în proiectul propriu.

### Publicarea pe web

După activarea GitHub Pages prin Actions, verificați **Settings → Environments → github-pages**. Permiteți publicarea numai din ramura implicită; nu selectați toate ramurile. Păstrați drepturile implicite ale workflow-urilor cât mai restrânse și nu transmiteți secrete sau tokenuri personale în cod ori în discuții.

În acest șablon, automatizarea ignoră propunerile din fork-uri externe: nu pornește sarcinile de pregătire, publicare și comentare. GitHub poate afișa o execuție cu starea **Skipped**, sau poate bloca evenimentul prin politica sa de securitate. Pentru o propunere internă, scriptul verifică și dreptul efectiv de scriere. Dacă nu îl poate confirma, nu publică. O propunere dintr-un fork, acceptată ulterior printr-un merge autorizat, intră normal în versiunea oficială.

Materialele Markdown prevăzute de șablon și imaginile raster validate din docs/assets/ sunt afișate în previzualizări. Nu este publicat cod propus de colaboratori. Pentru detalii de configurare și politica GitHub privind `pull_request_target`, consultați [ghidul de publicare](../organizare/pages-preview.md). Previzualizările și site-ul sunt publice; nu încărcați date personale ori materiale confidențiale.

## Exercițiu opțional: două roluri, aceeași fișă

Lucrați într-un proiect demonstrativ, cu un coleg, fără să modificați permisiunile proiectului original al atelierului.

- Autorul creează o propunere într-o ramură a proiectului său. Colegul o consultă în **Files changed** și discută o sugestie.
- Dacă doriți să vedeți diferența, colegul poate crea un fork al proiectului public și trimite un PR din propriul cont. Nu îi acordați drept de scriere doar pentru acest test.
- Comparați sursa celor două propuneri. Dacă Pages este activ, numai PR-ul intern eligibil trebuie să primească un link automat de previzualizare. Pentru cel extern, verificarea se face în GitHub.
- Închideți propunerile de test. Dacă decideți să integrați una, citiți toate modificările înainte de a accepta.

Nu faceți acest test cu materiale reale ale studenților. Dacă timpul este scurt, discutați situația fără să creați fork-uri sau să invitați utilizatori.

## Când două propuneri se suprapun

Un conflict se rezolvă în ramura PR-ului de către o persoană cu drept de editare asupra acelei ramuri. Pentru un fork, autorul poate rezolva conflictul în propria copie; nu îi acordăm acces la original doar pentru acest lucru. [Exercițiu în browser](../02-exercitii/02b-rezolvare-conflicte.md).

## Documentație oficială

- [Rolurile unui repository dintr-o organizație](https://docs.github.com/en/organizations/managing-user-access-to-your-organizations-repositories/repository-roles-for-an-organization)
- [Rolurile unui repository personal](https://docs.github.com/en/account-and-profile/setting-up-and-managing-your-personal-account-on-github/managing-user-access-to-your-personal-repositories/permission-levels-for-a-personal-account-repository)
- [Despre fork-uri](https://docs.github.com/en/pull-requests/collaborating-with-pull-requests/working-with-forks/about-forks)
- [Rulesets](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-rulesets/about-rulesets)
- [CODEOWNERS](https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/customizing-your-repository/about-code-owners)
- [Mediile de publicare GitHub Actions](https://docs.github.com/en/actions/how-tos/deploy/configure-and-manage-deployments/manage-environments)

[Înapoi la exercițiul 0](../02-exercitii/00-pregatire.md) · [Revizuire colegială](../02-exercitii/02-revizuire-colegiala.md) · [Publicare](../02-exercitii/03-publicare-site.md)
