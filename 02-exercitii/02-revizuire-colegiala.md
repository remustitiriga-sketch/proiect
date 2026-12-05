# 2. Revizuim un material împreună

**25 de minute | în perechi | esențial**

Un coleg propune adăugarea unei întrebări de reflecție în fișa de seminar. Vrem să analizăm propunerea înainte de a o integra. Vom folosi o ramură de lucru (*branch*) și un *pull request* (PR).

## Pasul 1 — Pregătim propunerea, fără să schimbăm varianta de bază

În repository-ul propriu, deschideți [fișa de seminar](../03-modele-didactice/fisa-seminar.md), din ramura `main`, apoi selectați pictograma de editare.

Adăugați la finalul fișei:

```markdown
## Întrebare de reflecție

Ce ar putea face elevul imediat după ce primește feedbackul formulat de dumneavoastră?
```

Apăsați **Commit changes...**. Introduceți mesajul `Adaug întrebare de reflecție`. Selectați **Create a new branch for this commit and start a pull request** (sau opțiunea echivalentă), numiți ramura `revizuire-seminar` și apăsați **Propose changes**.

## Pasul 2 — Deschidem propunerea spre discuție

Asigurați-vă că `base` este `main` și `compare` este `revizuire-seminar`, ambele în proiectul propriu. Apăsați **Create pull request**. Titlu sugerat: `Îmbunătățirea fișei de seminar prin reflecție`.

În descriere, răspundeți scurt la două întrebări: Ce am schimbat? Cum sprijină această schimbare învățarea?

## Pasul 3 — Oferim feedback în perechi

Prezentați-i colegului propriul pull request și deschideți fila **Files changed**. Colegul citește textul și propune o îmbunătățire concretă. Dacă proiectul este public, îi puteți trimite linkul, iar colegul poate adăuga un comentariu de pe contul său GitHub. Dacă proiectul este privat, discutați modificările pe ecranul dumneavoastră sau, dacă doriți să lucrați împreună în GitHub, invitați-l din **Settings → Collaborators**. Pentru discuția din atelier nu este necesar să îi acordați drept de editare.

Model de feedback: „Întrebarea invită la reflecție. Aș cere și un exemplu de acțiune, pentru ca răspunsul să fie verificabil.”

Schimbați rolurile. Dacă timpul permite, autorul poate actualiza textul în ramura `revizuire-seminar`; noul commit va apărea în PR.

### Opțional — verificarea rezultatului vizual

Pentru această fișă, folosiți **Files changed** și afișarea Markdown din GitHub: fișa nu este una dintre sursele afișate pe site. În [exercițiul 3](03-publicare-site.md) veți putea încerca un preview publicat pentru `docs/seminar/ghid.md`, înainte de merge. Funcția nu este necesară pentru exercițiul de revizuire colegială.

### Cine poate propune și cine poate modifica?

Un cititor din exterior poate trimite o propunere din propriul fork. Nu poate salva modificări în proiectul nostru fără drept de scriere. Verificăm orice propunere în **Files changed** înainte de a o accepta. Dacă activăm publicarea automată, propunerile din fork-uri nu primesc un link de previzualizare și nu pornesc sarcinile Pages. [Ghid de acces și colaborare](../05-resurse/acces-si-colaborare.md).

## Pasul 4 — Decidem și integrăm

Autorul explică pe scurt ce sugestii acceptă și motivează decizia. Dacă propunerea este potrivită, apăsați **Merge pull request → Confirm merge**. Reveniți în `main` și verificați dacă întrebarea apare în fișă. Nu este obligatoriu să ștergeți ramura după integrare.

## Verificați dacă ați reușit

- [ ] Am creat o ramură și un PR în propriul proiect.
- [ ] Am analizat modificările și am primit sau oferit o sugestie.
- [ ] Am integrat propunerea (sau am motivat de ce nu o integrez încă).

**Dacă nu mai este timp:** lăsați PR-ul deschis și reluați acest pas acasă. Un pull request deschis rămâne disponibil pentru discuții și revizuiri ulterioare.

### Opțional — o observație pentru mai târziu

În fila **Issues → New issue**, înregistrați o sarcină cu titlul `Revizuirea criteriilor de evaluare`, cu o descriere concretă. Dacă fila Issues nu este disponibilă, activați-o din Settings → General → Features → Issues, în proiectul propriu.

[Exercițiul 2b: rezolvarea conflictelor](02b-rezolvare-conflicte.md) · [Bonus PDF și AI](../05-resurse/pdf-markdown-ai.md) · [Exercițiul 3 (opțional)](03-publicare-site.md) · [Înapoi la început](../README.md)
