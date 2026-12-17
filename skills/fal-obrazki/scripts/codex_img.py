#!/usr/bin/env python3
"""Generowanie i edycja obrazow przez lokalne Codex CLI (abonament ChatGPT).

Wynik ladowany jest w tym samym katalogu co obrazy z fal, wg tej samej konwencji nazw.

Uzycie:
  codex_img.py --prompt "..." [--image plik ...] [--out DIR] [--name rdzen]
"""
import argparse, json, os, re, shutil, subprocess, sys, tempfile, time, unicodedata
from datetime import datetime
from pathlib import Path

GEN_DIR = Path.home() / ".codex" / "generated_images"
DEFAULT_OUT = os.environ.get("FAL_OUT_DIR", str(Path.home() / "Pictures" / "fal-ai"))

INSTR = (
    "Uzyj wbudowanego narzedzia do generowania obrazow (image_gen). "
    "Nie pisz kodu, nie tworz SVG, nie szukaj w sieci. "
    "W ostatniej wiadomosci podaj TYLKO pelna sciezke do wygenerowanego pliku, nic wiecej.\n\n"
    "Zadanie: "
)


def slug(s, n=40):
    s = (s or "").lower().replace("ł", "l")
    s = unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode()
    s = re.sub(r"[^a-z0-9]+", "-", s).strip("-")
    return s[:n] or "bez-nazwy"


def tail(path, n=1500):
    return path.read_text(encoding="utf-8", errors="replace")[-n:]


def main():
    for strumien in (sys.stdout, sys.stderr):
        if hasattr(strumien, "reconfigure"):
            strumien.reconfigure(encoding="utf-8", errors="replace")
    ap = argparse.ArgumentParser()
    ap.add_argument("--prompt", required=True)
    ap.add_argument("--image", action="append", default=[], help="obraz wejsciowy do edycji")
    ap.add_argument("--out", default=DEFAULT_OUT)
    ap.add_argument("--name", default=None)
    ap.add_argument("--timeout", type=int, default=900)
    a = ap.parse_args()

    codex = shutil.which("codex")
    if not codex:
        sys.exit("Brak codex w PATH. Zainstaluj Codex CLI albo uzyj fal.py")

    for img in a.image:
        if not Path(img).expanduser().exists():
            sys.exit(f"Nie ma takiego pliku: {img}")

    known = {p for p in GEN_DIR.rglob("*") if p.is_file()} if GEN_DIR.exists() else set()
    t0 = time.time()

    last = Path(tempfile.gettempdir()) / f"codex-img-{os.getpid()}.txt"
    cmd = [codex, "exec", "--skip-git-repo-check", "-s", "read-only",
           "-c", "model_reasoning_effort=\"low\"", "-o", str(last)]
    for img in a.image:
        cmd += ["-i", str(Path(img).expanduser())]
    # "--" jest konieczne: -i jest wariadyczne i bez separatora polyka prompt
    cmd += ["--", INSTR + a.prompt]

    print(f"[codex] generuje{' (edycja ' + str(len(a.image)) + ' obrazu)' if a.image else ''}...",
          file=sys.stderr)
    log = Path(tempfile.gettempdir()) / f"codex-img-{os.getpid()}.log"
    print(f"[codex] log: {log}", file=sys.stderr)
    with open(log, "w", encoding="utf-8") as lf:
        try:
            rc = subprocess.run(cmd, stdout=lf, stderr=subprocess.STDOUT,
                                stdin=subprocess.DEVNULL, timeout=a.timeout).returncode
        except subprocess.TimeoutExpired:
            sys.exit(f"codex: timeout po {a.timeout}s. Ostatnie linie logu:\n"
                     + tail(log))
    if rc != 0:
        sys.exit(f"codex zakonczyl sie bledem {rc}\n{tail(log)}")

    # sciezki: najpierw to, co Codex zwrocil, potem nowe pliki w generated_images
    found = []
    if last.exists():
        for line in last.read_text(encoding="utf-8", errors="replace").splitlines():
            p = Path(line.strip().strip('"').strip("'"))
            if p.is_file():
                found.append(p)
        last.unlink(missing_ok=True)
    if GEN_DIR.exists():
        for p in GEN_DIR.rglob("*"):
            if p.is_file() and p not in known and p.stat().st_mtime >= t0 and p not in found:
                found.append(p)

    if not found:
        sys.exit("codex nie zwrocil zadnego pliku z obrazem.\n" + tail(log))

    day = datetime.now().strftime("%Y-%m-%d")
    outdir = Path(a.out).expanduser() / day
    outdir.mkdir(parents=True, exist_ok=True)
    stamp = datetime.now().strftime("%H%M%S")
    core = slug(a.name or a.prompt)

    saved = []
    for i, src in enumerate(found):
        suffix = f"_{i+1}" if len(found) > 1 else ""
        dest = outdir / f"{day}_{stamp}_codex-gpt-image_{core}{suffix}{src.suffix or '.png'}"
        shutil.copy2(src, dest)
        saved.append(str(dest))
        print(dest)

    (outdir / f"{day}_{stamp}_codex-gpt-image_{core}.json").write_text(json.dumps({
        "backend": "codex-cli", "model": "gpt-image (przez abonament ChatGPT)",
        "prompt": a.prompt, "input_images": [Path(x).name for x in a.image], "saved": saved,
        "created_at": datetime.now().isoformat(timespec="seconds"),
    }, indent=2, ensure_ascii=False), encoding="utf-8")

    print(f"[codex] zapisane: {len(saved)} plik(ow) w {outdir}", file=sys.stderr)


if __name__ == "__main__":
    main()
