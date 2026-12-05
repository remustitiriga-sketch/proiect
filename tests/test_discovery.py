"""Static discovery regression tests: no network or credentials."""
import json
from pathlib import Path
import shutil
import tempfile
import unittest
from unittest.mock import patch
from html.parser import HTMLParser
import xml.etree.ElementTree as ET
from urllib.parse import urljoin, urlsplit, unquote
from tools import discovery, pages_preview


class Scan(HTMLParser):
    def __init__(self, source):
        super().__init__()
        self.links, self.canonicals, self.robots, self.descriptions, self.schemas = [], [], [], [], []
        self.in_schema = False
        self.feed(source)

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == "a" and "href" in attrs:
            self.links.append(attrs["href"])
        if tag == "link" and attrs.get("rel") == "canonical":
            self.canonicals.append(attrs["href"])
        if tag == "meta" and attrs.get("name") == "robots":
            self.robots.append(attrs["content"])
        if tag == "meta" and attrs.get("name") == "description":
            self.descriptions.append(attrs["content"])
        self.in_schema = tag == "script" and attrs.get("type") == "application/ld+json"

    def handle_data(self, data):
        if self.in_schema:
            self.schemas.append(json.loads(data))

    def handle_endtag(self, tag):
        if tag == "script":
            self.in_schema = False


class DiscoveryTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        cls.output = Path(cls.tmp.name) / "site"
        cls.repository = discovery.read_json(discovery.CONFIG / "site.json")["repository"]
        shutil.copytree(discovery.ROOT / "docs", cls.output)
        cls.build = discovery.Build(cls.output, cls.repository, "main")
        cls.build.run()

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def read(self, file):
        return (self.output / file).read_text(encoding="utf-8")

    def test_sitemap_and_schema(self):
        tree = ET.parse(self.output / "sitemap.xml")
        locations = {n.text for n in tree.findall(".//{*}loc")}
        self.assertGreater(len(locations), 20)
        expected = {self.build.url(file) for file, meta in self.build.pages.items() if "alias" not in meta}
        self.assertEqual(locations, expected)
        for file, meta in self.build.pages.items():
            with self.subTest(file=file):
                scan = Scan(self.read(file))
                self.assertEqual(scan.canonicals, [self.build.url(meta.get("alias", file))])
                self.assertEqual(len(scan.robots), 1)
                if "alias" not in meta:
                    self.assertEqual(len(scan.descriptions), 1)
                    self.assertEqual(len(scan.schemas), 1)
                    self.assertEqual(scan.schemas[0]["@context"], "https://schema.org")
                    author = next(node for node in scan.schemas[0]["@graph"] if node.get("@type") == self.build.schema["authorType"])
                    if "sameAs" in self.build.site["author"]:
                        self.assertEqual(author["sameAs"], self.build.site["author"]["sameAs"])
                    self.assertNotIn("noindex", scan.robots[0])
                else:
                    self.assertIn("noindex", scan.robots[0])
        self.assertNotIn("/preview/", self.read("sitemap.xml"))

    def test_static_reading_and_guide(self):
        guide = self.read("seminar/index.html")
        self.assertIn("<h1", guide)
        self.assertIn("Ce pregătim înainte de seminar", guide)
        self.assertIn("data-static-rendered", guide)
        self.assertNotIn("Se încarcă ghidul", guide)
        for meta in self.build.pages.values():
            if "reading" in meta:
                text = self.read(meta["reading"])
                self.assertNotIn("<!-- notes", text)
                source = self.build.texts[meta["source"]]
                self.assertEqual(text.count('<section id="slide-'), len(discovery.split_slides(source)))
                self.assertIn("Deschideți prezentarea interactivă", text)
        self.assertIn("CDA_EMBEDDED_MARKDOWN", self.read("prezentare/index.html"))
        self.assertIn("Citiți întreaga prezentare fără JavaScript", self.read("prezentare/index.html"))

    def test_bibliography_and_qr_reading_link(self):
        page = self.read("bibliografie/index.html")
        self.assertIn("data-static-rendered", page)
        self.assertIn("10.1007/BF00138871", page)
        self.assertEqual(self.build.sources["05-resurse/bibliografie.md"], "bibliografie/index.html")
        old = "materiale/05-resurse/bibliografie/index.html"
        self.assertEqual(Scan(self.read(old)).canonicals, [self.build.url("bibliografie/index.html")])
        # The infrastructure PR does not require the workshop-specific closing slide.
        reading_html = self.build.markdown(
            "[QR: Bibliografie](../bibliografie/)", "docs/prezentare/slide-uri.md",
            "prezentare/text/index.html")
        reading = Scan(reading_html)
        self.assertNotIn("QR: Bibliografie", reading_html)
        self.assertEqual(len(reading.links), 1)
        self.assertEqual(urljoin(self.build.url("prezentare/text/index.html"), reading.links[0]),
                         self.build.url("bibliografie/index.html"))
        self.assertIn('<script src="../assets/vendor/qrcode.js"></script>', self.read("prezentare/index.html"))
        self.assertIn('<script src="../assets/qr.js"></script>', self.read("prezentare/index.html"))

    def test_local_links(self):
        for file in self.build.pages:
            for href in Scan(self.read(file)).links:
                resolved = urljoin(self.build.url(file), href)
                if not resolved.startswith(self.build.base):
                    continue
                path = unquote(urlsplit(resolved).path.removeprefix(urlsplit(self.build.base).path))
                target = self.output / path
                if target.is_dir():
                    target /= "index.html"
                with self.subTest(file=file, href=href):
                    self.assertTrue(target.is_file(), f"Missing internal link: {target}")

    def test_ai_manifest(self):
        llms = self.read("llms.txt")
        full = self.read("llms-full.txt")
        self.assertIn(self.build.base, llms)
        self.assertIn("Ce pregătim înainte de seminar", full)
        # Literal Markdown examples are part of the teaching material, not
        # actual speaker notes. Check only content outside fenced code blocks.
        fenced = False
        for line in full.splitlines():
            if line.lstrip().startswith(discovery.FENCE):
                fenced = not fenced
                continue
            if not fenced:
                self.assertNotIn("<!-- notes", line)
        self.assertIn("<!-- notes\nÎntrebați participanții ce ar schimba în exemplu.\n-->", full)
        self.assertNotIn("Bună dimineața! Eu lucrez în domeniul dezvoltării software", full)
        self.assertNotIn("/preview/", llms)
        self.assertNotIn("AGENTS.md", llms)

    def test_clean_markdown_distinguishes_notes_from_examples(self):
        fence = discovery.FENCE
        example = "<!-- notes\nExample for learners.\n-->"
        real_notes = "<!-- notes\nFacilitator-only note.\n-->"
        source = "\n".join(["# Slide", "", "Visible content.", "", real_notes,
                            "", fence + "markdown", example, fence, "",
                            "<!-- section: Demo; layout: cards -->", "More content."])
        cleaned = discovery.clean_markdown(source)
        self.assertNotIn("Facilitator-only note.", cleaned)
        self.assertNotIn("<!-- section:", cleaned)
        self.assertIn(f"{fence}markdown\n{example}\n{fence}", cleaned)
        self.assertIn("Visible content.", cleaned)
        self.assertIn("More content.", cleaned)

    def test_safe_render(self):
        rendered = self.build.markdown(
            '# Test\n\n<script>alert(1)</script>\n\n[x](javascript:alert)\n\n'
            '<!-- notes\nsecret comment\n-->\n\n' + discovery.FENCE + '\n<!-- literal -->\n' + discovery.FENCE,
            "docs/seminar/ghid.md", "seminar/index.html")
        self.assertNotIn("<script>", rendered)
        self.assertNotIn('href="javascript:', rendered)
        self.assertNotIn("secret comment", rendered)
        self.assertIn("&lt;!-- literal --&gt;", rendered)

    def test_fork_opt_in(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "site"
            shutil.copytree(discovery.ROOT / "docs", out)
            builder = discovery.Build(out, "teacher/course", "stable")
            builder.run()
            self.assertEqual(builder.base, "https://teacher.github.io/course/")
            self.assertFalse((out / "sitemap.xml").exists())
            self.assertFalse((out / "llms.txt").exists())
            scan = Scan((out / "index.html").read_text(encoding="utf-8"))
            self.assertEqual(scan.canonicals, [builder.base])
            self.assertIn("noindex", scan.robots[0])
            self.assertFalse(scan.schemas)

    def test_preview_remains_unrendered(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "preview"
            shutil.copytree(discovery.ROOT / "docs", out)
            with patch.object(pages_preview, "REPO", self.repository):
                pages_preview.annotate_site(out, 42, "a" * 40)
            source = (out / "prezentare/index.html").read_text(encoding="utf-8")
            self.assertIn("noindex, nofollow", source)
            self.assertNotIn("CDA_EMBEDDED_MARKDOWN", source)
            self.assertFalse((out / "materiale").exists())


if __name__ == "__main__":
    unittest.main()
