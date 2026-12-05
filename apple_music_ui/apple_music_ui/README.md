# Music · UI Mockup (pygame)

An Apple Music-style interface mockup built with pygame. Sidebar navigation,
album grid, song list, and a now-playing bar with working playback controls.
Album art is generated procedurally, so no image files are needed.

## Run it

```bash
pip install pygame
python main.py
```

## Controls

| Input        | Action                          |
|--------------|---------------------------------|
| Click        | Sidebar items, albums, songs, transport |
| Mouse wheel  | Scroll the content              |
| Space        | Play / pause                    |
| ← / →        | Previous / next track           |
| Click bar    | Seek in the current track       |
| Esc          | Quit                            |

## Design notes

- Palette: near-black surfaces with one pink-red accent (`#FA2D48`-style).
- Layout: 240px sidebar, scrollable content, 100px player bar pinned to the bottom.
- Everything is drawn in code, so you can restyle colors, sizes, and albums in `main.py`
  (see the `ALBUMS`, `NAV_GROUPS`, and palette constants at the top).
