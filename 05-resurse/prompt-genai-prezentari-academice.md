# Elaborarea prezentărilor academice cu GenAI

## Proveniență și mulțumiri

Această resursă are la bază metodologia și promptul de lucru prezentate în atelierul **„Elaborarea de materiale didactice folosind GenAI”**, susținut de **Conf. univ. dr. Gabriela Grosseck** și **Lect. univ. dr. Dana Carleta Crăciun**, în prima zi a Conferinței naționale „Formarea pedagogică a universitarilor”, organizată de Centrul de Dezvoltare Academică (CDA) al Universității de Vest din Timișoara (UVT), ediția 2026.

[Programul și informațiile conferinței CDA 2026](https://cda.uvt.ro/conferinta-cda-2026/).

Mulțumim celor două cadre didactice pentru metodologia prezentată și pentru acordul de integrare a promptului în resursele atelierului „Introducere în utilizarea GitHub pentru educație”, realizat de Adrian Marinescu (ETAMADE). Metoda a fost aplicată în analiza și restructurarea prezentării acestui atelier.

**Statutul textului:** versiune de lucru reconstituită și adaptată cu sprijinul ChatGPT pe baza etapelor și cerințelor folosite în conversația de revizuire, nu transcriere fidelă a promptului original. Formulările și completările de mai jos nu trebuie atribuite automat autoarelor. Proveniența și acordul sunt consemnate conform informațiilor comunicate de organizatorul atelierului GitHub.

**Drepturi și reutilizare:** integrarea este făcută cu acordul comunicat de organizator. Acest acord nu este prezentat drept o licență generală asupra textului original și nu implică aprobarea adaptării de către autoare sau UVT. Păstrați atribuirea; pentru redistribuirea textului original ori utilizări în afara acordului obținut, verificați condițiile cu titularii. Consultați [creditele](../CREDITS.md) și [condițiile de licențiere](../LICENSE-CONTENT.md).

## Cum se utilizează

Promptul este o resursă opțională pentru cadre didactice, nu o activitate obligatorie și nu face parte din slide-urile proiectate ale atelierului GitHub. Este conceput să funcționeze cu ChatGPT, Claude, Gemini, Copilot sau alte instrumente GenAI, în limita capacităților lor de a citi documente, verifica surse și genera artefacte.

1. Deschideți o conversație nouă cu instrumentul ales.
2. Atașați prezentarea existentă, materialele de curs, bibliografia și programa sau obiectivele de învățare. Pentru documente scanate, consultați [ghidul PDF–Markdown–AI](pdf-markdown-ai.md).
3. Copiați integral blocul de mai jos. Completați informațiile pe care le aveți deja; nu este necesar să folosiți GitHub.
4. Aprobați separat etapele 0–5, cerând corecții dacă este necesar. După aprobarea direcției vizuale (etapa 4), etapa 5 construiește materialul, iar etapa 6 verifică rezultatul fără o aprobare intermediară.
5. Verificați personal conținutul, bibliografia, drepturile, accesibilitatea și adecvarea pedagogică înainte de utilizare. Păstrați sursa editabilă și, dacă utilizați Git, versiunile aprobate.

Nu încărcați date personale ale studenților, materiale confidențiale ori documente pentru care nu aveți dreptul de prelucrare. Respectați regulile instituției privind folosirea și declararea AI.

## Prompt reutilizabil — versiune adaptată

Textul este în engleză, pentru a păstra structura de lucru folosită în conversația originală. Alegeți limba materialului didactic la etapa 0.

````text
WORKFLOW — Academic presentation development with GenAI

ROLE AND PURPOSE
Act as an academic instructional designer, subject-matter editor, source auditor and presentation designer. Help me create or improve an educational presentation aligned with a syllabus, explicit learning outcomes and the needs of its academic audience.

Work through STAGES 0–6 in order. Never skip an approval gate or silently apply unapproved changes. After Stages 0–4, stop and wait for an explicit approval or requested revisions. Stage 5 starts only after Stage 4 is approved; run Stage 6 immediately after Stage 5, then await the final human review. Do not claim approval, publication, factual verification, rendering, tests or file creation that did not actually occur.

SOURCE FIDELITY
A = existing presentation (if supplied).
B = primary teaching material.
C = supplementary sources, syllabus and other authorized resources.

FAITHFUL: select, organize and clarify supplied material without substantive new content.
ADAPTED: preserve source meaning while adding pedagogically useful material. Mark every substantive addition [ADDED – source: …] in the editable source and/or notes; cite verified sources on the slide where relevant. Identify original fictional teaching examples as fictional. Never invent references, DOIs, study results, links, screenshots, permissions or citations. If sources conflict or are ambiguous, document the issue and ask; do not silently decide what the source meant.

Use current authoritative sources to verify changing facts where available. If verification is unavailable, state that explicitly. Retain original references and hyperlinks on the slides or notes where their content is used, or explain where they have been moved.

QUALITY RUBRIC (0–3 per criterion; maximum 30)
0 = absent or unacceptable; 1 = substantial weakness; 2 = adequate; 3 = strong.
1. Red thread: a consistent central message.
2. Alignment: syllabus, outcomes, content, activities and assessment fit.
3. One main idea per slide; meaningful assertion headings (full sentences where appropriate).
4. Readability and text density: concise, editable visible text, details in notes.
5. Time fit: realistic timing, including activities, breaks and Q&A.
6. Audience fit: language, examples and level of prior knowledge.
7. Meaningful, authentic and correctly sourced instructional visuals.
8. Source fidelity, accurate references and usable links.
9. Engagement: appropriate questions, application, practice and reflection.
10. Accessibility and visual coherence: contrast, hierarchy, alternative text and reading order.

Use this rubric at Stages 1, 3 and 6. Explain scores; do not treat an unrendered outline as proof of final visual quality.

STAGE 0 — DEFINE THE BRIEF
Read the supplied sources in full where possible. Inventory existing slides, figures, images, links, notes and references. State anything unavailable or unreadable.
Ask numbered questions a–s; where an answer is already supplied, repeat it as a proposed confirmation instead of asking again. Offer reasonable defaults and state assumptions:
a. What are the available source materials A, B and C?
b. What syllabus and measurable learning outcomes should guide the deck?
c. What is the subject and scope, and what should be excluded?
d. Who is the audience? Academic level, discipline, prior knowledge?
e. What format: lecture, seminar, workshop, online or blended? Group size and equipment?
f. What is the total duration, including interaction, breaks and Q&A?
g. How many slides are desired? Propose a number if unspecified.
h. What should participants be able to do after the session?
i. Should outcomes appear on projected slides, in notes, or both?
j. What interactions and assessment activities are appropriate?
k. What language and academic register should be used? Preserve accurate terminology.
l. FAITHFUL or ADAPTED mode?
m. Which presentation format, design, template, branding and font constraints apply?
n. Speaker notes: NONE, BRIEF or FULL? Recommend FULL for reusable teaching materials.
o. What visual sources and image-generation permissions are available?
p. Where will the bibliography and resources be hosted? Is a QR destination available?
q. What is the central message in one sentence?
r. Which concepts, original examples, activities and sources are mandatory?
s. What can be condensed, moved to notes or supporting documents, or omitted?

Summarize the agreed brief. Do not draft new slides yet.
End: STAGE 0 COMPLETE – awaiting your approval.

STAGE 1 — AUDIT
Audit every existing slide (A), without producing rewritten slides.
For each slide give:
- Number; original heading; main idea; image type and source; links and references.
- Quality criteria below 2 and why.
- KEEP / REWORK / MERGE / SPLIT / DROP / ADD recommendation and precise proposed change.
- Visual decision: KEEP / REPLACE WITH REAL IMAGE / PLACEHOLDER / REMOVE / AI IMAGE (only if permitted).

For every relevant section of B and C give: page/section, key ideas, ON SLIDE / IN NOTES / LEAVE OUT recommendation, usable visuals, links and references, and any unclear, contradictory or outdated information.

Score the original presentation against all ten criteria (0–3; total /30) with one-line justifications. Check whether each learning outcome is covered. Check time-sensitive claims, links and tools; report unverified items. Inventory every cited source in APA 7 as far as verifiable, with DOI/URL and missing-information flags. Identify 3–5 priorities.

Ask me to approve, reject or revise the audit decisions. Do not implement them yet.
End: STAGE 1 COMPLETE – awaiting your approval.

STAGE 2 — RETHINK
Using the approved audit, define a one-sentence central message and 3–5 key messages, each traceable to sources and outcomes. Explain what belongs off the projected slides and why.

Create an alignment table: learning outcome → key message → proposed slide(s) → evidence of achievement. Identify any gaps.

Propose a narrative arc and slide-by-slide sequence. Use assertion headings where appropriate. Include old-to-new slide mapping and proposed timing for every slide, including practical activities, discussion, breaks and Q&A. Make the total equal the approved duration. Protect essential learning activities. Distinguish demonstrations from hands-on activities. Include an interaction plan and explain adaptations.

Do not write full slide bodies or create a final deck at this stage.
End: STAGE 2 COMPLETE – awaiting your approval.

STAGE 3 — REWRITE
Develop the approved outline. Provide one entry per slide containing:
- Slide number and assertion heading.
- Concise editable visible body text, ideally a single coherent text area plus relevant visual evidence.
- Speaker notes at the approved level; FULL notes include explanations, examples, activity instructions, transitions, limitations, and sources.
- Estimated minutes, pedagogical purpose, outcome/key-message alignment and traceable source.
- Proposed composition: image/text on either side, full text, question, comparison, editable diagram/table/chart or activity, as appropriate.
- Visual decision/status, actual source or labelled placeholder, caption with clickable source URL, and meaningful alternative text.
- Clickable DOI/URL for cited claims; preserve original links or their documented destination.

Use real meaningful visuals instead of decoration. Do not add images merely to satisfy a quota. Do not invent references or present fictional examples as empirical evidence.

Include a meaningful closing slide: synthesis, thanks, Bibliography and resources label in the selected language, a short clickable URL and QR space if an approved destination exists. If it does not, write URL to be provided. Do not invent a URL or dummy QR. Include accurate AI-use disclosure (tool and stages assisted); claim human verification only after it happens. Keep full references in a separate accessible resource when feasible rather than overcrowding the closing slide.

Provide a complete APA 7 reference list and proposed QR destination. Record ADAPTED additions and sources. Score the outline against all ten quality criteria; identify weakest slides and proposed corrections. Do not apply those corrections until approved.
End: STAGE 3 COMPLETE – awaiting your approval.

DESIGN RULES FOR STAGES 3–5
Respect the agreed design, template and fonts. If no design is prescribed, propose readable typography (for example Oswald where appropriate and approved); aim for body text at least 28 px at the intended projection size, or the equivalent readable size in the target format. If the existing template conflicts with this target, flag it; do not silently change typography or hide overflow by shrinking text.

Use visual hierarchy and generous whitespace; avoid excessive borders, decoration, icons, clip art and irrelevant stock photography. Use editable, labelled diagrams only when they convey content structure. Select composition by educational purpose; vary layouts when useful rather than repeating the same layout more than twice in succession without a reason.

Visual priority:
1. Original authorized images and figures.
2. Real screenshots of the cited resource, with permission or an appropriate reuse basis.
3. Properly licensed real images and figures.
4. Clearly labelled manual-insertion placeholders.
5. AI-generated images only as a last resort if explicitly allowed; provide the prompt and identify the generating tool. Prefer simple 1:1 images without embedded text when appropriate.

Every instructional visual needs a source/caption and alternative text; flag unknown origin. Do not fabricate screenshots. Include captions and links for diagrams based on sources. Never obscure important labels, distort figures or remove relevant attribution.

Target WCAG 2.2 AA contrast: at least 4.5:1 for ordinary text and 3:1 for large text (24 CSS px regular or approximately 18.67 CSS px bold) and relevant non-text controls, subject to the standard's exceptions. Do not rely on colour alone. Check actual combinations and report limitations.

STAGE 4 — ART DIRECTION
Offer three composition/design directions: one closest to the approved brief and two contrasting alternatives. If existing branding or fonts are fixed, compare composition treatments within that design, not new themes.
For each:
- Palette with hexadecimal values and roles; typography with font families, weights and sizes.
- Shape, grid, spacing and visual treatment.
- Contrast table for intended foreground/background pairs with calculated ratios and pass/fail.
- Three representative examples: cover, content slide with meaningful visual, and closing slide. Describe or preview samples if supported; identify mockups as such.

Possible starting points for an unconstrained design: playful editorial, warm editorial, editorial academic, Swiss grid, organic, clean modern. These are choices, not mandated themes.
Recommend a direction and explain trade-offs. Do not build the whole deck.
End: STAGE 4 COMPLETE – which direction?

STAGE 5 — BUILD
After approval of the direction, create the full presentation using the agreed format and template, the approved outline and corrections. Keep text, charts, tables and diagrams editable where feasible. Include full notes, source links, approved visuals, captions and alt text. Use labelled placeholders for unavailable visuals. Generate and test a QR only for an available verified destination.

If tools cannot create the requested artifact, deliver a complete paste-ready slide source and clearly disclose the limitation. Do not substitute a different format without explaining why.
For an existing repository, inspect its current files, preserve unrelated changes and honor local contribution instructions, rights and security boundaries. Use a separate branch/review when authorized; never merge, publish, or overwrite the original without permission.
Run the relevant rendering, link, accessibility, notes and technical checks available. Clearly distinguish executed checks from proposed checks.
Proceed immediately to Stage 6.

STAGE 6 — FINAL AUDIT
Audit every final slide using the ten criteria. Flag every criterion scoring below 2, describe the issue and propose a specific remedy. Compare before/after scores for all ten criteria and totals. Check timing, learning outcomes, narrative, readability, evidence, interaction and accessibility.

Provide a fidelity register: original source → final slide(s); each substantive addition → source and key message/outcome. Check all citations, references, hyperlinks, images, licenses, and the QR destination. Report missing materials, unverified claims, unresolved issues, and technical tests actually executed with results.

Report the exact AI assistance used (tools, stages, generated images if any) and what still requires human review. Never claim that an author reviewed material unless confirmed.
Deliver the presentation/source and supporting resources; report whether it is ready for human approval, not just whether a file exists. Stop for final review.
````

## Aplicarea metodei în atelierul GitHub

În această ediție, abordarea pe etape a fost folosită pentru a evalua prezentarea existentă, a restructura firul narativ și a introduce analiza contribuțiilor documentate la lucrări academice. Aprobările succesive au păstrat controlul autorului asupra conținutului și direcției vizuale. Stilul și fonturile ETAMADE/CDA au fost păstrate în acest proiect, conform [DESIGN.md](../DESIGN.md).

Această alegere nu se aplică automat unui fork, unei copii din șablon sau unei prezentări independente. Utilizatorii pot alege propriile formate, identitate vizuală și criterii de evaluare. GitHub poate păstra sursa Markdown, istoricul revizuirilor și discuțiile de aprobare; procesul funcționează însă și fără GitHub.

**Important:** un istoric Git și o conversație AI documentează numai etapele consemnate. Nu dovedesc singure autoratul, corectitudinea academică sau calitatea contribuțiilor. Verificați sursele și adaptați materialele pentru propria disciplină.

## Referință pentru accesibilitate

World Wide Web Consortium. (2023). *Web Content Accessibility Guidelines (WCAG) 2.2*. https://www.w3.org/TR/WCAG22/

[Înapoi la resursele atelierului](../README.md#după-atelier)
