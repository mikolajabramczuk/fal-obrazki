---
name: fal-obrazki
description: Generuje i edytuje obrazy (także wideo i audio) przez API fal.ai albo lokalne Codex CLI i zapisuje pliki na dysk. Używaj, gdy użytkownik prosi o wygenerowanie obrazka, grafiki, ilustracji, miniatury, tła, wariantów wizualnych, o edycję istniejącego zdjęcia albo o konkretny model (flux, nano banana, seedream, gpt-image, grok imagine). Wyzwalacze: "wygeneruj obrazek", "zrób grafikę", "narysuj", "miniatura na YouTube", "wygeneruj to modelem X", "4 warianty", "zedytuj to zdjęcie". Także /fal-obrazki.
---

# fal-obrazki

Generowanie i edycja obrazów z automatycznym zapisem na dysk. Dwa silniki:

- **fal.ai**: setki modeli, 10–30 sekund na obrazek, opłata za każdą generację. Wymaga klucza.
- **Codex CLI** (opcjonalny): gpt-image w ramach abonamentu ChatGPT, zwykle 2–5 minut na obrazek. Wymaga zainstalowanego i zalogowanego Codexa.

Na Windowsie zamiast `python3` użyj `python` albo `py`.

## Klucz API

Sprawdzenie, czy klucz jest (nie wypisuje jego wartości):

```bash
python3 "${CLAUDE_SKILL_DIR}/scripts/fal.py" --sprawdz-klucz
```

Gdy go nie ma, poproś użytkownika, żeby:

1. założył klucz na https://fal.ai/dashboard/keys z presetem **API**,
2. uruchomił **sam, w swoim terminalu** tę samą komendę z `--ustaw-klucz` (podaj mu pełną ścieżkę do skryptu) i tam wkleił klucz.

Zasady bezpieczeństwa:

- Nigdy nie proś o wklejenie klucza w czacie. Jeśli użytkownik to zrobi, poradź, żeby usunął ten klucz w panelu fal i założył nowy.
- Nie odczytuj pliku `~/.config/fal/key` i nie wypisuj zmiennej `FAL_KEY`.
- Nie zapisuj klucza w plikach projektu, w kodzie ani w repozytorium.

## Który silnik wybrać

Jeśli użytkownik wskazał silnik lub model, użyj go. W pozostałych przypadkach:

- **Codex**, gdy `codex` jest zainstalowany, a zadanie to edycja zdjęcia, grafika z tekstem, infografika, mockup albo zwykły pojedynczy obrazek.
- **fal.ai**, gdy Codexa nie ma, gdy potrzebna jest seria wariantów, liczy się czas albo chodzi o wideo, audio, upscaling lub usuwanie tła.

Napisz w odpowiedzi, którego silnika użyto. Gdy Codex zwróci błąd, **zapytaj przed przejściem na fal.ai**, bo tam każda generacja kosztuje.

## fal.ai

```bash
python3 "${CLAUDE_SKILL_DIR}/scripts/fal.py" <MODEL_ID> --prompt "<prompt po angielsku>"
```

Skrypt wysyła zadanie do kolejki fal, czeka, pobiera wszystkie pliki i zapisuje je w `~/Pictures/fal-ai/RRRR-MM-DD/` razem z plikiem `.json` (model, prompt, parametry, odpowiedź). Inny katalog na stałe ustawia zmienna `FAL_OUT_DIR`.

| Flaga | Do czego |
|---|---|
| `--prompt "..."` | prompt |
| `--arg klucz=wartość` | dowolny parametr modelu, można powtarzać; wartość może być JSON-em (`--arg num_images=4`) |
| `--image PLIK` | lokalny obraz wejściowy, można powtarzać |
| `--image-field NAZWA` | nazwa pola na obraz, gdy model wymaga innej niż domyślna |
| `--out KATALOG` | katalog docelowy |
| `--name rdzeń` | własny rdzeń nazwy pliku |
| `--prywatnie` | bez zapisu w historii zapytań fal, plik wynikowy znika z serwera fal po godzinie |
| `--timeout SEK` | domyślnie 900 |
| `--json` | wypisz surową odpowiedź API |

### Modele

| Model ID | Do czego |
|---|---|
| `fal-ai/flux/schnell` | tani i szybki szkic |
| `fal-ai/flux/dev` | domyślny wybór |
| `fal-ai/flux-2-pro` | wyższa jakość, Black Forest Labs |
| `fal-ai/nano-banana-2` | szybki model Google |
| `fal-ai/nano-banana-pro` | mocniejszy model Google |
| `openai/gpt-image-2` | szczegółowe obrazy, tekst na obrazku |
| `bytedance/seedream/v5/pro/text-to-image` | ByteDance |
| `xai/grok-imagine-image/quality/text-to-image` | xAI |

Lista sprawdzona 17.12.2026. Modele się zmieniają: gdy użytkownik chce innego modelu, wideo, upscalingu albo usuwania tła, odczytaj ID, pola wejściowe i cenę ze strony `https://fal.ai/models/<id>/api`. Nie zgaduj.

### Edycja obrazu

```bash
python3 "${CLAUDE_SKILL_DIR}/scripts/fal.py" fal-ai/nano-banana-pro/edit \
  --image zdjecie.jpg --image-field image_urls \
  --prompt "Replace the fox with a barn owl. Keep everything else exactly the same."
```

- Wymagają `--image-field image_urls`: `fal-ai/nano-banana-pro/edit`, `fal-ai/nano-banana-2/edit`, `fal-ai/flux-2-pro/edit`, `bytedance/seedream/v5/pro/edit`, `openai/gpt-image-2/edit`.
- Działa z polem domyślnym (`image_url`): `fal-ai/flux-pro/kontext`.

W prompcie napisz wprost, co ma zostać bez zmian.

## Codex

```bash
python3 "${CLAUDE_SKILL_DIR}/scripts/codex_img.py" --prompt "<opis>" [--image <plik>] [--name rdzeń]
```

Prompt może być po polsku. Uruchamiaj w tle, bo trwa kilka minut. Skrypt wypisuje ścieżkę do logu; przy problemach zajrzyj tam.

## Zasady pracy

1. Prompty do fal pisz po angielsku, nawet gdy rozmowa jest po polsku.
2. Domyślnie generuj **jeden** obraz. Przed serią wariantów, wideo albo drogim modelem podaj przybliżony koszt ze strony modelu i poczekaj na zgodę.
3. Szkice rób na `flux/schnell`, a wybrany kierunek powtórz na mocniejszym modelu.
4. Do fal i Codexa wysyłaj tylko te pliki, które użytkownik wskazał. Przy zdjęciach osób, dokumentach i materiałach klientów uprzedź, że plik trafi na zewnętrzny serwer, i w fal użyj `--prywatnie`.
5. Po wygenerowaniu obejrzyj plik i zakończ odpowiedź ścieżką do niego.
6. Błędy fal: 401/403 to zły klucz, brak uprawnień albo środków; 404 to złe ID modelu; 422 to złe pola wejściowe.
