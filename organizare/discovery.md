# Indexare, SEO și descoperirea resurselor prin AI

## Configurare

Fișierele din `config/discovery/` sunt sursa de configurare, separată de HTML și Markdown:

| Fișier | Rol |
| --- | --- |
| `site.json` | Identitate, repository autorizat pentru indexare, URL public (opțional), autor, editor, licență, imagine socială opțională, verificări Search Console/Bing. |
| `pages.json` | Titluri, descrieri, tipuri de pagini, surse Markdown, aliasuri, colecții publice și suprascrieri individuale. |
| `schema.json` | Tipuri și proprietăți Schema.org utilizate în JSON-LD. |
| `ai.json` | Activarea și selecția resurselor din indexurile textuale pentru AI. |

Nu introduceți tokenuri, chei API sau credențiale în configurări. Codurile publice de verificare a proprietății sunt opționale. Pentru imaginea socială, folosiți o resursă autorizată PNG/JPEG/WebP cu URL HTTPS și dimensiuni potrivite, de exemplu 1200 × 630.

## Cum se generează site-ul

Workflow-ul Pages execută `tools/pages_preview.py build`, care copiază directorul `docs/` și apelează `tools/discovery.py` numai pentru producție, înainte de a asambla preview-urile. Fișierele generate nu se salvează în Git. Nu este necesară instalarea unor biblioteci Python sau Node.

- Ghidul de seminar conține HTML semantic complet în răspunsul inițial.
- Prezentările păstrează interfața interactivă și primesc Markdown încorporat, un rezumat HTML și un link către versiunea de lectură completă.
- Biblioteca `materiale/` publică HTML pentru exerciții, modele, proiecte și ghiduri. Sursa rămâne Markdown; linkurile relative sunt adaptate automat.
- Paginile publice au titluri, descrieri, canonical absolut, Open Graph, Twitter Cards și JSON-LD (WebSite, WebPage, LearningResource, BreadcrumbList, Person, Organization după caz).
- `sitemap.xml`, `robots.txt`, `llms.txt` și opțional `llms-full.txt` sunt generate în artefactul Pages.
- Notele prezentatorului sunt excluse din versiunile de lectură și din agregarea AI, dar rămân publice în sursa Markdown și în prezentarea interactivă. Nu introduceți informații confidențiale.
- Aliasul vechi al prezentării nu este inclus în sitemap. Preview-urile nu primesc metadate de producție sau fișierele de descoperire și păstrează noindex/nofollow. Acest lucru nu reprezintă un control al accesului.

## Testare locală

```bash
python3 -m unittest discover -s tests
python3 tools/discovery.py --output /tmp/cda-static-site
python3 -m http.server 8000 --directory /tmp/cda-static-site
```

Alegeți un director de ieșire inexistent. Verificați HTML-ul inițial (View Source), dezactivați JavaScript pentru versiunile de lectură și ghid, apoi reactivați-l și testați slide-urile și notele. Verificați `/sitemap.xml`, `/llms.txt`, linkurile și JSON-LD. Pentru testarea fără generare rămâne posibil serverul local din `docs/`. Publicarea directă din ramura `docs/` nu execută generarea; utilizați GitHub Actions pentru funcționalitățile complete.

## Copii, domenii și crawlere

Într-o copie/fork, indexarea este dezactivată implicit până când administratorul actualizează `site.json`: repository, identitatea, descrierile, autorul/editorul după caz, licențierea, domeniul și opțiunea index. Păstrați atribuirea materialelor originale. Adaptați și configurațiile paginilor, schema și informațiile din conținut. Nu reutilizați siglele fără drepturi.

URL-ul implicit este dedus din owner/repository; pentru domenii personalizate configurați explicit `baseUrl` sau includeți `docs/CNAME`. Dacă site-ul este disponibil la o subcale GitHub Pages, regulile `robots.txt` sunt aplicate de crawlere la rădăcina originii (de exemplu https://etamade-com.github.io/robots.txt), nu la subcalea proiectului. Fișierul local este util pentru domenii proprii sau publicarea la rădăcină, dar nu controlează crawlerele la nivelul originii în cazul acestui proiect. Aceeași limitare poate afecta descoperirea automată a llms.txt; indexul este legat și din pagina principală.

Nu blocați preview-urile în robots.txt dacă doriți ca roboții să citească meta noindex. Pentru a modifica politica de acces a crawlerelor AI trebuie controlat robots.txt de la rădăcina domeniului. Accesul pentru căutare AI și accesul pentru antrenarea modelelor sunt politici distincte.

## După publicare

1. Verificați URL-urile publice și trimiteți sitemap-ul în Google Search Console și Bing Webmaster Tools după validarea proprietății.
2. Verificați schema cu https://validator.schema.org/ și rezultatele eligibile cu https://search.google.com/test/rich-results. LearningResource nu garantează un rezultat îmbogățit Google.
3. Solicitați indexarea paginii principale și a bibliotecii, apoi urmăriți rapoartele de indexare și performanță.
4. Adăugați linkuri relevante din site-urile ETAMADE și ale organizatorilor numai cu acordul titularilor. Pentru promovare utilizați titlurile și descrierile configurate și, dacă este cazul, parametri UTM în campanii; canonical rămâne fără parametri.

Nu sunt create campanii plătite, scripturi de tracking sau conturi externe. Indexarea și poziționarea nu sunt garantate. llms.txt este o convenție experimentală, nu un standard obligatoriu și nu înlocuiește HTML-ul accesibil, sitemap-ul sau politicile crawlerelor.

Referințe:
- https://developers.google.com/search/docs/crawling-indexing/javascript/javascript-seo-basics
- https://developers.google.com/search/docs/crawling-indexing/robots/robots_txt
- https://developers.google.com/search/docs/appearance/ai-features
- https://schema.org/LearningResource
- https://llmstxt.org/
