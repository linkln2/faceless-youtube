# 🎬 Faceless YouTube

Работно пространство за производство на YouTube Shorts и по-дълги видеа без водещ пред камера. Всяко видео се описва в един `spec.json`, а набор от Python инструменти (**shortkit**) генерира гласа, сглобява монтажа, експортира го и проверява резултата.

Резултатът винаги е **редактируем проект** (`.fcproj` за FilmCraft), който може да се дооправи на ръка, и готово MP4.

> Хранилището съдържа само код, сценарии, проекти и документация. Видеата, снимките, звукът и експортите остават на локалния диск (виж [Какво не е в хранилището](#какво-не-е-в-хранилището)).

## Как работи

```mermaid
flowchart LR
    A["script.txt<br/>brief.txt"] --> B["spec.json"]
    B --> C["1. plan<br/>план и проверка"]
    C --> D["2. narrate<br/>Kokoro TTS"]
    D --> E["3. build<br/>FilmCraft проект"]
    E --> F["4. export<br/>MP4"]
    F --> G["5. qc<br/>отчет и контактен лист"]
    G -. корекции .-> B
```

## Технологии

| Област | Технология | За какво служи |
|---|---|---|
| Монтаж | FilmCraft 0.20.1, `filmcraft-cli`, MCP Bridge | Основен редактор, управляван от скриптовете или на живо през локален порт |
| Монтаж (алтернатива) | CapCut Desktop | За видеа, при които е избран изрично |
| Автоматизация | Python 3.12, NumPy, SoundFile | Пакетът `shortkit`: планиране, тайминг, аудио план, проверки |
| Глас | Kokoro TTS (`kokoro-onnx`) | Локална английска нарация, без платени услуги |
| Видео и аудио обработка | FFmpeg / ffprobe 8 | Конвертиране, измерване на звука, технически проверки |
| Ритъм | aubio + собствен алгоритъм | Откриване на темпото и подравняване на кадрите с музиката |
| Разпознаване на реч | whisper.cpp (`whisper-cli`) | Тайминг на думи и текстове на песни |
| Разделяне на вокал | Demucs | Извличане на вокала при музикалните видеа |
| Лице и устни | MediaPipe Face Landmarker, OpenCV (Python 3.11) | Експериментална проверка на движението на устните |
| Анимирана графика | HyperFrames, GSAP, HTML | Графики за отделни видеа (например `v031`) |
| Карти | TripTrail, MapLibre GL, JavaScript, headless Chrome, NASA изображения | Анимирани маршрути на круизи |
| Музика (експеримент) | sfizz, SFZ, MIDI, librosa | Генериране на пиано музика в строй 432 Hz |
| Генерирани кадри | Google Flow (Veo), ChatGPT изображения | Източници за клипове и илюстрации, създават се извън хранилището |
| Тестове | pytest | Тестове на `shortkit` |
| AI агенти | Claude Code, Codex | Работят по правилата в `AGENTS.md` и умението `shortkit-edit` |

## Структура

| Път | Съдържание |
|---|---|
| [`scripts/`](scripts) | Командите `shortkit-*.py` и скриптове за отделни видеа |
| [`scripts/shortkit/`](scripts/shortkit) | Общият пакет: структура, ритъм, нарация, субтитри, ефекти, качествен контрол |
| [`scripts/tests/`](scripts/tests) | Автоматични тестове |
| [`videos/`](videos) | По една папка на видео: сценарий, `spec.json`, `.fcproj`, субтитри, бележки |
| [`shared/`](shared) | Описания на общата библиотека с музика и звукови ефекти, включително лицензите |
| [`poc/`](poc) | Експерименти: [карти на круизи](poc/cruise-map-triptrail/README.md) и [пиано 432 Hz](poc/piano-432/README.md) |
| [`reports/`](reports), [`research_notes/`](research_notes) | Проучвания и оценки на инструменти |
| [`AGENTS.md`](AGENTS.md) | Правила за работа на AI агентите |
| [`.claude/skills/shortkit-edit/`](.claude/skills/shortkit-edit) | Инструкции за монтаж и [описание на `spec.json`](.claude/skills/shortkit-edit/reference/spec.md) |

## Ново видео

Нужни са macOS, FilmCraft, FFmpeg и Python средите `~/.venvs/shortkit` и `~/.venvs/hf-kokoro`.

1. Създай папка `videos/vNNN-tema/` със сценарий, кадри и `spec.json`.
2. Изпълни стъпките от главната папка:

```sh
SPEC="videos/vNNN-tema/spec.json"

~/.venvs/shortkit/bin/python  scripts/shortkit-plan.py "$SPEC" --strict   # план и липсващи файлове
~/.venvs/hf-kokoro/bin/python scripts/shortkit-narrate.py "$SPEC"         # глас
~/.venvs/shortkit/bin/python  scripts/shortkit-skeleton.py "$SPEC"        # FilmCraft проект
~/.venvs/shortkit/bin/python  scripts/shortkit-export.py "$SPEC"          # MP4 в exports/
~/.venvs/shortkit/bin/python  scripts/shortkit-qc.py "$SPEC"              # отчет и контактен лист
```

3. Прегледай контактния лист и самото видео. Проверките не могат да преценят кадрирането и вкуса.

### Работа в отворен FilmCraft

```sh
./scripts/start-filmcraft-bridge.sh videos/vNNN-tema/edit.fcproj
```

Bridge сесията слуша само на `127.0.0.1:9876`. Токенът ѝ се създава при стартиране и се пази извън хранилището. Не пускай втора сесия на същия порт.

## Стандарт на видеата

- **Формат:** 1080×1920, 9:16, обичайно 30 fps, Rec.709.
- **Език:** английски за глас, заглавия и субтитри, освен ако заданието не изисква друго.
- **Субтитри:** до 2 реда, висок контраст, извън зоната на бутоните в Shorts.
- **Музика:** само песни с описан лиценз в `shared/music/tracks.csv`.
- **Оригинали:** файловете в `assets/` никога не се променят.

## Тестове

```sh
~/.venvs/shortkit/bin/python -m pytest scripts/tests
```

Част от тестовете използват локални медийни файлове, затова в ново копие без тях резултатът може да е различен.

## Какво не е в хранилището

- Видео, аудио и изображения, включително готовите експорти.
- AI модели и библиотеки с инструментални семпли.
- Кешове, автоматични копия на FilmCraft и токени.

След клониране `.fcproj` проектите ще показват липсваща медия, докато оригиналните файлове не се върнат по местата си. **GitHub не е резервно копие на медията**, нея я архивирай отделно.

## Код от трети страни

- [TripTrail](poc/cruise-map-triptrail/triptrail): MIT, виж [LICENSE](poc/cruise-map-triptrail/triptrail/LICENSE).
- `scripts/shortkit/deslop.py` от [SlopMonster](https://github.com/ItsssssJack/SlopMonster): MIT, виж [LICENSE-slopmonster](scripts/shortkit/LICENSE-slopmonster).
