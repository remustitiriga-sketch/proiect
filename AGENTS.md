# Repository instructions for AI coding agents

## Mission and audience
This is a reusable, browser-first GitHub education workshop, originally prepared for CDA 2026 at Universitatea de Vest din Timișoara (UVT), primarily for DPPD educators without programming experience. The original workshop lasts 150 minutes. Preserve its educational purpose: teachers learn to create, revise, discuss, version and publish teaching materials, not to become software developers. The repository is also a GitHub template; changes must work in independent copies.

## Start here
- Read [README.md](README.md) for the participant journey and [organizare/README.md](organizare/README.md) for the current agenda and slide references.
- Read [organizare/intretinere.md](organizare/intretinere.md) for local operation and export, [organizare/pages-preview.md](organizare/pages-preview.md) for deployment, and [05-resurse/acces-si-colaborare.md](05-resurse/acces-si-colaborare.md) for permissions.
- For visual changes, read [DESIGN.md](DESIGN.md). Its brand-specific guidance applies only to the original workshop; in forks and independently created template copies, it is optional reference material, not a design requirement.
- For architecture, editing constraints and regression checks, read [organizare/dezvoltare-ai.md](organizare/dezvoltare-ai.md) when relevant. Inspect actual files and current Git history before making assumptions. The working tree and current main branch are authoritative; do not rely on an old conversation or hardcoded slide count.

## Non-negotiable project conventions
- The current implementation is a static site with no package installation or build dependencies (the pinned, locally vendored QR encoder is the only third-party runtime library), using HTML, CSS, JavaScript, Markdown and Python standard-library utilities. Prefer this lightweight architecture for routine changes. The maintainer of each copy may explicitly choose a different presentation framework, generator, library or architecture. When proposing such a change, explain its trade-offs for usability, deployment, offline access and maintenance, obtain approval if not already requested, and update the relevant documentation and tests.
- Edit Markdown sources rather than generated presentations. Preserve normal site URLs, relative navigation, offline export and template portability.
- User-facing text is natural professional Romanian with diacritics, addressed respectfully to educators. Introduce the practical situation before technical terminology; retain exact English GitHub button labels. Keep projected slides concise; put detailed configuration, limitations and citations in speaker notes or guides.
- Maintain accessibility, keyboard navigation, responsive layouts, speaker notes, local source editing and the table of contents unless the maintainer explicitly requests a different interaction model. Follow DESIGN.md for the original repository's visual identity. In forks, template copies and independent derivatives, prioritize the local maintainer's design direction; never insist on retaining ETAMADE/CDA branding, colors, typography or layouts. Do not redistribute third-party marks beyond their permissions or imply an affiliation that does not exist.
- Use fictional examples only. Do not introduce personal student data, credentials, secrets or copyrighted materials without authorization. Preserve MIT for original code and CC BY 4.0 for original teaching content, including attribution and brand exclusions. See LICENSE, LICENSE-CONTENT.md and CREDITS.md.
- Verify changing platform facts (plans, credits, quotas, UI steps, policy) against current official documentation. Distinguish observed examples from entitlements, estimates from measurements, and product limits from guarantees.

## Discovery and static publishing
- Read [organizare/discovery.md](organizare/discovery.md). Keep metadata, schema and AI discovery configuration in `config/discovery/`; generate public HTML and indexes from trusted Markdown at build time, not by committing generated pages. Maintain static reading links and avoid indexing PR previews. Fork/template owners must explicitly configure their own identity and opt into indexing.

## Security and deployment
- Never weaken Pages authorization: external fork PRs must not allocate Pages runners, publish previews, or receive automated preview comments. Keep ignored events isolated from authorized deployment concurrency.
- Internal previews are restricted to eligible PRs targeting the default branch, with actual write permissions checked by the existing script. Keep fail-closed behavior; association alone is not permission. Reconcile previews on authorized events, including closed PRs and revoked access.
- The privileged workflow executes only trusted default-branch code. Never checkout or execute PR code in a privileged context, interpolate untrusted event fields into shell commands, or publish PR HTML/JS/CSS/SVG. Only the explicitly allowlisted Markdown sources (including the bibliography) and validated raster assets under docs/assets/ are taken from the PR revision as data. Preserve immutable-SHA, regular-file, path, format, identity and size/count checks; never publish executable or active content from a PR. Keep DOM rendering safe and URL validation intact.
- Use repository context and least-privilege GITHUB_TOKEN; no organization-specific access requirements, PATs, hardcoded owners, or broad permissions. GitHub settings and environment protections are separate from repository files. Do not change permissions or deployment settings without explicit authorization.

## Working process
1. Inspect status, branch, relevant files and open changes. Preserve unrelated work. Prefer a small focused branch and PR; never merge, force-push, publish manually or change repository settings unless requested.
2. Update related teaching materials together: agenda, slide numbering and notes, exercise instructions, portal links, bibliography and facilitator guide as appropriate. Do not silently change the original workshop duration.
3. Run relevant checks. For Python: `python3 -m unittest discover -s tests`. For JavaScript (if Node is available): `node --check docs/assets/site.js` and `node --check docs/assets/deck.js`, `node --check docs/assets/qr.js` and `node --test tests/test_qr.cjs`. For site: `python3 -m http.server 8000 --directory docs`. For offline exports: `python3 tools/export-offline.py` and `python3 tools/export-offline.py --demo seminar-offline.html`.
4. Check rendered slides and links, especially after inserting slides. Verify affected behavior rather than claiming success from syntax alone. Do not commit generated offline exports or caches.
5. Report changed files, tests actually run and their results, remaining limitations and any decisions not specified by the maintainer. If using a connector without shell/browser access, explicitly distinguish source inspection from executed tests.

Keep this file short and stable. Update detailed guidance when the architecture changes; do not create duplicate independent policies for each AI client.
