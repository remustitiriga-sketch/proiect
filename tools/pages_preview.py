#!/usr/bin/env python3
"""Aggregate GitHub Pages production and safe Markdown/raster-image PR previews.

Only the trusted default branch is checked out/executed. PR files are data, fetched through GitHub's
contents and Git object APIs at an immutable SHA. Never publish PR HTML, JS, CSS or SVG.
"""
import argparse
import base64
from functools import lru_cache
import html
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import struct
import zlib
import urllib.parse
import urllib.error
import urllib.request

if __package__:
    from . import discovery
else:
    import discovery

ROOT = Path(__file__).resolve().parents[1]
# Only these existing Markdown documents are rendered by the trusted site.
PREVIEW_FILES = (
    "docs/prezentare/slide-uri.md",
    "docs/prezentare/seminar-exemplu.md",
    "docs/seminar/ghid.md",
)
# A single additional, fixed Markdown source for the bibliography page.
PREVIEW_RESOURCE_FILES = {
    "05-resurse/bibliografie.md": "bibliografie/bibliografie.json",
}
MARKER = "<!-- cda-pages-preview -->"
MAX_BYTES = 500_000
ASSET_PREFIX = "docs/assets/"
RASTER_SUFFIXES = {".png", ".jpg", ".jpeg", ".webp", ".gif"}
SAFE_ASSET_COMPONENT = re.compile(r"[A-Za-z0-9][A-Za-z0-9_.-]{0,127}")
MAX_IMAGE_BYTES = 2_000_000
MAX_PREVIEW_IMAGE_BYTES = 20_000_000
MAX_PREVIEW_IMAGES = 100
SHA = re.compile(r"[a-f0-9]{40}")
REPO = os.environ.get("GITHUB_REPOSITORY", "")
DEFAULT_BRANCH = os.environ.get("DEFAULT_BRANCH", "main")
API_URL = os.environ.get("GITHUB_API_URL", "https://api.github.com")
SERVER_URL = os.environ.get("GITHUB_SERVER_URL", "https://github.com")


def repository_context():
    if not re.fullmatch(r"[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+", REPO):
        raise ValueError("GITHUB_REPOSITORY must identify owner/repository")
    return urllib.parse.quote(DEFAULT_BRANCH, safe="")


def api(path, method="GET", payload=None):
    request = urllib.request.Request(
        API_URL + path,
        data=None if payload is None else json.dumps(payload).encode(),
        headers={
            "Authorization": "Bearer " + os.environ["GH_TOKEN"],
            "Accept": "application/vnd.github+json",
            "X-GitHub-Api-Version": "2022-11-28",
            "Content-Type": "application/json",
            "User-Agent": "cda-pages-preview",
        },
        method=method,
    )
    with urllib.request.urlopen(request, timeout=30) as response:
        return json.load(response)


def pages(path):
    page = 1
    while True:
        batch = api(path + ("&" if "?" in path else "?") + f"per_page=100&page={page}")
        yield from batch
        if len(batch) < 100:
            return
        page += 1


def open_prs():
    return list(pages(f"/repos/{REPO}/pulls?state=open&base={repository_context()}"))


def internal_pr(pr):
    return (
        (pr.get("head", {}).get("repo") or {}).get("full_name", "").lower() == REPO.lower()
        and pr.get("base", {}).get("ref") == DEFAULT_BRANCH
    )


@lru_cache(maxsize=256)
def has_write_access(login):
    # Metadata: read is implicit for GITHUB_TOKEN. Association is not a role.
    if not login or not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9-]*", login):
        return False
    try:
        result = api(f"/repos/{REPO}/collaborators/{urllib.parse.quote(login, safe='')}/permission")
    except urllib.error.HTTPError as error:
        if error.code in (403, 404):
            return False
        raise
    # The endpoint's legacy permission value maps maintain to write.
    return result.get("permission") in {"write", "maintain", "admin"}


def authorized_event(event_name, event, actor, triggering_actor):
    if event_name in {"push", "workflow_dispatch"}:
        # The job-level guard accepts only the default branch. GitHub itself
        # requires write access for a push or manual dispatch in this repository.
        return True
    if event_name != "pull_request_target":
        return False
    pr = event.get("pull_request") or {}
    sender = (event.get("sender") or {}).get("login")
    if not internal_pr(pr):
        return False
    # On a re-run, require the original actor AND the user requesting the re-run.
    return all(has_write_access(login) for login in (sender, actor, triggering_actor))


def authorize():
    repository_context()
    with open(os.environ["GITHUB_EVENT_PATH"], encoding="utf-8") as file:
        event = json.load(file)
    actor = os.environ.get("GITHUB_ACTOR", "")
    allowed = authorized_event(
        os.environ.get("GITHUB_EVENT_NAME"), event, actor,
        os.environ.get("GITHUB_TRIGGERING_ACTOR", actor),
    )
    with open(os.environ["GITHUB_OUTPUT"], "a", encoding="utf-8") as out:
        print("authorized=" + str(allowed).lower(), file=out)
    if not allowed:
        print("Pages publication skipped: event not authorized.")


def eligible(pr):
    return (
        internal_pr(pr)
        and not pr.get("draft")
        and bool(SHA.fullmatch(pr.get("head", {}).get("sha") or ""))
        and has_write_access((pr.get("user") or {}).get("login"))
    )


def fetch_markdown(path, sha):
    # No checkout, build, imports, archive extraction, or execution from the PR.
    item = api(f"/repos/{REPO}/contents/{path}?ref={sha}")
    if item.get("type") != "file" or item.get("encoding") != "base64":
        raise ValueError(f"Not a regular Markdown file: {path}")
    if item.get("size", MAX_BYTES + 1) > MAX_BYTES:
        raise ValueError(f"Markdown file exceeds limit: {path}")
    data = base64.b64decode(item["content"])
    if len(data) > MAX_BYTES:
        raise ValueError(f"Markdown file exceeds limit: {path}")
    text = data.decode("utf-8")
    if "\x00" in text:
        raise ValueError("Binary content in Markdown")
    return text


def raster_path(path):
    """Return a strictly scoped relative raster path; never accept active content."""
    if not isinstance(path, str) or not path.startswith(ASSET_PREFIX):
        return None
    relative = path[len(ASSET_PREFIX):]
    if Path(relative).suffix.lower() not in RASTER_SUFFIXES:
        return None
    parts = relative.split("/")
    if len(relative) > 240 or not all(SAFE_ASSET_COMPONENT.fullmatch(p) for p in parts):
        raise ValueError("Unsafe raster asset path")
    return Path(*parts)


def blob_id(data):
    # Git object identity, not a cryptographic signature.
    return hashlib.sha1(b"blob " + str(len(data)).encode("ascii") + b"\x00" + data,
                        usedforsecurity=False).hexdigest()


def validate_png(data):
    """Check PNG chunk boundaries, CRCs, dimensions and final IEND; do not decode."""
    if not data.startswith(b"\x89PNG\r\n\x1a\n"):
        return False
    offset = 8
    ihdr = False
    idat = False
    while offset + 12 <= len(data):
        size, kind = struct.unpack_from(">I4s", data, offset)
        end = offset + 12 + size
        if end > len(data):
            return False
        body = data[offset + 8:end - 4]
        if zlib.crc32(kind + body) != struct.unpack_from(">I", data, end - 4)[0]:
            return False
        if not ihdr:
            if kind != b"IHDR" or size != 13:
                return False
            width, height = struct.unpack_from(">II", body)
            if not (0 < width <= 16384 and 0 < height <= 16384 and width * height <= 64_000_000):
                return False
            ihdr = True
        elif kind == b"IHDR":
            return False
        if kind == b"IDAT":
            idat = True
        if kind == b"IEND":
            return size == 0 and idat and end == len(data)
        offset = end
    return False


def validate_raster(path, data):
    """Container/signature checks, not a full decoder or malware scanner."""
    suffix = path.suffix.lower()
    if suffix == ".png":
        valid = validate_png(data)
    elif suffix in {".jpg", ".jpeg"}:
        valid = len(data) >= 4 and data.startswith(b"\xff\xd8\xff") and data.endswith(b"\xff\xd9")
    elif suffix == ".webp":
        valid = (len(data) >= 20 and data[:4] == b"RIFF" and data[8:12] == b"WEBP"
                 and int.from_bytes(data[4:8], "little") == len(data) - 8
                 and data[12:16] in {b"VP8 ", b"VP8L", b"VP8X"}
                 and 20 + int.from_bytes(data[16:20], "little") <= len(data))
    elif suffix == ".gif":
        valid = (len(data) >= 14 and data[:6] in {b"GIF87a", b"GIF89a"}
                 and data[6:8] != b"\x00\x00" and data[8:10] != b"\x00\x00"
                 and data.endswith(b"\x3b"))
    else:
        valid = False
    if not valid:
        raise ValueError("Invalid raster image: " + path.as_posix())


def raster_manifest(sha):
    """Read immutable Git tree metadata; mode checks reject symlinks and submodules."""
    if not SHA.fullmatch(sha):
        raise ValueError("Invalid PR SHA")
    commit = api(f"/repos/{REPO}/git/commits/{sha}")
    tree_sha = (commit.get("tree") or {}).get("sha", "")
    if not SHA.fullmatch(tree_sha):
        raise ValueError("Invalid PR tree SHA")
    tree = api(f"/repos/{REPO}/git/trees/{tree_sha}?recursive=1")
    if tree.get("truncated") or not isinstance(tree.get("tree"), list):
        raise ValueError("Incomplete PR tree")
    images = {}
    for entry in tree["tree"]:
        path = raster_path(entry.get("path"))
        if path is None:
            continue
        if (entry.get("type") != "blob" or entry.get("mode") != "100644"
                or not SHA.fullmatch(entry.get("sha") or "")
                or type(entry.get("size")) is not int
                or not 0 < entry["size"] <= MAX_IMAGE_BYTES):
            raise ValueError("Not a permitted regular raster asset: " + path.as_posix())
        if path in images:
            raise ValueError("Duplicate raster asset path")
        images[path] = entry
        if len(images) > MAX_PREVIEW_IMAGES:
            raise ValueError("Too many raster assets in PR")
    return images


def fetch_raster(path, entry):
    # Fetch by blob SHA from the tree, not a mutable ref or an arbitrary URL.
    sha = entry["sha"]
    item = api(f"/repos/{REPO}/git/blobs/{sha}")
    if item.get("encoding") != "base64" or item.get("size") != entry["size"]:
        raise ValueError("Unexpected raster blob metadata")
    data = base64.b64decode("".join(item["content"].split()), validate=True)
    if len(data) != entry["size"] or len(data) > MAX_IMAGE_BYTES or blob_id(data) != sha:
        raise ValueError("Raster blob size or identity mismatch")
    validate_raster(path, data)
    return data


def sync_preview_assets(target, sha):
    """Overlay only raster assets on the trusted preview; production is untouched."""
    manifest = raster_manifest(sha)
    root = target / "assets"
    root.mkdir(exist_ok=True)
    # A missing raster in the PR snapshot means deletion, but never delete
    # trusted CSS, JavaScript, SVG or other non-raster files.
    for existing in root.rglob("*"):
        if not existing.is_file() or existing.is_symlink():
            continue
        relative = raster_path(ASSET_PREFIX + existing.relative_to(root).as_posix())
        if relative is not None and relative not in manifest:
            existing.unlink()
    changed_bytes = 0
    for relative, entry in sorted(manifest.items()):
        destination = root / relative
        if not destination.resolve().is_relative_to(root.resolve()) or destination.is_symlink():
            raise ValueError("Raster destination escapes preview assets")
        # Identical approved assets need no extra blob API calls.
        if (destination.is_file() and destination.stat().st_size == entry["size"]
                and blob_id(destination.read_bytes()) == entry["sha"]):
            continue
        changed_bytes += entry["size"]
        if changed_bytes > MAX_PREVIEW_IMAGE_BYTES:
            raise ValueError("Raster overlay exceeds per-preview byte limit")
        data = fetch_raster(relative, entry)
        destination.parent.mkdir(parents=True, exist_ok=True)
        destination.write_bytes(data)


def copy_production(destination):
    shutil.copytree(ROOT / "docs", destination)
    if (destination / "preview").exists():
        raise ValueError("docs/preview is reserved for generated PR previews")


def annotate_site(destination, number=None, sha=None):
    for path in destination.rglob("*.html"):
        source = path.read_text(encoding="utf-8")
        metadata = (
            f'<meta name="cda-repository" content="{html.escape(SERVER_URL + "/" + REPO, quote=True)}">'
            f'<meta name="cda-default-branch" content="{html.escape(DEFAULT_BRANCH, quote=True)}">'
        )
        if number is not None:
            metadata += (
                '<meta name="robots" content="noindex, nofollow, noarchive">'
                f'<meta name="cda-preview-ref" content="{sha}">'
                f'<meta name="cda-preview-number" content="{number}">'
            )
        source, count = re.subn(r"</head>", metadata + "</head>", source, count=1, flags=re.I)
        if count != 1:
            raise ValueError(f"Missing head: {path}")
        if number is not None:
            source = re.sub(r"<title>", f"<title>[Preview PR #{number}] ", source, count=1, flags=re.I)
        path.write_text(source, encoding="utf-8")


def build(output):
    if output.exists():
        raise ValueError("Output must not exist")
    repository_context()
    copy_production(output)
    discovery.render_production(output, REPO, DEFAULT_BRANCH, root=ROOT, server=SERVER_URL)
    annotate_site(output)
    manifest = []
    preview_root = output / "preview"
    preview_root.mkdir()
    for pr in open_prs():
        # Never publish or comment on an external contribution.
        if not internal_pr(pr):
            continue
        number = int(pr["number"])
        sha = pr["head"]["sha"]
        entry = {"number": number, "sha": sha, "status": "skipped"}
        manifest.append(entry)
        if not eligible(pr):
            continue
        target = preview_root / f"pr-{number}"
        try:
            # Copy trusted site code, overlay only validated raster data, then
            # JSON-encode proposed Markdown for the safe DOM renderer.
            shutil.copytree(ROOT / "docs", target)
            sync_preview_assets(target, sha)
            for path in PREVIEW_FILES:
                text = fetch_markdown(path, sha)
                destination = target / path.removeprefix("docs/")
                destination.unlink()
                destination.with_suffix(".json").write_text(
                    json.dumps(text, ensure_ascii=True), encoding="utf-8"
                )
            for source, relative in PREVIEW_RESOURCE_FILES.items():
                destination = target / relative
                # Only approved page shells from the default branch can host this data.
                if (destination.parent / "index.html").is_file():
                    destination.write_text(
                        json.dumps(fetch_markdown(source, sha), ensure_ascii=True), encoding="utf-8"
                    )
            annotate_site(target, number, sha)
            entry["status"] = "published"
        except (ValueError, OSError, urllib.error.HTTPError) as error:
            shutil.rmtree(target, ignore_errors=True)
            entry["status"] = "unavailable"
            print(f"Preview PR #{number} unavailable: {type(error).__name__}")
    # Rebuilding from scratch automatically removes closed PR directories.
    with open(os.environ["GITHUB_OUTPUT"], "a", encoding="utf-8") as out:
        print("manifest=" + json.dumps(manifest, separators=(",", ":")), file=out)
    print(f"Prepared {sum(e['status'] == 'published' for e in manifest)} previews")


def upsert_comment(number, body, create=True):
    path = f"/repos/{REPO}/issues/{number}/comments"
    existing = next(
        (c for c in pages(path)
         if c["user"]["login"] == "github-actions[bot]" and MARKER in c["body"]),
        None,
    )
    if existing:
        if existing["body"] != body:
            api(f"/repos/{REPO}/issues/comments/{existing['id']}", "PATCH", {"body": body})
    elif create:
        api(path, "POST", {"body": body})


def notify():
    base = os.environ["PAGES_URL"].rstrip("/")
    manifest = json.loads(os.environ["PREVIEW_MANIFEST"])
    for entry in manifest:
        number = entry["number"]
        pr = api(f"/repos/{REPO}/pulls/{number}")
        if pr["state"] != "open" or pr["head"]["sha"] != entry["sha"]:
            continue  # Another event will rebuild from the latest state.
        if entry["status"] == "published":
            url = f"{base}/preview/pr-{number}/"
            body = (
                f"{MARKER}\n### Previzualizare disponibilă\n\n"
                f"- [Site-ul atelierului]({url})\n"
                f"- [Prezentarea]({url}prezentare/)\n"
                f"- [Prezentarea demonstrativă]({url}prezentare/seminar-exemplu.html)\n"
                f"- [Ghidul de seminar]({url}seminar/)\n"
                f"- [Bibliografie și resurse]({url}bibliografie/)\n\n"
                f"Versiune PR: `{entry['sha'][:12]}`. "
                "Sunt previzualizate textele Markdown și imaginile raster validate, cu interfața aprobată din ramura implicită. "
                "Pagina este publică și va fi eliminată la închiderea PR-ului."
            )
        else:
            body = (
                f"{MARKER}\n### Previzualizare indisponibilă\n\n"
                "Previzualizarea este disponibilă pentru PR-uri fără statut de draft, "
                "din ramurile aceluiași repository, deschise de persoane cu drept de scriere, cu surse Markdown și imagini raster valide. "
                "Verificați jurnalul workflow-ului dacă PR-ul îndeplinește condițiile."
            )
        if not internal_pr(pr):
            continue
        upsert_comment(number, body, create=has_write_access((pr.get("user") or {}).get("login")))
    # Reconcile old comments too, including closed events coalesced by concurrency.
    for pr in pages(f"/repos/{REPO}/pulls?state=closed&base={repository_context()}"):
        if not internal_pr(pr):
            continue
        upsert_comment(
            pr["number"],
            MARKER + "\n### Previzualizare retrasă\n\nPR-ul a fost închis. "
            f"[Versiunea oficială]({base}/) rămâne disponibilă.",
            create=False,
        )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=["authorize", "build", "notify"])
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    if args.command == "build":
        if args.output is None:
            parser.error("--output is required for build")
        build(args.output)
    elif args.command == "authorize":
        authorize()
    else:
        notify()
