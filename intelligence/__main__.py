"""Starter: enumerate Markdown blobs from one immutable Git revision."""
import argparse
import json
from pathlib import Path, PurePosixPath
import subprocess


def git(repo, *args):
    return subprocess.check_output(["git", "-C", str(repo), *args])


def inventory(repo, posts_root, ref="HEAD"):
    root = PurePosixPath(posts_root)
    if root.is_absolute() or ".." in root.parts or not root.parts:
        raise ValueError("posts root must be a nonempty relative path")
    sha = git(repo, "rev-parse", "--verify", "--end-of-options",
              ref + "^{commit}").decode("ascii").strip()
    # The literal pathspec avoids wildcard interpretation of operator input.
    raw = git(repo, "ls-tree", "-r", "-z", sha, "--",
              ":(literal)" + root.as_posix())
    articles, excluded = [], []
    for entry in raw.split(b"\0"):
        if not entry:
            continue
        meta, path_bytes = entry.split(b"\t", 1)
        mode, kind, oid = meta.decode("ascii").split()
        path = path_bytes.decode("utf-8", errors="strict")
        if not path.lower().endswith(".md"):
            continue
        item = {"path": path, "blob_sha": oid}
        if kind == "blob" and mode in {"100644", "100755"}:
            articles.append(item)
        else:
            excluded.append({**item, "reason": "not a regular file"})
    return {"schema_version": 1, "source_sha": sha,
            "tracked_markdown_entries": len(articles) + len(excluded),
            "inventoried": len(articles), "excluded": excluded,
            "articles": articles, "content_scanned": False}


def main():
    parser = argparse.ArgumentParser()
    sub = parser.add_subparsers(dest="command", required=True)
    p = sub.add_parser("inventory")
    p.add_argument("--repo", type=Path, required=True)
    p.add_argument("--posts-root", default="source/content/_posts")
    p.add_argument("--ref", default="HEAD")
    args = parser.parse_args()
    try:
        result = inventory(args.repo, args.posts_root, args.ref)
    except (ValueError, OSError, subprocess.CalledProcessError) as exc:
        parser.exit(1, f"Inventory failed: {exc}\n")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
