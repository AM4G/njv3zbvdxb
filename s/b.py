#!/usr/bin/env python3
from __future__ import annotations
import hashlib
import os
import re
import shutil
import subprocess
from pathlib import Path

M = 256 * 1024**2
N = 20000
P = re.compile(r"^AGE-SECRET-KEY(?:-PQ)?-1[0-9A-Z]+$")


class E(RuntimeError):
    pass


def a() -> str:
    return shutil.which("age") or "age"


def b() -> str:
    return shutil.which("age-keygen") or "age-keygen"


def c(p: Path) -> str:
    x = hashlib.sha256()
    with p.open("rb") as f:
        for q in iter(lambda: f.read(1024**2), b""):
            x.update(q)
    return x.hexdigest()


def d(p: Path, q: Path) -> None:
    if not q.is_file():
        raise E("1")
    e = ""
    for line in q.read_text(encoding="utf-8").splitlines():
        t = line.split()
        if t and re.fullmatch(r"[0-9a-fA-F]{64}", t[0]):
            e = t[0].lower()
            break
    if not e or c(p) != e:
        raise E("2")


def f(v: str, p: Path) -> Path:
    lines = [x.strip() for x in (v or "").splitlines()
             if x.strip() and not x.strip().startswith("#")]
    if not lines or not any(P.match(x) for x in lines):
        raise E("3")
    p.parent.mkdir(parents=True, exist_ok=True)
    fd = os.open(p, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
    try:
        os.write(fd, ("\n".join(lines) + "\n").encode("utf-8"))
    finally:
        os.close(fd)
    os.chmod(p, 0o600)
    return p


def g(p: Path) -> str:
    r = subprocess.run([b(), "-y", str(p)], text=True,
                       capture_output=True, timeout=60)
    v = r.stdout.strip()
    if r.returncode != 0 or not v.startswith("age1"):
        raise E("4")
    return v


def h(cmd: list[str], t: int = 1800) -> None:
    r = subprocess.run(cmd, text=True, capture_output=True, timeout=t)
    if r.returncode != 0:
        raise E("5")


def i(p: Path) -> None:
    r = subprocess.run(["tar", "--zstd", "-tf", str(p)], text=True,
                       capture_output=True, timeout=300)
    if r.returncode != 0:
        raise E("6")
    m = [x for x in r.stdout.splitlines() if x.strip()]
    if len(m) > N:
        raise E("7")
    for x in m:
        if x.startswith("/") or ".." in Path(x).parts:
            raise E("8")


def j(root: Path, dest: Path, key: Path) -> Path:
    src = root / "d"
    parts = sorted(p for p in src.glob("[0-9][0-9][0-9]") if p.is_file())
    if not parts:
        raise E("9")
    if parts != [src / f"{k:03d}" for k in range(len(parts))]:
        raise E("10")
    if sum(p.stat().st_size for p in parts) > M:
        raise E("11")
    dest.mkdir(parents=True, exist_ok=True)
    x = dest.parent / "8"
    y = dest.parent / "9"
    try:
        with x.open("wb") as out:
            for p in parts:
                with p.open("rb") as fh:
                    shutil.copyfileobj(fh, out, length=1024**2)
        if x.stat().st_size > M:
            raise E("11")
        d(x, src / "c")
        h([a(), "-d", "-i", str(key), "-o", str(y), str(x)])
        i(y)
        h(["tar", "--zstd", "-xf", str(y), "-C", str(dest),
           "--no-same-owner", "--no-same-permissions"])
    finally:
        y.unlink(missing_ok=True)
        x.unlink(missing_ok=True)
    return dest


def k(src: Path, key: Path, dest: Path) -> Path:
    dest.parent.mkdir(parents=True, exist_ok=True)
    h([a(), "-d", "-i", str(key), "-o", str(dest), str(src)])
    return dest


def l(src: Path, r: str, out: Path) -> Path:
    if not src.is_dir() or not any(src.iterdir()):
        raise E("12")
    out.parent.mkdir(parents=True, exist_ok=True)
    t = subprocess.Popen(["tar", "--zstd", "-cf", "-", "-C", str(src), "."],
                         stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)
    q = subprocess.Popen([a(), "-r", r, "-o", str(out)], stdin=t.stdout,
                         stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    assert t.stdout is not None
    t.stdout.close()
    qr = q.wait(timeout=3600)
    tr = t.wait(timeout=3600)
    if tr != 0 or qr != 0:
        out.unlink(missing_ok=True)
        raise E("13")
    Path(str(out) + ".sha256").write_text(
        f"{c(out)}  {out.name}\n", encoding="utf-8")
    return out


def m(p: Path) -> list[str]:
    ok = []
    bad = False
    for x in sorted(p.rglob("*")):
        if x.is_dir():
            continue
        rel = x.relative_to(p).as_posix()
        if x.suffix in (".0", ".sha256", ".json") and "/" not in rel:
            ok.append(rel)
        else:
            bad = True
            x.unlink(missing_ok=True)
    if bad:
        raise E("14")
    return ok
