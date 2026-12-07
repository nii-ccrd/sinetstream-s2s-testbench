"""Reproducible Sport archives shared by the S4S publication and S2S adoption builds."""
import hashlib
import io
import json
import re
import stat
import subprocess
import zipfile
from pathlib import Path, PurePosixPath

LIMIT = 64 * 1024 * 1024
ID = r"[a-z0-9]+(?:[-_][a-z0-9]+)*"
REPO = r"[A-Za-z0-9][A-Za-z0-9-]*/[A-Za-z0-9][A-Za-z0-9._-]*"
SHA = r"[0-9a-f]{64}"


def check(ok, message):
    if not ok:
        raise ValueError(message)


def digest(data):
    return hashlib.sha256(data).hexdigest()


def document(value):
    return (json.dumps(value, indent=2, sort_keys=True, ensure_ascii=False) + "\n").encode()


def path_name(name):
    check(isinstance(name, str) and len(name) < 512 and all(
        re.fullmatch(r"[A-Za-z0-9_-][A-Za-z0-9._-]*", part) for part in name.split("/")
    ), f"invalid archive path: {name}")
    return PurePosixPath(name)


def source(value):
    for key, pattern in (("sport", ID), ("repository", REPO), ("version", r"[0-9]+\.[0-9]+\.[0-9]+"),
                         ("commit", r"[a-f0-9]{40}")):
        check(re.fullmatch(pattern, value[key]), f"invalid {key}")
    return {k: value[k] for k in ("sport", "repository", "version", "commit")}


def write_zip(files):
    out = io.BytesIO()
    with zipfile.ZipFile(out, "w") as archive:
        for name in sorted(files):
            path_name(name)
            entry = zipfile.ZipInfo(name)
            entry.create_system = 3
            entry.external_attr = 0o100644 << 16
            archive.writestr(entry, files[name])
    check(out.tell() <= LIMIT, "archive exceeds 64 MiB")
    return out.getvalue()


def read_zip(raw):
    check(len(raw) <= LIMIT, "archive exceeds 64 MiB")
    with zipfile.ZipFile(io.BytesIO(raw)) as archive:
        entries = archive.infolist()
        check(len(entries) <= 5000 and sum(e.file_size for e in entries) <= LIMIT, "archive limits exceeded")
        files = {}
        for entry in entries:
            path_name(entry.filename)
            check(entry.filename not in files and stat.S_ISREG(entry.external_attr >> 16), "duplicate or non-file entry")
            files[entry.filename] = archive.read(entry)
    return files


def check_lock(row):
    source(row)
    profiles = row["profiles"]
    check(profiles and len(set(profiles)) == len(profiles) and all(
        re.fullmatch(re.escape(row["sport"]) + "/" + ID + r"/v[1-9][0-9]*", p) for p in profiles
    ), "invalid or duplicate profile selection")


def asset(cache, row, key):
    sha = row[key]
    check(re.fullmatch(SHA, sha), "invalid archive digest")
    file = cache / (sha + ".zip")
    check(file.is_file(), f"missing verified {key} for {row['repository']} {row['version']}: {file}")
    raw = file.read_bytes()
    check(digest(raw) == sha, f"{key} SHA-256 mismatch")
    files = read_zip(raw)
    meta = json.loads(files.pop("provenance.json"))
    check(source(meta) == source(row), f"{key} source mismatch")
    return meta, files


def sport_files(root, repository, version):
    def git(*args):
        return subprocess.check_output(["git", "-C", str(root), *args])
    manifest = json.loads(git("show", "HEAD:sport.json"))
    check(manifest["version"] == version, "tag and manifest versions differ")
    info = source(dict(sport=manifest["sport"], repository=repository, version=version,
                       commit=git("rev-parse", "HEAD").decode().strip()))
    files = {}
    for record in git("ls-tree", "-rz", "HEAD").split(b"\0"):
        if not record:
            continue
        attr, name = record.split(b"\t", 1)
        name = name.decode()
        if name != "sport.json" and name.split("/")[0] not in {"s4s","s2s","docs","tests","publisher"}:
            continue
        path_name(name)
        check(attr.split()[0] in (b"100644", b"100755"), "package must contain ordinary files")
        files[name] = git("show", "HEAD:" + name)
    for required in ("s4s/sport.json","docs/s4s/index.md","docs/s2s/index.md"):
        check(required in files, "missing " + required)
    check(any(p.startswith("tests/") for p in files), "a test fixture is required")
    check_lock({**info, "profiles": manifest["profiles"]})
    check(sorted(manifest["profiles"]) == sorted(info["sport"]+"/"+p[4:-13] for p in files if p.startswith("s4s/") and p.endswith("/profile.json")), "declared and packaged profiles differ")
    return write_zip({**files, "provenance.json": document(info)})


def locks(file):
    rows = json.loads(file.read_text())["sports"]
    for row in rows:
        check_lock(row)
    check(len({r["sport"] for r in rows}) == len(rows), "multiple versions of one Sport")
    return rows

