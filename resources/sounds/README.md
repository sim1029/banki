# Banki Sounds

Drop `.mp3` files here. Banki will automatically play the matching sound for each event.

## Naming Convention

| Filename                | When it plays                          |
|-------------------------|----------------------------------------|
| `milestone_10.mp3`      | When 10 cards are reviewed             |
| `milestone_25.mp3`      | When 25 cards are reviewed             |
| `milestone_50.mp3`      | When 50 cards are reviewed             |
| `milestone_100.mp3`     | When 100 cards are reviewed            |
| `milestone_200.mp3`     | When 200 cards are reviewed            |
| `milestone_default.mp3` | Any milestone with no specific file    |
| `session_end.mp3`       | When a review session ends             |
| `leech.mp3`             | When a card becomes a leech            |
| `due_high.mp3`          | When due cards exceed threshold        |

## Tips

- Keep clips short: **1–3 seconds** is ideal
- Normalise volume so nothing is jarring
- Use `scripts/extract_audio.sh` to pull sound bites from Google Photos videos
- Enable/disable sounds via `config.json`: `"sounds_enabled": true`
