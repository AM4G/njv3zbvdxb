#!/usr/bin/env python3
from __future__ import annotations
import ipaddress
import os
import re
import sys
from urllib.parse import urlsplit


def z(s: str) -> str:
    return bytes.fromhex(s).decode()


R1 = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._-]{0,120}$")
R2 = re.compile(r"^[a-z][a-z0-9_]{0,63}$")
R3 = re.compile(r"^[0-9a-f]{64}$")
R4 = re.compile(r"^i/[A-Za-z0-9][A-Za-z0-9._-]*(\.0)?$")
S = (".local", ".internal", ".lan", ".home")
X = tuple(z(s) for s in ("2e6d6b76", "2e6d7034", "2e617373"))


class E(ValueError):
    pass


def a(v: str) -> str:
    v = (v or "").strip()
    if not v or any(ord(ch) < 0x21 or ord(ch) == 0x7F for ch in v):
        raise E("a")
    p = urlsplit(v)
    if p.scheme not in ("http", "https") or p.username or p.password:
        raise E("a")
    host = (p.hostname or "").lower()
    if not host or host == "localhost" or host.endswith(S):
        raise E("a")
    try:
        ip = ipaddress.ip_address(host)
    except ValueError:
        ip = None
    if ip is not None and not ip.is_global:
        raise E("a")
    try:
        _ = p.port
    except ValueError:
        raise E("a") from None
    return v


def b(v: str) -> str:
    v = (v or "").strip()
    if not R1.match(v) or ".." in v:
        raise E("b")
    for s in X:
        if v.lower().endswith(s):
            v = v[: -len(s)]
    if not v:
        raise E("b")
    return v


def c(v: str) -> str:
    v = (v or "").strip()
    if v and not R2.match(v):
        raise E("c")
    return v


def e(v: str, mode: str) -> str:
    v = (v or "").strip()
    if mode != "1":
        if v:
            raise E("e")
        return ""
    if not v or ".." in v or v.lower().endswith(X) or not R4.match(v):
        raise E("e")
    return v


def f(env: dict[str, str]) -> dict:
    mode = (env.get("D") or "0").strip()
    if mode not in ("0", "1", "2"):
        raise E("d")
    try:
        n = int((env.get("G") or "2").strip())
    except ValueError:
        raise E("g") from None
    if n not in (1, 2, 4):
        raise E("g")
    h = (env.get("F") or "").strip().lower()
    if h and not R3.match(h):
        raise E("f")
    return {
        "a": a(env.get("A") or ""),
        "b": b(env.get("B") or ""),
        "c": c(env.get("C") or ""),
        "d": mode,
        "e": e(env.get("E") or "", mode),
        "f": h,
        "g": n,
        "h": n * 1024**3,
    }


def main() -> int:
    try:
        f(dict(os.environ))
    except E as x:
        print(f"::error::{x}")
        return 1
    print("ok")
    return 0


if __name__ == "__main__":
    sys.exit(main())
