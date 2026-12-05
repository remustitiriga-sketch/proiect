#!/usr/bin/env python3
"""Build crawlable production HTML and discovery assets from trusted public sources.

No third-party packages, network requests or client-side indexing dependencies.
The Pages preview builder must call this only for production, never for PR data.
"""
import argparse
import html
import json
import os
from pathlib import Path
import posixpath
import re
import shutil
import textwrap
from urllib.parse import quote, urlsplit, urlunsplit
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
CONFIG = ROOT / "config" / "discovery"
FENCE = chr(96) * 3
INLINE = re.compile(
    r"(!?\[[^\]\n]*\]\([^)\n]+\)|\x60[^\x60\n]+\x60|\*\*[^*\n]+\*\*|"
    r"\*[^*\n]+\*|https?://[^\s<>]+)"
)
LINK = re.compile(r"(!?)\[([^\]\n]*)\]\(([^)\n]+)\)")
HEADING = re.compile(r"^(#{1,6})\s+(.+)$")
LIST = re.compile(r"^\s*([-*+]|\d+\.)\s+(.+)$")
TABLE_RULE = re.compile(r"^\s*\|?\s*:?-{3,}")


def esc(value):
    return html.escape(str(value), quote=True)


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8"))


def route(file):
    return file[:-len("index.html")] if file.endswith("/index.html") or file == "index.html" else file


def clean_markdown(text):
    """Remove slide metadata, speaker notes and other comments outside fences."""
    lines = []
    fenced = False
    in_comment = False
    for line in text.splitlines():
        if not in_comment and line.lstrip().startswith(FENCE):
            fenced = not fenced
            lines.append(line)
            continue
        if fenced:
            lines.append(line)
            continue
        while line:
            if in_comment:
                end = line.find("-->")
                if end < 0:
                    line = ""
                    break
                line = line[end + 3:]
                in_comment = False
            else:
                start = line.find("<!--")
                if start < 0:
                    break
                end = line.find("-->", start + 4)
                if end < 0:
                    line = line[:start]
                    if line.strip():
                        lines.append(line)
                    line = ""
                    in_comment = True
                    break
                line = line[:start] + line[end + 3:]
        if not in_comment:
            lines.append(line)
    return "\n".join(lines).strip()


def split_slides(text):
    slides, current = [], []
    fenced = False
    for line in clean_markdown(text).splitlines():
        if line.lstrip().startswith(FENCE):
            fenced = not fenced
        if not fenced and line.strip() == "---":
            if "\n".join(current).strip():
                slides.append("\n".join(current).strip())
            current = []
        else:
            current.append(line)
    if "\n".join(current).strip():
        slides.append("\n".join(current).strip())
    return slides


def plain(text):
    text = LINK.sub(lambda m: m[2], text)
    return re.sub(r"[\x60*]", "", text).strip()


def slug(text):
    return re.sub(r"[^\w\- ]", "", plain(text).lower()).replace(" ", "-") or "sectiune"


def first_heading(text, fallback):
    match = re.search(r"^#\s+(.+)$", clean_markdown(text), re.M)
    return plain(match[1]) if match else fallback


def description(text, name):
    lines = clean_markdown(text).splitlines()
    for line in lines:
        if line.strip() and not re.match(r"^\s*(?:#|[-*+]\s|>|\||\d+\.)", line):
            value = plain(line)
            if value and not value.startswith(FENCE) and len(value) >= 30:
                return textwrap.shorten(value, width=158, placeholder="…")
    return f"{name}. Resursă didactică pentru atelierul GitHub pentru educație."


class Build:
    def __init__(self, output, repository, branch, root=ROOT, server="https://github.com", base_url=None):
        self.root, self.output = Path(root), Path(output)
        self.repository, self.branch = repository, branch
        if not re.fullmatch(r"[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+", repository):
            raise ValueError("Repository must be owner/name")
        self.repo_url = server.rstrip("/") + "/" + repository
        config = self.root / "config" / "discovery"
        self.site = read_json(config / "site.json")
        self.config = read_json(config / "pages.json")
        self.schema = read_json(config / "schema.json")
        self.ai = read_json(config / "ai.json")
        original = repository.lower() == self.site["repository"].lower()
        # A template copy must opt into its own identity and indexing.
        self.index = bool(self.site["index"] and original)
        owner, name = repository.split("/")
        default = f"https://{owner.lower()}.github.io/"
        if name.lower() != f"{owner.lower()}.github.io":
            default += quote(name, safe="") + "/"
        cname = self.output / "CNAME"
        configured = self.site.get("baseUrl") if original else None
        custom = "https://" + cname.read_text(encoding="utf-8").strip() if cname.is_file() else None
        self.base = (base_url or configured or custom or default).rstrip("/") + "/"
        parsed = urlsplit(self.base)
        if parsed.scheme != "https" or not parsed.hostname or parsed.username or parsed.password or parsed.query or parsed.fragment or re.search(r"\s", self.base):
            raise ValueError("Discovery base URL must be an absolute HTTPS site URL without query/fragment")
        self.pages = dict(self.config["pages"])
        self.sources = {}
        self.groups = {}
        self.texts = {}
        self.generated = set()

    def url(self, file):
        return self.base + quote(route(file), safe="/")

    def relative(self, target, page):
        target_route = route(target)
        parent = posixpath.dirname(page) or "."
        value = posixpath.relpath(target_route or ".", parent)
        if not target_route or target_route.endswith("/"):
            value += "/"
        return quote(value, safe="/.")

    def blob(self, path):
        return self.repo_url + "/blob/" + quote(self.branch, safe="") + "/" + quote(path, safe="/")

    def resolve(self, raw, source, page, absolute=False):
        """Map repository-relative Markdown links to the generated reading pages."""
        raw = raw.strip()
        if not raw or any(ord(c) < 32 for c in raw) or raw.startswith("//"):
            return None
        try:
            u = urlsplit(raw)
        except ValueError:
            return None
        if u.scheme:
            return raw if u.scheme in ("https", "http", "mailto") else None
        if u.netloc or u.path.startswith("/"):
            return None
        if not u.path:
            return (self.url(page) if absolute else "") + ("?" + u.query if u.query else "") + ("#" + u.fragment if u.fragment else "")
        target = posixpath.normpath(posixpath.join(posixpath.dirname(source), u.path))
        if target == ".." or target.startswith("../"):
            return None
        target_page = self.sources.get(target) or self.sources.get(target.rstrip("/") + "/README.md")
        if not target_page and target.startswith("docs/"):
            candidate = target.removeprefix("docs/").rstrip("/")
            candidate = candidate if candidate in self.pages else candidate + "/index.html"
            if candidate in self.pages:
                target_page = candidate
        if target_page:
            href = self.url(target_page) if absolute else self.relative(target_page, page)
        elif target.startswith("docs/") and (self.output / target.removeprefix("docs/")).is_file():
            asset = target.removeprefix("docs/")
            href = self.url(asset) if absolute else self.relative(asset, page)
        else:
            href = self.blob(target)
        return href + ("?" + u.query if u.query else "") + ("#" + u.fragment if u.fragment else "")

    def inline(self, text, source, page):
        pieces, last = [], 0
        for match in INLINE.finditer(text):
            pieces.append(esc(text[last:match.start()]))
            token = match[0]
            link = LINK.fullmatch(token)
            if link:
                href = self.resolve(link[3], source, page)
                if link[1]:
                    # The link may reference a repository image; no raw HTML is accepted.
                    pieces.append(f'<img src="{esc(href)}" alt="{esc(link[2])}" loading="lazy">' if href else esc(link[2]))
                else:
                    # QR is a browser-only enhancement. The reading version remains
                    # usable without JavaScript and links to the identical resource.
                    label = re.sub(r"^QR:\s+", "", link[2])
                    pieces.append(f'<a href="{esc(href)}">{esc(label)}</a>' if href else esc(label))
            elif token.startswith(FENCE[0]):
                pieces.append("<code>" + esc(token[1:-1]) + "</code>")
            elif token.startswith("**"):
                pieces.append("<strong>" + self.inline(token[2:-2], source, page) + "</strong>")
            elif token.startswith("*"):
                pieces.append("<em>" + self.inline(token[1:-1], source, page) + "</em>")
            else:
                url = token.rstrip(".,;:")
                href = self.resolve(url, source, page)
                pieces.append(f'<a href="{esc(href)}">{esc(url)}</a>' if href else esc(url))
                pieces.append(esc(token[len(url):]))
            last = match.end()
        pieces.append(esc(text[last:]))
        return "".join(pieces)

    def markdown(self, text, source, page, heading_offset=0, skip_title=False):
        """Render the project's documented Markdown subset to safe semantic HTML."""
        lines = clean_markdown(text).splitlines()
        result, i, seen_title, used_ids = [], 0, False, set()
        inline = lambda value: self.inline(value, source, page)

        def table_at(j):
            return j + 1 < len(lines) and lines[j].strip().startswith("|") and TABLE_RULE.match(lines[j+1])

        def start(j):
            if j >= len(lines):
                return True
            value = lines[j].strip()
            return not value or value.startswith((FENCE, ">", "#")) or bool(LIST.match(value)) or value == "---" or bool(table_at(j))

        def cells(line):
            return [part.strip() for part in line.strip().strip("|").split("|")]

        while i < len(lines):
            line = lines[i].strip()
            if not line:
                i += 1
                continue
            if line.startswith(FENCE):
                code = []
                i += 1
                while i < len(lines) and not lines[i].lstrip().startswith(FENCE):
                    code.append(lines[i])
                    i += 1
                if i < len(lines):
                    i += 1
                result.append('<pre class="code-block"><code>' + esc("\n".join(code)) + "</code></pre>")
                continue
            h = HEADING.match(line)
            if h:
                i += 1
                if len(h[1]) == 1 and not seen_title:
                    seen_title = True
                    if skip_title:
                        continue
                level = min(6, len(h[1]) + heading_offset)
                anchor = slug(h[2])
                unique, suffix = anchor, 1
                while unique in used_ids:
                    unique = f"{anchor}-{suffix}"
                    suffix += 1
                used_ids.add(unique)
                result.append(f'<h{level} id="{esc(unique)}">{inline(h[2])}</h{level}>')
                continue
            if line == "---":
                result.append("<hr>")
                i += 1
                continue
            if table_at(i):
                head = "".join(f'<th scope="col">{inline(cell)}</th>' for cell in cells(lines[i]))
                i += 2
                rows = []
                while i < len(lines) and lines[i].strip().startswith("|"):
                    rows.append("<tr>" + "".join(f"<td>{inline(cell)}</td>" for cell in cells(lines[i])) + "</tr>")
                    i += 1
                result.append('<div class="table-wrap"><table><thead><tr>' + head + "</tr></thead><tbody>" + "".join(rows) + "</tbody></table></div>")
                continue
            if line.startswith(">"):
                parts = []
                while i < len(lines) and lines[i].strip().startswith(">"):
                    parts.append(lines[i].strip()[1:].strip())
                    i += 1
                result.append("<blockquote><p>" + inline(" ".join(parts)) + "</p></blockquote>")
                continue
            item = LIST.match(line)
            if item:
                ordered = item[1].endswith(".")
                tag = "ol" if ordered else "ul"
                items = []
                while i < len(lines):
                    item = LIST.match(lines[i])
                    if not item or item[1].endswith(".") != ordered:
                        break
                    value = item[2]
                    value = re.sub(r"^\[([ xX])\]\s+", lambda m: ("☑ " if m[1].lower() == "x" else "☐ "), value)
                    items.append("<li>" + inline(value) + "</li>")
                    i += 1
                result.append(f"<{tag}>" + "".join(items) + f"</{tag}>")
                continue
            paragraph = [line]
            i += 1
            while i < len(lines) and not start(i):
                paragraph.append(lines[i].strip())
                i += 1
            result.append("<p>" + inline(" ".join(paragraph)) + "</p>")
        return "\n".join(result)

    def collect(self):
        # Inventory all public content before resolving links; no administration,
        # developer instructions, PR sources, licenses or private data are bundled.
        for file, page in list(self.pages.items()):
            if "source" not in page:
                continue
            source = page["source"]
            text = (self.root / source).read_text(encoding="utf-8")
            self.texts[source] = text
            self.sources[source] = page.get("reading", file)
            if "reading" in page:
                reading = page["reading"]
                self.pages[reading] = {
                    "title": page["name"] + self.config["reading"]["titleSuffix"],
                    "name": page["name"] + self.config["reading"]["titleSuffix"],
                    "description": page["description"] + self.config["reading"]["descriptionSuffix"],
                    "kind": "reading", "source": source, "interactive": file,
                }
        catalog = dict(self.config["catalog"])
        self.catalog = catalog.pop("file")
        self.pages[self.catalog] = catalog
        kinds = {"02-exercitii": "exercise", "03-modele-didactice": "template",
                 "04-proiecte-acasa": "project", "05-resurse": "resource"}
        for folder, label in self.config["collections"].items():
            group = []
            for source in sorted((self.root / folder).glob("*.md")):
                path = source.relative_to(self.root).as_posix()
                file = f"materiale/{folder}/{source.stem}/index.html" if source.stem != "README" else f"materiale/{folder}/index.html"
                text = source.read_text(encoding="utf-8")
                name = first_heading(text, source.stem)
                meta = {"name": name, "title": name + " | " + self.site["name"],
                        "description": description(text, name), "kind": kinds.get(folder, "resource"), "source": path}
                meta.update(self.config.get("overrides", {}).get(path, {}))
                if file in self.pages:
                    raise ValueError(f"Duplicate discovery page: {file}")
                # Keep the existing generated resource URL, but point its canonical
                # at a dedicated public guide when the same Markdown is already mapped.
                canonical = self.sources.get(path)
                if canonical:
                    meta["alias"] = canonical
                self.pages[file] = meta
                self.sources[path] = canonical or file
                self.texts[path] = text
                group.append(canonical or file)
            if not group:
                raise ValueError(f"Empty public collection: {folder}")
            self.groups[label] = group

    def link(self, target, page, label=None):
        return f'<a href="{esc(self.relative(target, page))}">{esc(label or self.pages[target]["name"])}</a>'

    def graph(self, file, meta):
        url = self.url(file)
        site_id, author_id, publisher_id = (self.base + "#" + kind for kind in ("website", "author", "publisher"))
        web = {"@type": self.schema["websiteType"], "@id": site_id, "url": self.base,
               "name": self.site["name"], "description": self.site["description"],
               "inLanguage": self.site["language"], "publisher": {"@id": publisher_id}}
        author = {"@type": self.schema["authorType"], "@id": author_id, **self.site["author"]}
        publisher = {"@type": self.schema["publisherType"], "@id": publisher_id, **self.site["publisher"]}
        page = {"@type": self.schema["collectionPageType"] if meta["kind"] == "catalog" else self.schema["pageType"],
                "@id": url + "#webpage", "url": url, "name": meta["name"],
                "description": meta["description"], "inLanguage": self.site["language"],
                "isPartOf": {"@id": site_id}}
        graph = [web, author, publisher, page]
        if file != "index.html":
            crumbs = [("index.html", self.site["name"])]
            if file.startswith("materiale/") and file != self.catalog:
                crumbs.append((self.catalog, self.pages[self.catalog]["name"]))
            crumbs.append((file, meta["name"]))
            breadcrumb = {"@type": "BreadcrumbList", "@id": url + "#breadcrumb",
                          "itemListElement": [{"@type": "ListItem", "position": i,
                                               "name": name, "item": self.url(target)}
                                              for i, (target, name) in enumerate(crumbs, 1)]}
            page["breadcrumb"] = {"@id": breadcrumb["@id"]}
            graph.append(breadcrumb)
        resource = self.schema["resourceTypes"].get(meta["kind"])
        if resource:
            entity = {**resource, "@id": url + "#resource", "url": url,
                      "name": meta["name"], "description": meta["description"],
                      "inLanguage": self.site["language"], "author": {"@id": author_id},
                      "publisher": {"@id": publisher_id}, "license": self.site["contentLicense"],
                      "creditText": self.site["attribution"], "audience": self.schema["audience"],
                      "mainEntityOfPage": {"@id": page["@id"]}}
            page["mainEntity"] = {"@id": entity["@id"]}
            graph.append(entity)
        return {"@context": "https://schema.org", "@graph": graph}

    def metadata(self, file, source):
        meta = self.pages[file]
        alias = meta.get("alias")
        canonical = self.url(alias or file)
        title = self.pages[alias]["title"] if alias else meta["title"]
        # Remove original tags so each output page has exactly one canonical,
        # one description and one robots policy. The source remains editable.
        source = re.sub(r"<title\b[^>]*>.*?</title>", "", source, count=1, flags=re.I | re.S)
        source = re.sub(r'<meta\s+name=["\'](?:description|robots|author)["\'][^>]*>', "", source, flags=re.I)
        source = re.sub(r'<link\s+rel=["\']canonical["\'][^>]*>', "", source, flags=re.I)
        tags = [f"<title>{esc(title)}</title>", f'<link rel="canonical" href="{esc(canonical)}">',
                '<meta name="robots" content="' + ("index, follow, max-image-preview:large, max-snippet:-1" if self.index and not alias else "noindex, follow") + '">']
        if not alias:
            def tag(key, value, prop="name"):
                tags.append(f'<meta {prop}="{esc(key)}" content="{esc(value)}">')
            tag("description", meta["description"])
            tag("og:title", meta["name"], "property")
            tag("og:description", meta["description"], "property")
            tag("og:url", canonical, "property")
            tag("og:type", "website" if meta["kind"] in ("workshop", "catalog") else "article", "property")
            tag("og:site_name", self.site["name"], "property")
            tag("og:locale", self.site["locale"], "property")
            image = self.site.get("socialImage") if self.index else None
            if image:
                image = image if image.startswith("https://") else self.base + image.lstrip("/")
                tag("og:image", image, "property")
                tag("twitter:image", image)
            tag("twitter:card", "summary_large_image" if image else "summary")
            tag("twitter:title", meta["name"])
            tag("twitter:description", meta["description"])
            if self.index:
                tag("author", self.site["author"]["name"])
                for key, value in self.site.get("verification", {}).items():
                    if key not in {"google-site-verification", "msvalidate.01"}:
                        raise ValueError(f"Unknown verification metadata: {key}")
                    if value and file == "index.html":
                        tag(key, value)
                data = json.dumps(self.graph(file, meta), ensure_ascii=True).replace("<", "\\u003c")
                tags.append('<script type="application/ld+json">' + data + "</script>")
        result, n = re.subn(r"</head>", lambda _: "\n" + "\n".join(tags) + "\n</head>", source, count=1, flags=re.I)
        if n != 1:
            raise ValueError(f"Missing head: {file}")
        return result

    def article_page(self, file, body, source=None):
        meta = self.pages[file]
        css = self.relative("assets/base.css", file)
        icon = self.relative("assets/brand/etamade-mark.svg", file)
        nav = self.link("index.html", file, "Atelier") + " · " + self.link(self.catalog, file, "Materiale didactice")
        attribution = esc(self.site["attribution"])
        source_link = f' · <a href="{esc(self.blob(source))}">Sursa Markdown pe GitHub</a>' if source else ""
        return (f'<!doctype html><html lang="{esc(self.site["language"])}"><head><meta charset="utf-8">'
                f'<meta name="viewport" content="width=device-width, initial-scale=1">'
                f'<link rel="stylesheet" href="{esc(css)}"><link rel="icon" type="image/svg+xml" href="{esc(icon)}"></head>'
                f'<body><header class="site-header"><nav class="nav" aria-label="Navigare">{nav}</nav></header>'
                f'<main class="shell"><article class="article"><h1>{esc(meta["name"])}</h1>{body}</article></main>'
                f'<footer class="site-footer">{attribution} · <a rel="license" href="{esc(self.site["contentLicense"])}">CC BY 4.0</a>'
                f'{source_link} · <a href="{esc(self.repo_url)}">Repository</a></footer></body></html>')

    def resource_page(self, file, meta):
        source = meta["source"]
        text = self.texts[source]
        if meta["kind"] == "reading":
            slides = split_slides(text)
            if not slides:
                raise ValueError(f"Empty presentation: {source}")
            parts = [f'<p>{self.link(meta["interactive"], file, "Deschideți prezentarea interactivă")} · '
                     f'<a href="{esc(self.blob(source))}">Markdown și note pentru prezentator</a></p>',
                     f'<p>{esc(meta["description"])}</p><nav aria-label="Cuprins"><h2>Cuprins</h2><ol>']
            for i, slide in enumerate(slides, 1):
                name = first_heading(slide, f"Slide {i}")
                parts.append(f'<li><a href="#slide-{i}">{esc(name)}</a></li>')
            parts.append("</ol></nav>")
            for i, slide in enumerate(slides, 1):
                parts.append(f'<section id="slide-{i}">' + self.markdown(slide, source, file, heading_offset=1) +
                             f'<p><a href="{esc(self.relative(meta["interactive"], file))}#slide-{i}">Deschideți slide-ul {i}</a></p></section>')
            body = "\n".join(parts)
        else:
            body = self.markdown(text, source, file, skip_title=True)
        return self.article_page(file, body, source)

    def catalog_page(self):
        file = self.catalog
        intro = [f'<p>{esc(self.pages[file]["description"])}</p><h2>Prezentări și seminar</h2><ul>']
        for target, meta in self.pages.items():
            if meta.get("kind") in ("reading", "guide"):
                intro.append(f"<li>{self.link(target, file)} — {esc(meta['description'])}</li>")
        intro.append("</ul>")
        for label, files in self.groups.items():
            intro.append(f"<h2>{esc(label)}</h2><ul>")
            for target in files:
                intro.append(f"<li>{self.link(target, file)} — {esc(self.pages[target]['description'])}</li>")
            intro.append("</ul>")
        if self.index and self.ai["enabled"]:
            intro.append('<h2>Acces textual</h2><p><a href="../llms.txt">Index pentru instrumente AI</a></p>')
        return self.article_page(file, "\n".join(intro))

    def enrich_existing(self, file, meta, source):
        if file == "index.html":
            content = '<section><h2 class="section-title">Materiale didactice în format de lectură</h2><p>Consultați exercițiile, modelele și ghidurile direct în browser, fără a deschide un cont GitHub.</p><div class="actions">'
            content += self.link(self.catalog, file, "Biblioteca de materiale") + " · "
            content += " · ".join(self.link(target, file) for target, item in self.pages.items() if item.get("kind") == "reading")
            content += '</div></section>'
            if self.index and self.ai["enabled"]:
                content += '<p><a href="llms.txt">Index textual pentru instrumente AI</a></p>'
            source = source.replace("</main>", content + "</main>", 1)
        elif meta.get("kind") == "presentation":
            text = self.texts[meta["source"]]
            reading = meta["reading"]
            href = esc(self.relative(reading, file))
            fallback = (f'<div class="slide-header"><h1>{esc(meta["name"])}</h1></div>'
                        f'<div class="slide-body"><p>{esc(meta["description"])}</p>'
                        f'<p><a href="{href}">Citiți întreaga prezentare fără JavaScript</a>.</p></div>')
            old = '<div class="loading">Se încarcă prezentarea…</div>'
            if old not in source:
                raise ValueError(f"Missing deck fallback marker: {file}")
            source = source.replace(old, fallback, 1)
            marker = '<div class="deck-tools" aria-label="Instrumente de prezentare">'
            if marker not in source:
                raise ValueError(f"Missing deck tools marker: {file}")
            source = source.replace(marker, marker + f'<a class="button small" href="{href}" title="Versiune de lectură">Text</a>', 1)
            # Same safe embedding convention as the existing offline exporter.
            embedded = json.dumps(text, ensure_ascii=True).replace("<", "\\u003c").replace(">", "\\u003e")
            marker = '<script src="../assets/site.js"></script>'
            if marker not in source:
                raise ValueError(f"Missing site script marker: {file}")
            source = source.replace(marker, '<script>window.CDA_EMBEDDED_MARKDOWN=' + embedded + ';</script>\n' + marker, 1)
        elif meta.get("kind") == "guide":
            old = '<article class="article" id="article">Se încarcă ghidul…</article>'
            if old not in source:
                raise ValueError(f"Missing seminar article marker: {file}")
            body = self.markdown(self.texts[meta["source"]], meta["source"], file)
            source = source.replace(old, '<article class="article" id="article" data-static-rendered>' + body + "</article>", 1)
        # Ensure the links are useful to non-JS crawlers. The browser still
        # applies its existing sourceRef handling for editable repository links.
        def repo_link(match):
            path = html.unescape(match[1])
            path = re.sub(r"^/(blob|tree|edit)/main(?=/|$)", lambda m: "/" + m[1] + "/" + quote(self.branch, safe=""), path)
            return f'data-repo-path="{esc(match[1])}" href="{esc(self.repo_url + path)}"'
        source = re.sub(r'data-repo-path="([^"]*)" href="[^"]*"', repo_link, source)
        return source

    def write(self, file, body):
        path = self.output / file
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(body, encoding="utf-8")
        self.generated.add(file)

    def machine_files(self):
        indexed = [(file, meta) for file, meta in self.pages.items() if "alias" not in meta and self.index]
        sitemap = ET.Element("urlset", xmlns="http://www.sitemaps.org/schemas/sitemap/0.9")
        for file, _ in indexed:
            ET.SubElement(ET.SubElement(sitemap, "url"), "loc").text = self.url(file)
        if indexed:
            ET.indent(sitemap)
            self.write("sitemap.xml", ET.tostring(sitemap, encoding="unicode", xml_declaration=True) + "\n")
        # A project Pages site cannot control the host-root robots.txt. This
        # project-local file is useful for custom/root hosts and manual discovery.
        # Do not disallow preview URLs: crawlers need to see their noindex tags.
        robots = "User-agent: *\nAllow: /\n"
        if indexed:
            robots += f"\nSitemap: {self.base}sitemap.xml\n"
        self.write("robots.txt", robots)
        if not indexed or not self.ai["enabled"]:
            return
        selected = [(file, meta) for file, meta in indexed if meta["kind"] in self.ai["includeKinds"]]
        lines = ["# " + self.site["name"], "", "> " + self.ai["summary"], "",
                 self.site["attribution"], "", "## Resurse publice", ""]
        for file, meta in selected:
            lines.append(f'- [{meta["name"]}]({self.url(file)}): {meta["description"]}')
        lines.extend(["", "## Sursă și licențiere", "", f"- [Repository]({self.repo_url})",
                      f'- [Licență pentru materialele didactice originale]({self.site["contentLicense"]})'])
        if self.ai["fullText"]:
            lines.append(f"- [Textul materialelor]({self.base}llms-full.txt)")
            full = lines[:]
            seen = set()
            for file, meta in selected:
                source = meta.get("source")
                if not source or source in seen or meta["kind"] == "presentation":
                    continue
                seen.add(source)
                text = clean_markdown(self.texts[source])
                # Resolve Markdown links in the combined text, not relative to
                # llms-full.txt. Preserve code fences literally.
                chunks = []
                fenced = False
                for line in text.splitlines():
                    if line.lstrip().startswith(FENCE):
                        fenced = not fenced
                    if not fenced:
                        line = LINK.sub(lambda m: f'{m[1]}[{m[2]}]({self.resolve(m[3], source, file, absolute=True) or "#"})', line)
                    chunks.append(line)
                full.extend(["", "---", "", "## " + meta["name"], self.url(file), "", "\n".join(chunks)])
            self.write("llms-full.txt", "\n".join(full) + "\n")
        self.write("llms.txt", "\n".join(lines) + "\n")

    def run(self):
        self.collect()
        existing = set(self.config["pages"])
        actual = {p.relative_to(self.output).as_posix() for p in self.output.rglob("*.html")}
        if actual != existing:
            raise ValueError(f"Update config/discovery/pages.json for HTML changes: {actual ^ existing}")
        for file, meta in self.pages.items():
            if file in existing:
                source = (self.output / file).read_text(encoding="utf-8")
                source = self.enrich_existing(file, meta, source)
            elif file == self.catalog:
                source = self.catalog_page()
            else:
                source = self.resource_page(file, meta)
            self.write(file, self.metadata(file, source))
        self.machine_files()
        print(f"Prepared {len(self.pages)} HTML pages; indexing {'enabled' if self.index else 'disabled'} for {self.repository}")


def render_production(output, repository, branch, root=ROOT, server="https://github.com", base_url=None):
    """Render a fresh copy of trusted docs/ in place, before preview assembly."""
    Build(output, repository, branch, root=root, server=server, base_url=base_url).run()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--repository", default=os.environ.get("GITHUB_REPOSITORY"))
    parser.add_argument("--branch", default=os.environ.get("DEFAULT_BRANCH", "main"))
    parser.add_argument("--base-url", help="Absolute HTTPS URL of the published site")
    args = parser.parse_args()
    if args.output.exists():
        parser.error("--output must not exist")
    repository = args.repository or read_json(CONFIG / "site.json")["repository"]
    shutil.copytree(ROOT / "docs", args.output)
    render_production(args.output, repository, args.branch, base_url=args.base_url)
