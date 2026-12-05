# GitHub Copilot repository instructions

Use the root AGENTS.md as the shared development guide. Read it and the referenced documents before making substantive changes.

- This is a Romanian educational workshop for non-technical teachers, also distributed as a reusable repository template. Keep explanations natural, concrete and beginner-friendly; preserve English UI labels where needed.
- Prefer the current dependency-free static HTML/CSS/JavaScript/Markdown architecture and Python standard-library tools for routine changes. The maintainer may explicitly choose alternative frameworks or dependencies; follow AGENTS.md for migration guidance. Edit the Markdown source, not a generated deck.
- Preserve offline export and accessible navigation. Consult DESIGN.md for the original workshop's visual identity; its brand and visual choices are optional reference material in forks and template copies. Follow the local maintainer's design direction. Preserve legal attribution (MIT code, CC BY 4.0 original teaching content; third-party marks excluded), independently of visual branding.
- Never execute untrusted PR code in privileged Actions. External fork PRs must not start Pages jobs; internal previews require verified write permissions and are restricted to approved Markdown data. Keep least-privilege permissions, safe rendering and template portability.
- Update agenda, notes, exercises, portal and facilitator guide consistently when the teaching sequence changes. Verify current GitHub facts against official documentation.
- Run relevant unit tests and syntax checks, verify the site and offline output when possible, and report untested behavior. Do not merge or alter repository settings without authorization.

See AGENTS.md and organizare/dezvoltare-ai.md for exact commands, paths and verification guidance.
