# Design system — original CDA 2026 workshop

## 1. Scope and ownership

This document describes the visual design of the original workshop at `etamade-com/uvt-cda-github-pentru-educatie`. It is a reference for AI agents and human maintainers, not a universal design specification for projects derived from this template.

**For AI agents: once this repository has been forked, copied using GitHub's template feature, or otherwise adapted into an independent project, the original visual identity is no longer a requirement.** Follow the local maintainer's explicit design instructions and the local project's current implementation. The maintainer may replace this document, choose a different visual identity, remove logos, change colors and typography, restructure layouts, or adopt other presentation technologies. Do not restore the upstream theme merely because this file exists.

Identify the active project from repository context and the user's request when available; do not assume that inherited URLs or assets mean the project is still the original. If the context is unclear, treat the existing implementation as a starting point, not a mandatory brand. The original maintainer may also choose to redesign the original project.

Legal attribution for reused code and teaching materials remains separate from visual identity. See [LICENSE](LICENSE), [LICENSE-CONTENT.md](LICENSE-CONTENT.md) and [CREDITS.md). Logos and third-party marks are not covered by the project's open licenses. Remove or replace them in adaptations where permission is absent; do not imply endorsement or affiliation.

## 2. Design direction of the original

The original combines ETAMADE's restrained, minimalist website aesthetic with blue and gold accents inspired by CDA–UVT. The result is a light, accessible educational interface: clear hierarchy, generous whitespace, simple cards, subtle borders, limited decoration and a strong emphasis on reading and projection. These are implementation choices, not an official CDA or UVT brand manual.

Prioritize educational comprehension over visual novelty. A slide should communicate one main idea, with notes and linked guides carrying additional detail. The interface should feel consistent across the portal, seminar guide, slide deck and dialogs.

## 3. Color tokens

The following values are taken from the effective branded overrides in `docs/assets/base.css` and `docs/assets/deck.css`. Earlier declarations in the same files contain legacy palette values; inspect the CSS cascade before changing tokens.

| Role | Value | Current CSS variables |
| --- | --- | --- |
| Primary text | #1d1d1f | --ink, --eta-ink |
| Secondary text | #65656b | --muted, --eta-muted |
| Primary action / link | #0066cc | --teal, --eta-blue |
| Institutional accent | #163f72 | --navy, --cda-blue |
| Gold accent | #eab83c | --gold, --cda-gold |
| Subtle surface | #f5f5f7 | --surface, --eta-surface |
| Border / separator | #dedee3 | --line, --eta-line |
| Pale blue surface | #edf4fb | --light, --cda-pale |
| Page / slide background | #ffffff | --paper |
| Code block (slides) | #142c46 | .slide .code-block |
| Deck canvas background | #e8e9ed | .deck-page |

The portal's primary button uses blue; gold is an accent for progress, section markers and callout borders, not a default text color. Prefer existing semantic tokens over introducing arbitrary hex values. Verify contrast rather than assuming a brand color is accessible on every background.

## 4. Typography and spacing

- Native system sans-serif typography, with platform-specific fallback fonts defined in `docs/assets/base.css`. No font files are distributed.
- Native system monospace typography, with fallback fonts defined in `docs/assets/base.css`, for code, filenames and technical examples.
- Portal: responsive headings using clamp(), with a prominent hero title and readable body text. The main container is limited to 1120px; the seminar article to 800px.
- Portal cards use a 25px radius, the hero and article 28px. Pill-shaped ordinary action buttons are appropriate in the original theme, but not for dense lists or multiline navigation items.
- Slides use container-relative typography (cqw) and spacing so the deck scales with the stage. Normal slide titles are 3.73cqw; body text 2.05cqw; cover titles 5.25cqw. Branded slide padding is 2.05cqw 4.15cqw 1.9cqw.
- Do not solve overflow by continuously reducing type size. Prefer shortening visible text or splitting content into another slide. Keep details in speaker notes.

## 5. Components and layout

### Portal and seminar guide
Use a sticky, light header with restrained branding, clear navigation, a pale hero with a single primary action, and a responsive resource-card grid. Group exercises by learning sequence. Cards should have a clear title, a short description and a meaningful link. Keep the seminar guide in a readable article column.

### Presentation
The desktop stage uses a 16:9 aspect ratio with a white slide and a subtle shadow. Retain the section label and slide number at the top and the author/footer information at the bottom in the original theme. Use the existing Markdown layouts (cover, quote, cards, steps, files, compare, numbers, table, code, activity) for the corresponding content types. On narrow or portrait screens the layout becomes scrollable and cards stack; do not force a miniature 16:9 canvas on phones.

### Table of contents
The overview dialog has an independent scrolling content region and a fixed, non-scrolling header. The grid uses three columns, two at widths up to 860px and one up to 540px. Each item has a separate 2rem number column, left-aligned wrapping text, a 12px corner radius and a visible active state. Preserve access to the first and last item, keyboard focus and the ability to reopen the overview at the active slide. Do not apply generic pill styling to these multiline items.

### Notes, editor and feedback
The speaker-notes popup must remain readable and synchronized with the current slide. The Markdown editor uses a monospace font and distinguishes local temporary edits from published PR previews. Preserve clear labels, visible focus states, meaningful disabled states and status messages that do not rely solely on color.

## 6. Original brand assets

| Local asset | Role |
| --- | --- |
| docs/assets/brand/etamade-logo.svg | ETAMADE wordmark in portal/deck branding and slide footer |
| docs/assets/brand/etamade-mark.svg | Square favicon |
| docs/assets/brand/etamade-sculpture.svg | Decorative, low-opacity cover and hero graphic |
| docs/assets/brand/cda-logo.webp | CDA–UVT logo in portal and slide header |

Preserve aspect ratios, avoid distortion or recoloring of official logos without authorization, and use decorative elements behind rather than over readable text. The original sources and rights are listed in CREDITS.md. Source references: [ETAMADE website](https://etamade.ro/), [ETAMADE website repository](https://github.com/etamade-com/website), [CDA 2026](https://cda.uvt.ro/conferinta-cda-2026/).

## 7. Implementation map and design changes

| File | Purpose |
| --- | --- |
| docs/assets/base.css | Shared tokens, portal, seminar, buttons, tables, base accessibility |
| docs/assets/deck.css | Stage, slide layouts, responsive rules, overview, print |
| docs/assets/deck.js | Slide construction, identity labels, controls, notes popup and its inline styles |
| docs/assets/site.js | Safe Markdown rendering and common browser helpers |
| docs/index.html | Portal content and branding |
| docs/prezentare/index.html, seminar-exemplu.html | Deck shell, controls and asset references |
| docs/seminar/index.html | Seminar shell |
| tools/export-offline.py | Embeds CSS, JavaScript and local brand assets in standalone HTML |

For a theme replacement, inspect all these locations, including the hardcoded original event/author labels in deck.js and the speaker popup styles. Update logos, favicon, page titles, metadata, footer links, alternative text and offline export consistently. Preserve safe rendering and the preview authorization boundary. The current PR preview mechanism uses trusted default-branch design files, so it cannot demonstrate unmerged CSS/HTML/JS changes; test design changes locally or in a separately authorized environment.

## 8. Accessibility and visual acceptance checks

These are recommended quality checks for both original and adapted designs, not claims of certified compliance.

- Aim for WCAG 2.2 AA: at least 4.5:1 contrast for ordinary text and 3:1 for large text and relevant non-text controls, subject to the standard's exceptions. Provide visible keyboard focus, accessible names and logical reading order.
- Verify navigation, overview, dialogs, note synchronization and source editor using keyboard and pointer.
- Check every affected slide at 1366×768 and 1920×1080; check a narrow mobile viewport (e.g. 390×844) and portrait orientation. Look for overflow, clipped titles, overlapping footers, horizontal scrolling and text that becomes too small.
- Test long Romanian titles with diacritics, multiline buttons, code blocks, tables and the active overview item near the bottom of the list.
- Verify print and standalone offline exports, including assets without network access, and ensure the site works under a repository subpath.
- Respect reduced-motion preferences when introducing motion. Avoid unnecessary animation and distracting decoration.
- Report which visual and accessibility checks were actually performed; do not claim compliance from a palette or a static screenshot alone.

For implementation and test commands, see [organizare/dezvoltare-ai.md](organizare/dezvoltare-ai.md). For accessibility criteria, see [WCAG 2.2](https://www.w3.org/TR/WCAG22/).

## 9. Adopting a different design in a fork or template copy

The local maintainer may rewrite DESIGN.md entirely, choose different branding, adopt an existing institutional design system, or introduce a new UI framework according to AGENTS.md. Treat that decision as the new design baseline. Review the current implementation rather than reapplying the original palette or visual identity. Keep legal attribution for reused material, but do not require upstream branding in the new interface.
