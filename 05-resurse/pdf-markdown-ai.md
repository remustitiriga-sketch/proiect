# Bonus: un PDF scanat, mai multe conversații cu AI

**10–15 minute | demonstrație opțională**

Un articol sau un suport de curs scanat poate necesita recunoașterea textului din imagini (OCR). Dacă folosim același material de mai multe ori, îl putem converti o singură dată în Markdown. După verificare, reutilizăm textul rezultat. Nu este obligatoriu să folosim AI pentru conversie: instrumente locale precum [Docling](https://docling-project.github.io/docling/) pot face acest lucru.

## Cum procedăm

1. Alegeți un PDF pentru care aveți drept de prelucrare, fără date confidențiale. Pentru documente cu text selectabil, încercați extragerea textului înainte de OCR.
2. Folosiți un convertor local sau un serviciu AI autorizat. Dacă folosiți AI, solicitați o transcriere fidelă, nu un rezumat.
3. Verificați manual paginile, diacriticele, citatele, tabelele, bibliografia și ordinea paragrafelor. Păstrați documentul original pentru verificarea citatelor și a figurilor.
4. Salvați copia cu extensia `.md`, menționând sursa și paginile. Dacă aveți dreptul de a stoca documentul pe GitHub, alegeți un repository cu nivelul de acces corespunzător. Nu publicați texte integrale protejate fără permisiune.
5. În conversațiile următoare, încărcați copia sau numai pasajele relevante, nu neapărat întregul document.

## Prompt orientativ pentru conversie

```text
Transcrie documentul atașat în format Markdown (.md).
Nu rezuma, nu reformula și nu inventa text.
Păstrează titlurile, listele, citatele și reperele de pagină originale.
Reconstituie tabelele simple și marchează pasajele neclare cu [ilizibil].
Semnalează imaginile sau elementele care nu se reproduc fidel în text.
Furnizează rezultatul într-un fișier Markdown sau sub formă de text Markdown, fără completări.
```

## Exemplu de transcriere

Consultați [fragmentul demonstrativ](fragment-demonstrativ.md). Acesta este un text original pentru exercițiu, nu transcrierea unui articol științific real.

**Ce economisim?** Putem evita recunoașterea repetată a textului sau analiza repetată a imaginilor. Consumul de tokeni și de credite AI, precum și costurile, depind de model, furnizor, mecanismele de cache și lungimea conținutului. Un fișier Markdown nu garantează economii și nu elimină costul procesării textului. Verificați întâi fidelitatea transcrierii; dacă întrebarea se referă la o figură sau la un tabel complex, reveniți la PDF.

[Înapoi la început](../README.md)
