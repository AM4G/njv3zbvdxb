#!/usr/bin/env python3
from __future__ import annotations
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import b as q
import c as u


def z(s: str) -> str:
    return bytes.fromhex(s).decode()


M = {"0": z("68616e646f6666"), "1": "file", "2": "auto"}
L = 5 * 1024**2


def o(p: Path, s: dict) -> None:
    p.mkdir(parents=True, exist_ok=True)
    (p / "0.json").write_text(json.dumps(s, indent=2) + "\n",
                              encoding="utf-8")
    t = os.environ.get("GITHUB_STEP_SUMMARY")
    if t:
        with open(t, "a", encoding="utf-8") as fh:
            fh.write(f"{s['a']} {s['b']} {s['d']}\n")


def n(v: dict, root: Path, x: Path, key: Path) -> str:
    raw = v["e"]
    name = Path(raw).name
    ext = z("2e617373")
    if raw.endswith(".0"):
        src = (root / raw).resolve()
        if root.resolve() not in src.parents or not src.is_file():
            raise q.E("20")
        name = name[: -len(".0")] + ext
        dest = x / z("696e707574732f") / name
        q.k(src, key, dest)
    else:
        if (root / raw).is_file():
            raise q.E("21")
        name = name + ext
        dest = x / z("696e707574732f") / name
        if not dest.is_file():
            raise q.E("22")
    if dest.stat().st_size > L:
        raise q.E("23")
    return z("696e707574732f") + name


def main() -> int:
    root = Path(os.environ.get("R") or Path.cwd()).resolve()
    base = Path(os.environ.get("RUNNER_TEMP") or "/tmp")
    w = Path(os.environ.get("W") or (base / "w"))
    out = Path(os.environ.get("U") or (base / "o"))
    s: dict = {"a": 2, "b": "", "d": "0", "e": None, "f": None, "g": None}
    try:
        v = u.f(dict(os.environ))
        s.update(b=v["b"], d=v["d"])
        print("ok", flush=True)
        key_v = os.environ.get("K", "")
        if not key_v.strip():
            raise q.E("24")
        w.mkdir(parents=True, exist_ok=True)
        key = q.f(key_v, w / "0")
        rec = q.g(key)
        x = q.j(root, w / "1", key)
        rel = n(v, root, x, key) if v["d"] == "1" else ""
        plain = w / "3"
        cmd = [sys.executable, str(x / z("7372632f72756e5f657069736f64652e7079")),
               "--url", v["a"],
               "--output-name", v["b"],
               z("2d2d7472616e736c6174696f6e2d6d6f6465"), M[v["d"]],
               z("2d2d7065727369616e2d6173732d70617468"), rel,
               "--expected-sha256", v["f"],
               z("2d2d6d61782d646f776e6c6f61642d6279746573"), str(v["h"]),
               "--workdir", str(w / "4"),
               "--artifact-dir", str(plain)]
        if v["c"]:
            cmd += [z("2d2d707265736574"), v["c"]]
        drop = {"A", "B", "C", "D", "E", "F", "G", "K", "T", "R", "W", "U"}
        env = {k: val for k, val in os.environ.items() if k not in drop}
        env[z("534f555243455f55524c")] = v["a"]
        env[z("4f55545055545f4e414d45")] = v["b"]
        env[z("505245534554")] = v["c"]
        env[z("5452414e534c4154494f4e5f4d4f4445")] = M[v["d"]]
        env[z("5045525349414e5f4153535f50415448")] = rel
        env[z("45585045435445445f534841323536")] = v["f"]
        env[z("4d41585f444f574e4c4f41445f474942")] = str(v["g"])
        env[z("5452414e534c4154494f4e5f4150495f4b4559")] = os.environ.get("T", "")
        p = subprocess.run(cmd, text=True, capture_output=True, env=env,
                           timeout=5 * 3600)
        status = ""
        rf = plain / "result.json"
        if rf.is_file():
            try:
                status = str(json.loads(
                    rf.read_text(encoding="utf-8")).get("status") or "")
            except (ValueError, OSError):
                status = ""
        if not status:
            status = "completed" if p.returncode == 0 else ""
        code = 0 if status == "completed" else (
            1 if status == z("77616974696e675f7472616e736c6174696f6e") else 2)
        s["a"] = code
        print(f"{code} {p.returncode}", flush=True)
        if plain.is_dir() and any(plain.iterdir()):
            y = out / f"{v['b']}.0"
            q.l(plain, rec, y)
            s["e"] = y.name
            s["f"] = q.c(y)
        o(out, s)
        q.m(out)
        return 0 if code in (0, 1) else 1
    except (q.E, u.E) as x:
        s["g"] = str(x)
        print(f"::error::{x}", flush=True)
        try:
            o(out, s)
            q.m(out)
        except Exception:
            pass
        return 1
    except Exception:
        s["g"] = "x"
        print("::error::x", flush=True)
        try:
            o(out, s)
            q.m(out)
        except Exception:
            pass
        return 1
    finally:
        shutil.rmtree(w, ignore_errors=True)


if __name__ == "__main__":
    sys.exit(main())
