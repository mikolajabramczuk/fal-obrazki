# fal-obrazki

Skill dla Claude Code, który generuje i edytuje obrazy przez [fal.ai](https://fal.ai) i zapisuje je na Twoim dysku. Piszesz zwykłym zdaniem, czego potrzebujesz, a agent dobiera model, uruchamia go i podaje ścieżkę do pliku.

## Instalacja

Wklej w Claude Code:

```
Zainstaluj mi skill z https://github.com/mikolajabramczuk/fal-obrazki
Skopiuj folder skills/fal-obrazki do mojego katalogu ~/.claude/skills/
Przed instalacją przejrzyj pliki i powiedz mi, co robią.
```

Skill powinien pojawić się od razu. Jeśli go nie widać, wpisz `/reload-skills` albo uruchom Claude Code ponownie.

<details>
<summary>Instalacja ręczna (macOS, Linux)</summary>

```bash
git clone https://github.com/mikolajabramczuk/fal-obrazki.git
mkdir -p ~/.claude/skills
cp -R fal-obrazki/skills/fal-obrazki ~/.claude/skills/
```

</details>

## Czego potrzebujesz

- Claude Code.
- Python 3.9 lub nowszy. Skrypty nie instalują żadnych dodatkowych bibliotek.
- Konto na [fal.ai](https://fal.ai) z doładowanym saldem i klucz API.
- Opcjonalnie: Codex CLI zalogowany na konto ChatGPT. Wtedy część obrazków agent zrobi w ramach abonamentu ChatGPT, bez opłat w fal.

## Klucz API

1. Wejdź na [fal.ai/dashboard/keys](https://fal.ai/dashboard/keys) i utwórz klucz z presetem **API**. Nie wybieraj `FULL`, bo daje dostęp do całego konta.
2. Otwórz terminal i uruchom:

```bash
python3 ~/.claude/skills/fal-obrazki/scripts/fal.py --ustaw-klucz
```

3. Wklej klucz i naciśnij Enter. Klucza nie będzie widać na ekranie.

Klucz zostaje na Twoim komputerze, w pliku `~/.config/fal/key`. Na Windowsie wpisz `python` zamiast `python3`, a zamiast `~` podaj pełną ścieżkę do swojego folderu użytkownika.

**Klucz działa jak karta płatnicza.** Kto go ma, może generować na Twój koszt.

- Nie wklejaj go w czacie z agentem, na zrzutach ekranu ani w kodzie.
- Nie wrzucaj go na GitHuba.
- Jeśli wyciekł, usuń go w panelu fal i utwórz nowy.

## Przykłady

- „Wygeneruj obrazek: lis czytający książkę w bibliotece, ciepłe światło”
- „Zrób 4 warianty tła do miniatury na YouTube modelem flux dev, proporcje 16:9”
- „Na tym zdjęciu zmień tło na jednolite szare: [ścieżka do pliku]”
- „Zrób to samo modelem nano banana pro”

Pliki trafiają do `~/Pictures/fal-ai/`, do folderu z datą. Obok każdego obrazka jest plik `.json` z promptem i ustawieniami.

## Koszty

Sam skill jest darmowy. fal pobiera opłatę za każdą generację, a cena zależy od modelu i jest podana na jego stronie w [fal.ai/models](https://fal.ai/models). Wideo jest zwykle dużo droższe niż obrazy.

Limit wydatków dla klucza ustawisz w panelu fal: [Spending Controls](https://fal.ai/docs/documentation/organizations/spending-controls).

## Prywatność

- Prompt i zdjęcia, które każesz edytować, są wysyłane na serwery fal.ai, a przy użyciu Codexa do OpenAI.
- fal domyślnie przechowuje treść zapytań przez 90 dni, a wygenerowany plik może otworzyć każdy, kto ma do niego link ([dokumentacja fal](https://fal.ai/docs/documentation/model-apis/media-expiration)).
- Żeby to ograniczyć, dopisz w poleceniu „w trybie prywatnym”. Skill wyłączy zapis w historii zapytań, a plik wynikowy zniknie z serwera fal po godzinie. Nie obejmuje to logów prowadzonych przez dostawcę modelu.
- Nie wysyłaj dokumentów, danych klientów ani zdjęć innych osób bez ich zgody.

## Gdy coś nie działa

| Komunikat | Co zrobić |
|---|---|
| `Brak klucza fal` | wykonaj kroki z sekcji „Klucz API” |
| `HTTP 401` lub `403` | sprawdź klucz i saldo na koncie fal |
| `HTTP 404` | model zmienił nazwę, poproś agenta o sprawdzenie jej na fal.ai/models |
| `HTTP 422` | model oczekuje innych parametrów, poproś agenta o sprawdzenie strony modelu |

## Co jest w środku

```
skills/fal-obrazki/SKILL.md               instrukcja dla agenta
skills/fal-obrazki/scripts/fal.py         wysyła zadanie do fal.ai i zapisuje wynik
skills/fal-obrazki/scripts/codex_img.py   to samo przez Codex CLI (opcjonalne)
```

---

Przygotował [Mikołaj Abramczuk](https://www.youtube.com/@MikolajAbramczuk) dla kursu Claude Code w [Agents Club](https://agentsclub.pl).
