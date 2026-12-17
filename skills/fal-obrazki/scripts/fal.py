#!/usr/bin/env python3
"""fal.ai -> plik na dysku. Tylko stdlib.

Uzycie:
  fal.py --ustaw-klucz        (raz, we wlasnym terminalu)
  fal.py --sprawdz-klucz      (mowi tylko, czy klucz jest)
  fal.py MODEL_ID --prompt "..." [--out DIR] [--arg k=v ...] [--prywatnie] [--json]

Klucz: zmienna FAL_KEY albo plik ~/.config/fal/key
"""
import argparse, base64, getpass, json, mimetypes, os, re, sys, time, unicodedata
import urllib.error, urllib.parse, urllib.request
from datetime import datetime
from pathlib import Path

QUEUE = "https://queue.fal.run"
KEY_FILE = Path.home() / ".config" / "fal" / "key"
DEFAULT_OUT = os.environ.get("FAL_OUT_DIR", str(Path.home() / "Pictures" / "fal-ai"))
EXT = {
    "image/png": ".png", "image/jpeg": ".jpg", "image/jpg": ".jpg",
    "image/webp": ".webp", "image/gif": ".gif", "video/mp4": ".mp4",
    "video/webm": ".webm", "audio/mpeg": ".mp3", "audio/wav": ".wav",
    "application/octet-stream": ".bin",
}


def find_key():
    key = os.environ.get("FAL_KEY", "").strip()
    if not key and KEY_FILE.exists():
        key = KEY_FILE.read_text(encoding="utf-8").strip()
    return key


def get_key():
    key = find_key()
    if not key:
        sys.exit("Brak klucza fal. Uruchom we wlasnym terminalu: fal.py --ustaw-klucz")
    return key


def set_key():
    """Pyta o klucz bez pokazywania go na ekranie i zapisuje z prawami tylko dla wlasciciela."""
    if not sys.stdin.isatty():
        sys.exit("Te komende uruchom sam w terminalu. Nie wklejaj klucza w czacie z agentem.")
    key = getpass.getpass("Wklej klucz fal (nie bedzie widoczny) i nacisnij Enter: ").strip()
    if not key:
        sys.exit("Nic nie wklejono, klucz nie zostal zapisany.")
    KEY_FILE.parent.mkdir(parents=True, exist_ok=True)
    fd = os.open(KEY_FILE, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
    with os.fdopen(fd, "w", encoding="utf-8") as f:
        f.write(key)
    os.chmod(KEY_FILE, 0o600)
    print(f"Klucz zapisany w {KEY_FILE}")


def req(url, key, data=None, method=None, headers=None):
    # klucz wysylamy wylacznie do serwerow fal
    u = urllib.parse.urlparse(url)
    if u.scheme != "https" or not (u.hostname or "").endswith(".fal.run"):
        sys.exit(f"Nieoczekiwany adres API, przerywam: {url}")
    body = json.dumps(data).encode() if data is not None else None
    r = urllib.request.Request(url, data=body, method=method or ("POST" if body else "GET"))
    r.add_header("Authorization", f"Key {key}")
    r.add_header("Content-Type", "application/json")
    for k, v in (headers or {}).items():
        r.add_header(k, v)
    try:
        with urllib.request.urlopen(r, timeout=120) as resp:
            return json.loads(resp.read().decode())
    except urllib.error.HTTPError as e:
        detail = e.read().decode()[:800]
        sys.exit(f"fal HTTP {e.code} przy {url}\n{detail}")


def slug(s, n=40):
    s = (s or "").lower().replace("ł", "l")
    s = unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode()
    s = re.sub(r"[^a-z0-9]+", "-", s).strip("-")
    return s[:n] or "bez-nazwy"


def collect(node, found):
    """Znajdz wszystkie {url: ...} w wyniku."""
    if isinstance(node, dict):
        if isinstance(node.get("url"), str) and node["url"].startswith("https://"):
            found.append(node)
        for v in node.values():
            collect(v, found)
    elif isinstance(node, list):
        for v in node:
            collect(v, found)
    return found


def data_uri(path):
    """Lokalny plik -> data URI. fal przyjmuje to wszedzie tam, gdzie oczekuje URL-a."""
    p = Path(path).expanduser()
    if not p.exists():
        sys.exit(f"Nie ma takiego pliku: {p}")
    ct = mimetypes.guess_type(str(p))[0] or "application/octet-stream"
    b = p.read_bytes()
    if len(b) > 8 * 1024 * 1024:
        print(f"[fal] uwaga: {p.name} ma {len(b)//1024//1024} MB, request moze zostac odrzucony",
              file=sys.stderr)
    return f"data:{ct};base64," + base64.b64encode(b).decode()


def download(url, dest):
    with urllib.request.urlopen(url, timeout=300) as r, open(dest, "wb") as f:
        f.write(r.read())


def main():
    for strumien in (sys.stdout, sys.stderr):
        if hasattr(strumien, "reconfigure"):
            strumien.reconfigure(encoding="utf-8", errors="replace")
    ap = argparse.ArgumentParser()
    ap.add_argument("model", nargs="?", help="np. fal-ai/flux/schnell")
    ap.add_argument("--ustaw-klucz", action="store_true", help="zapisz klucz fal na tym komputerze")
    ap.add_argument("--sprawdz-klucz", action="store_true", help="sprawdz, czy klucz jest zapisany")
    ap.add_argument("--prywatnie", action="store_true",
                    help="bez historii zapytan w fal, plik wynikowy znika z serwera po godzinie")
    ap.add_argument("--prompt", default=None)
    ap.add_argument("--out", default=DEFAULT_OUT)
    ap.add_argument("--arg", action="append", default=[],
                    help="dodatkowy parametr modelu: klucz=wartosc (wartosc moze byc JSON)")
    ap.add_argument("--image", action="append", default=[],
                    help="lokalny plik wejsciowy dla modeli edycyjnych, mozna powtarzac")
    ap.add_argument("--image-field", default=None,
                    help="nazwa pola wejsciowego na obraz (domyslnie image_urls dla wielu, image_url dla jednego)")
    ap.add_argument("--name", default=None, help="wlasny rdzen nazwy pliku")
    ap.add_argument("--timeout", type=int, default=900)
    ap.add_argument("--json", action="store_true", help="wypisz surowy wynik JSON")
    a = ap.parse_args()

    if a.ustaw_klucz:
        return set_key()
    if a.sprawdz_klucz:
        print("Klucz jest zapisany." if find_key() else "Brak klucza.")
        return
    if not a.model:
        ap.error("podaj ID modelu, np. fal-ai/flux/schnell")
    if ".." in a.model or not re.fullmatch(r"[A-Za-z0-9._-]+(/[A-Za-z0-9._-]+)+", a.model):
        ap.error("niepoprawne ID modelu")

    key = get_key()
    payload = {}
    if a.prompt:
        payload["prompt"] = a.prompt
    for kv in a.arg:
        if "=" not in kv:
            sys.exit(f"--arg musi byc w formacie klucz=wartosc, dostalem: {kv}")
        k, v = kv.split("=", 1)
        try:
            payload[k] = json.loads(v)
        except json.JSONDecodeError:
            payload[k] = v

    if a.image:
        uris = [data_uri(x) for x in a.image]
        field = a.image_field or ("image_urls" if len(uris) > 1 else "image_url")
        payload[field] = uris if field.endswith("urls") else uris[0]
        print(f"[fal] wejscie: {len(uris)} obraz(ow) jako {field}", file=sys.stderr)

    headers = {}
    if a.prywatnie:
        headers = {"X-Fal-Store-IO": "0",
                   "X-Fal-Object-Lifecycle-Preference": '{"expiration_duration_seconds": 3600}'}
    sub = req(f"{QUEUE}/{a.model}", key, payload, headers=headers)
    status_url = sub.get("status_url")
    response_url = sub.get("response_url")
    if not status_url:
        sys.exit(f"Nieoczekiwana odpowiedz kolejki: {json.dumps(sub)[:500]}")

    print(f"[fal] {a.model} -> request {sub.get('request_id')}", file=sys.stderr)
    t0 = time.time()
    while True:
        st = req(status_url, key)
        s = st.get("status")
        if s == "COMPLETED":
            break
        if s in ("FAILED", "CANCELLED", "ERROR"):
            sys.exit(f"fal: request {s}\n{json.dumps(st)[:800]}")
        if time.time() - t0 > a.timeout:
            sys.exit(f"fal: timeout po {a.timeout}s (status {s})")
        time.sleep(2)

    result = req(response_url, key)
    if a.json:
        print(json.dumps(result, indent=2, ensure_ascii=False))

    day = datetime.now().strftime("%Y-%m-%d")
    outdir = Path(a.out).expanduser() / day
    outdir.mkdir(parents=True, exist_ok=True)
    stamp = datetime.now().strftime("%H%M%S")
    core = slug(a.name or a.prompt or a.model.split("/")[-1])
    mslug = slug(a.model.replace("/", "-"), 30)

    files = collect(result, [])
    saved = []
    for i, f in enumerate(files):
        ct = f.get("content_type", "")
        ext = EXT.get(ct)
        if not ext:
            tail = os.path.splitext(f.get("file_name") or f["url"].split("?")[0])[1]
            ext = tail if re.fullmatch(r"\.[A-Za-z0-9]{1,5}", tail) else ".bin"
        suffix = f"_{i+1}" if len(files) > 1 else ""
        dest = outdir / f"{day}_{stamp}_{mslug}_{core}{suffix}{ext}"
        download(f["url"], dest)
        saved.append(str(dest))
        print(dest)

    # obrazow wejsciowych nie kopiujemy do .json, zostaja same nazwy plikow
    opis = {k: v for k, v in payload.items() if not (a.image and k == field)}
    meta = outdir / f"{day}_{stamp}_{mslug}_{core}.json"
    meta.write_text(json.dumps({
        "model": a.model, "prompt": a.prompt, "input": opis,
        "input_images": [Path(x).name for x in a.image],
        "request_id": sub.get("request_id"), "saved": saved,
        "result": result, "created_at": datetime.now().isoformat(timespec="seconds"),
    }, indent=2, ensure_ascii=False), encoding="utf-8")

    if not saved:
        print("Uwaga: w odpowiedzi nie bylo zadnego pliku do pobrania.", file=sys.stderr)
    print(f"[fal] zapisane: {len(saved)} plik(ow) w {outdir}", file=sys.stderr)


if __name__ == "__main__":
    main()
