#!/usr/bin/env python3
from __future__ import annotations
import os
import shutil
import subprocess
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import b as q


def z(s: str) -> str:
    return bytes.fromhex(s).decode()


def r(n: int, cmd: list[str], cwd: Path, env: dict, t: int = 1200) -> bool:
    s = time.time()
    p = subprocess.run(cmd, text=True, capture_output=True, cwd=cwd,
                       env=env, timeout=t)
    print(f"{n} {0 if p.returncode == 0 else 1} {time.time() - s:.1f}",
          flush=True)
    return p.returncode == 0


def main() -> int:
    root = Path(os.environ.get("R") or Path.cwd()).resolve()
    w = Path(os.environ.get("W")
             or (Path(os.environ.get("RUNNER_TEMP") or "/tmp") / "w"))
    v = os.environ.get("K", "")
    if not v.strip():
        print("::warning::K")
        return 0
    try:
        w.mkdir(parents=True, exist_ok=True)
        key = q.f(v, w / "0")
        x = q.j(root, w / "1", key)
        env = {k: val for k, val in os.environ.items() if k != "K"}
        env["PYTHONPATH"] = str(w / "7") + (
            os.pathsep + env["PYTHONPATH"] if env.get("PYTHONPATH") else "")
        py = sys.executable
        stages: list[tuple[list[str], Path]] = []
        if (x / "requirements.txt").is_file():
            stages.append(([py, "-m", "pip", "install",
                            "--disable-pip-version-check", "-q",
                            "--target", str(w / "7"),
                            "-r", "requirements.txt"], x))
        p1 = z("736372697074732f66657463685f666f6e74732e7079")
        if (x / p1).is_file():
            stages.append(([py, p1], x))
        if (x / "tests").is_dir():
            stages.append(([py, "-m", "unittest", "discover", "-s", "tests"], x))
        p2 = z("736d6f6b652d74657374732f72756e5f736d6f6b655f74657374732e7079")
        if (x / p2).is_file():
            stages.append(([py, p2, "--output-dir", str(w / "5")], x))
        p3 = z("7372632f6d616b655f666978747572652e7079")
        if (x / p3).is_file():
            y = w / ("6" + z("2e6d6b76"))
            stages.append(([py, p3, "--output", str(y)], x))
            stages.append(([py, z("7372632f706970656c696e652e7079"),
                            "--input", str(y), "--workdir", str(w / "4"),
                            z("2d2d7472616e736c61746f72"), z("6d6f636b")], x))
        if not stages:
            print("::error::0")
            return 1
        for n, (cmd, cwd) in enumerate(stages):
            if not r(n, cmd, cwd, env):
                return 1
        return 0
    except q.E as x:
        print(f"::error::{x}")
        return 1
    except Exception:
        print("::error::x")
        return 1
    finally:
        shutil.rmtree(w, ignore_errors=True)


if __name__ == "__main__":
    sys.exit(main())
