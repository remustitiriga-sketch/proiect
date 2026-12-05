# 2b. Două propuneri, o singură versiune finală

**10 minute | în perechi sau demonstrație | direct în browser**

## Ce învățăm?

Doi colegi pornesc de la aceeași fișă de seminar și rescriu aceeași cerință, fiecare în felul său. Ambele propuneri pot fi utile. După acceptarea primei, GitHub nu știe ce formulare să păstreze din cea de-a doua. Această situație se numește **conflict de integrare** (merge conflict).

Nu este o eroare a profesorului și nu înseamnă că materialul s-a pierdut. Trebuie să decidem împreună ce va apărea în versiunea finală.

## 1. Pregătim două propuneri

Lucrați într-o singură copie proprie a șablonului, nu în proiectul original al atelierului. Nu este necesar să invitați colegul cu drept de editare: unul dintre dumneavoastră folosește contul propriu, iar celălalt contribuie la formularea cerințelor. Pentru acest exercițiu utilizați [fișa separată de lucru](../03-modele-didactice/cerinta-conflict.md), pe care nu am modificat-o în exercițiile precedente.

1. Selectați ramura principală (`main`, de regulă) și deschideți `03-modele-didactice/cerinta-conflict.md`.
2. Apăsați creionul și înlocuiți numai propoziția „Formulați un mesaj de feedback pentru un elev.” cu: **Formulați un mesaj de feedback care evidențiază o reușită a elevului.**
3. Apăsați **Commit changes...**, alegeți crearea unei ramuri noi, numiți-o `conflict-reusita`, apoi deschideți un pull request către ramura principală. Mesaj sugerat: „Evidențiez reușita elevului”.
4. **Nu acceptați încă prima propunere.** Reveniți la fila **Code**, selectați din nou ramura principală (nu ramura primei propuneri) și deschideți același fișier.
5. Înlocuiți aceeași propoziție inițială cu: **Formulați un mesaj de feedback care indică următorul pas al elevului.**
6. Salvați într-o altă ramură nouă, `conflict-pas-urmator`, și deschideți al doilea pull request către ramura principală.

Ambele propuneri trebuie să fie deschise înainte de pasul următor. Dacă reluați exercițiul după ce l-ați finalizat, creați o copie nouă din șablon pentru a porni de la textul inițial.

## 2. Acceptăm prima propunere

Deschideți PR-ul din ramura `conflict-reusita`. Citiți modificarea în **Files changed**, apoi apăsați **Merge pull request → Confirm merge**, dacă regulile proiectului permit. Dacă este necesară aprobarea unui coleg autorizat, respectați această regulă; nu o dezactivați pentru exercițiu.

Reveniți la al doilea PR, din ramura `conflict-pas-urmator`. După recalcularea stării sale, GitHub ar trebui să semnaleze un conflict. Reîncărcați pagina dacă este necesar. Butonul de integrare nu mai este disponibil până la rezolvarea conflictului.

## 3. Rezolvăm conflictul în al doilea PR

1. În fila **Conversation** a celui de-al doilea PR, derulați până la zona de integrare și apăsați **Resolve conflicts**.
2. Selectați fișierul aflat în conflict. GitHub afișează ambele formulări, separate prin marcaje asemănătoare celor de mai jos (etichetele ramurilor pot diferi):

```text
<<<<<<< conflict-pas-urmator
Formulați un mesaj de feedback care indică următorul pas al elevului.
=======
Formulați un mesaj de feedback care evidențiază o reușită a elevului.
>>>>>>> main
```

3. Discutați ce ar fi util pentru elev. Puteți păstra una dintre formulări sau scrie o formulare nouă care le reunește. Înlocuiți întregul fragment, inclusiv cele trei marcaje, cu:

```markdown
Formulați un mesaj de feedback care evidențiază o reușită a elevului și îi indică următorul pas.
```

4. Apăsați **Mark as resolved**, apoi **Commit merge**. Dacă GitHub cere confirmarea ramurii de lucru, verificați că este ramura celui de-al doilea PR. Acest pas aduce versiunea actuală a ramurii principale în ramura propunerii și salvează rezolvarea. Nu publică încă modificarea în ramura principală.
5. Reveniți la PR și consultați **Files changed**. Verificați dacă textul final este corect, dacă nu au rămas marcaje și dacă regulile de aprobare sunt îndeplinite. Numai apoi apăsați **Merge pull request**.

Dacă butonul **Resolve conflicts** este indisponibil, nu încercați să ocoliți restricția. Unele conflicte mai complexe necesită un editor Git local, iar lipsa drepturilor poate împiedica editarea. Urmăriți demonstrația formatorului.

## 4. Verificăm rezultatul

Reveniți în ramura principală și deschideți fișa. Ar trebui să găsiți o singură propoziție care păstrează ambele idei. Consultați istoricul pentru a vedea cum s-a ajuns la ea.

- [ ] Am deschis două PR-uri pornind de la aceeași versiune.
- [ ] Am identificat conflictul după acceptarea primei propuneri.
- [ ] Am rezolvat conflictul în al doilea PR și am verificat rezultatul.
- [ ] Pot explica de ce am ales formularea finală.

## Dar dacă propunerile vin de la colaboratori?

Procedura este aceeași pentru două ramuri interne ale aceluiași proiect. Persoana care are drept de editare asupra ramurii propunerii poate rezolva conflictul în PR. Dacă propunerea provine dintr-un fork, autorul poate actualiza propria ramură; administratorul poate interveni numai dacă are permisiunea necesară de editare a acelei ramuri. Nu acordați acces de scriere la proiectul original doar pentru a rezolva conflictul. Propunerile din fork-uri nu declanșează publicarea automată Pages în acest șablon.

Git poate reuni automat schimbările din zone diferite ale documentului. Nu poate decide în locul profesorului ce cerință este mai potrivită pentru învățare. Chiar și după o integrare fără conflict tehnic, verificăm sensul pedagogic al rezultatului.

[Documentație oficială: rezolvarea conflictelor în GitHub](https://docs.github.com/en/pull-requests/how-tos/merge-and-close-pull-requests/resolving-a-merge-conflict-on-github) · [Drepturi de acces](../05-resurse/acces-si-colaborare.md) · [Publicăm un site](03-publicare-site.md) · [Înapoi la început](../README.md)
