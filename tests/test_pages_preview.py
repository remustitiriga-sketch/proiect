"""Offline unit tests for authorization; no network, no real token."""
import base64
import json
import os
from pathlib import Path
import struct
import tempfile
import unittest
import zlib
from unittest.mock import patch
import urllib.error
from tools import pages_preview as preview


def pr(repo="example/materiale", branch="main", login="profesor", draft=False):
    return {
        "head": {"repo": {"full_name": repo}, "sha": "a" * 40},
        "base": {"ref": branch},
        "user": {"login": login},
        "draft": draft,
    }


class AuthorizationTests(unittest.TestCase):
    def setUp(self):
        self.repo = patch.object(preview, "REPO", "example/materiale")
        self.branch = patch.object(preview, "DEFAULT_BRANCH", "main")
        self.repo.start()
        self.branch.start()
        self.addCleanup(self.repo.stop)
        self.addCleanup(self.branch.stop)
        preview.has_write_access.cache_clear()
        self.addCleanup(preview.has_write_access.cache_clear)

    def test_external_pr_never_checks_permission(self):
        with patch.object(preview, "api") as api:
            external = pr(repo="visitor/materiale")
            self.assertFalse(preview.eligible(external))
            self.assertFalse(preview.authorized_event(
                "pull_request_target", {"pull_request": external, "sender": {"login": "visitor"}},
                "visitor", "visitor",
            ))
            api.assert_not_called()

    def test_internal_author_roles(self):
        for role, expected in (("read", False), ("triage", False), ("none", False),
                               ("write", True), ("maintain", True), ("admin", True)):
            with self.subTest(role=role), patch.object(preview, "api", return_value={"permission": role}):
                preview.has_write_access.cache_clear()
                self.assertEqual(preview.eligible(pr()), expected)

    def test_permission_lookup_denied(self):
        with patch.object(preview, "api", side_effect=urllib.error.HTTPError(
            "https://api.github.com", 403, "Forbidden", {}, None,
        )):
            self.assertFalse(preview.eligible(pr()))

    def test_draft_wrong_branch_deleted_fork(self):
        deleted = pr()
        deleted["head"]["repo"] = None
        with patch.object(preview, "api") as api:
            for candidate in (pr(draft=True), pr(branch="other"), deleted):
                self.assertFalse(preview.eligible(candidate))
            api.assert_not_called()

    def test_actor_and_rerun_permissions(self):
        event = {"pull_request": pr(), "sender": {"login": "profesor"}}
        with patch.object(preview, "has_write_access", side_effect=lambda login: login == "profesor"):
            self.assertTrue(preview.authorized_event("pull_request_target", event, "profesor", "profesor"))
            self.assertFalse(preview.authorized_event("pull_request_target", event, "profesor", "visitor"))
            self.assertFalse(preview.authorized_event("pull_request_target", event, "visitor", "profesor"))
            self.assertFalse(preview.authorized_event("pull_request_target", {}, "profesor", "profesor"))
            self.assertTrue(preview.authorized_event("push", {}, "profesor", "profesor"))

    def test_template_and_default_branch_are_dynamic(self):
        with patch.object(preview, "REPO", "teacher/my-course"), \
             patch.object(preview, "DEFAULT_BRANCH", "stable"), \
             patch.object(preview, "api", return_value={"permission": "write"}):
            self.assertTrue(preview.eligible(pr(repo="teacher/my-course", branch="stable")))


def png(pixel):
    """Construct a tiny real PNG with valid chunk CRCs."""
    def chunk(kind, body):
        return struct.pack(">I", len(body)) + kind + body + struct.pack(">I", zlib.crc32(kind + body))
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", 1, 1, 8, 2, 0, 0, 0))
            + chunk(b"IDAT", zlib.compress(b"\x00" + pixel)) + chunk(b"IEND", b""))


def asset(path, data, mode="100644", kind="blob"):
    return {"path": "docs/assets/" + path, "type": kind, "mode": mode,
            "sha": preview.blob_id(data), "size": len(data)}


class RasterPreviewTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.target = Path(self.temp.name) / "preview"
        self.root = self.target / "assets"
        self.root.mkdir(parents=True)
        self.red = png(b"\xff\x00\x00")
        self.blue = png(b"\x00\x00\xff")
        self.sha = "a" * 40
        self.tree_sha = "b" * 40

    def fake_api(self, entries, blobs, truncated=False):
        def api(path):
            if "/git/commits/" in path:
                self.assertTrue(path.endswith(self.sha))
                return {"tree": {"sha": self.tree_sha}}
            if "/git/trees/" in path:
                self.assertTrue(path.endswith(self.tree_sha + "?recursive=1"))
                return {"tree": entries, "truncated": truncated}
            if "/git/blobs/" in path:
                sha = path.rsplit("/", 1)[-1]
                data = blobs[sha]
                return {"encoding": "base64", "size": len(data),
                        "content": base64.encodebytes(data).decode("ascii")}
            self.fail("Unexpected API request: " + path)
        return api

    def test_add_update_delete_and_preserve_trusted_code(self):
        (self.root / "replace.png").write_bytes(self.red)
        (self.root / "remove.png").write_bytes(self.red)
        (self.root / "unchanged.png").write_bytes(self.red)
        (self.root / "site.js").write_text("trusted", encoding="utf-8")
        (self.root / "base.css").write_text("trusted", encoding="utf-8")
        (self.root / "logo.svg").write_text("trusted", encoding="utf-8")
        production = Path(self.temp.name) / "production.png"
        production.write_bytes(self.red)
        entries = [
            asset("replace.png", self.blue), asset("new/photo.png", self.blue),
            asset("unchanged.png", self.red),
            asset("site.js", b"untrusted"), asset("base.css", b"untrusted"),
            asset("logo.svg", b"untrusted"), asset("malicious.html", b"<script>"),
        ]
        # Unchanged image is never fetched; it is absent from the fake blob map.
        with patch.object(preview, "api", side_effect=self.fake_api(
                entries, {preview.blob_id(self.blue): self.blue})) as api:
            preview.sync_preview_assets(self.target, self.sha)
            self.assertEqual(sum("/git/blobs/" in call.args[0] for call in api.call_args_list), 2)
        self.assertEqual((self.root / "replace.png").read_bytes(), self.blue)
        self.assertEqual((self.root / "new/photo.png").read_bytes(), self.blue)
        self.assertEqual((self.root / "unchanged.png").read_bytes(), self.red)
        self.assertFalse((self.root / "remove.png").exists())
        self.assertFalse((self.root / "malicious.html").exists())
        for name in ("site.js", "base.css", "logo.svg"):
            self.assertEqual((self.root / name).read_text(encoding="utf-8"), "trusted")
        self.assertEqual(production.read_bytes(), self.red)

    def test_path_scope_and_traversal(self):
        self.assertIsNone(preview.raster_path("docs/seminar/image.png"))
        for path in ("site.js", "x.svg", "page.html", "image.png.html", "style.css"):
            self.assertIsNone(preview.raster_path("docs/assets/" + path))
        for path in ("../escape.png", "/escape.png", "a/../../escape.png",
                     "a//b.png", ".hidden.png", "a\\escape.png"):
            with self.subTest(path=path), self.assertRaises(ValueError):
                preview.raster_path("docs/assets/" + path)

    def test_reject_symlink_executable_and_truncated_tree(self):
        for mode, kind in (("120000", "blob"), ("100755", "blob"), ("160000", "commit")):
            with self.subTest(mode=mode), patch.object(preview, "api", side_effect=self.fake_api(
                    [asset("image.png", self.red, mode, kind)], {})):
                with self.assertRaises(ValueError):
                    preview.raster_manifest(self.sha)
        with patch.object(preview, "api", side_effect=self.fake_api([], {}, truncated=True)):
            with self.assertRaises(ValueError):
                preview.raster_manifest(self.sha)

    def test_invalid_images_and_blob_identity(self):
        for content in (b"<html><script>bad</script>", self.red[:-1], self.red + b"extra",
                        self.red[:45] + b"!" + self.red[46:]):
            with self.subTest(content=content), self.assertRaises(ValueError):
                preview.validate_raster(Path("image.png"), content)
        preview.validate_raster(Path("image.png"), self.red)
        entry = asset("image.png", self.red)
        with patch.object(preview, "api", return_value={"encoding": "base64",
                "size": len(self.red), "content": base64.b64encode(self.blue).decode()}):
            with self.assertRaises(ValueError):
                preview.fetch_raster(Path("image.png"), entry)

    def test_other_raster_signatures(self):
        # Minimal container fixtures; signature tests do not claim full image decoding.
        jpeg = b"\xff\xd8\xff\xe0\x00\x02\xff\xd9"
        gif = b"GIF89a\x01\x00\x01\x00\x00\x00\x00\x3b"
        webp = b"RIFF" + (12).to_bytes(4, "little") + b"WEBPVP8 " + b"\x00" * 4
        for path, content in (("a.jpeg", jpeg), ("b.jpg", jpeg), ("a.gif", gif), ("a.webp", webp)):
            with self.subTest(path=path):
                preview.validate_raster(Path(path), content)
                with self.assertRaises(ValueError):
                    preview.validate_raster(Path(path), b"<html>not an image")

    def test_size_and_count_limits(self):
        entries = [asset("image.png", self.red)]
        with patch.object(preview, "MAX_IMAGE_BYTES", len(self.red) - 1), \
                patch.object(preview, "api", side_effect=self.fake_api(entries, {})):
            with self.assertRaises(ValueError):
                preview.raster_manifest(self.sha)
        with patch.object(preview, "MAX_PREVIEW_IMAGES", 0), \
                patch.object(preview, "api", side_effect=self.fake_api(entries, {})):
            with self.assertRaises(ValueError):
                preview.raster_manifest(self.sha)
        with patch.object(preview, "MAX_PREVIEW_IMAGE_BYTES", len(self.red) - 1), \
                patch.object(preview, "api", side_effect=self.fake_api(entries, {})):
            with self.assertRaises(ValueError):
                preview.sync_preview_assets(self.target, self.sha)

    def test_bibliography_uses_pr_data_and_trusted_page_shell(self):
        source = Path(self.temp.name) / "repo"
        docs = source / "docs"
        (docs / "assets").mkdir(parents=True)
        for file in preview.PREVIEW_FILES:
            path = source / file
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text("# Original", encoding="utf-8")
        bibliography = docs / "bibliografie"
        bibliography.mkdir()
        (bibliography / "index.html").write_text("<html><head></head><body>Trusted</body></html>", encoding="utf-8")
        output = Path(self.temp.name) / "out-bibliography"
        envfile = Path(self.temp.name) / "output-bibliography"
        candidate = pr()
        candidate["number"] = 11
        def content(path, sha):
            self.assertEqual(sha, candidate["head"]["sha"])
            return "# Bibliografie PR" if path == "05-resurse/bibliografie.md" else "# Slide PR"
        with patch.object(preview, "ROOT", source), patch.object(preview, "REPO", "example/materiale"), \
                patch.object(preview, "DEFAULT_BRANCH", "main"), patch.object(preview, "open_prs", return_value=[candidate]), \
                patch.object(preview, "eligible", return_value=True), \
                patch.object(preview.discovery, "render_production"), patch.object(preview, "annotate_site"), \
                patch.object(preview, "sync_preview_assets"), patch.object(preview, "fetch_markdown", side_effect=content), \
                patch.dict(os.environ, {"GITHUB_OUTPUT": str(envfile)}):
            preview.build(output)
        target = output / "preview" / "pr-11" / "bibliografie"
        self.assertIn("Trusted", (target / "index.html").read_text(encoding="utf-8"))
        self.assertEqual(json.loads((target / "bibliografie.json").read_text(encoding="utf-8")), "# Bibliografie PR")
        self.assertFalse((output / "bibliografie" / "bibliografie.json").exists())

    def test_build_rejects_invalid_asset_without_publishing_partial_preview(self):
        source = Path(self.temp.name) / "repo"
        docs = source / "docs"
        (docs / "assets").mkdir(parents=True)
        (docs / "assets" / "production.png").write_bytes(self.red)
        for file in preview.PREVIEW_FILES:
            path = source / file
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text("# Original", encoding="utf-8")
        output = Path(self.temp.name) / "output"
        envfile = Path(self.temp.name) / "github-output"
        candidate = pr()
        candidate["number"] = 11
        with patch.object(preview, "ROOT", source), patch.object(preview, "REPO", "example/materiale"), \
                patch.object(preview, "DEFAULT_BRANCH", "main"), patch.object(preview, "open_prs", return_value=[candidate]), \
                patch.object(preview, "eligible", return_value=True), \
                patch.object(preview.discovery, "render_production"), patch.object(preview, "annotate_site"), \
                patch.object(preview, "sync_preview_assets", side_effect=ValueError("Invalid image")), \
                patch.dict(os.environ, {"GITHUB_OUTPUT": str(envfile)}):
            preview.build(output)
        self.assertFalse((output / "preview" / "pr-11").exists())
        self.assertEqual((output / "assets" / "production.png").read_bytes(), self.red)
        self.assertEqual(json.loads(envfile.read_text().split("=", 1)[1])[0]["status"], "unavailable")


if __name__ == "__main__":
    unittest.main()
