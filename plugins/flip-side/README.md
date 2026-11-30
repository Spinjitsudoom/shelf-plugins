# The Flip Side

Open an album or playlist with thunder, lightning and an upside-down flip.

## Using it

- **Albums:** open an album's menu and choose **Play with the effect**. The album starts playing,
  its screen opens, and the effect plays over it, then fades away.
- **Playlists:** open a playlist's menu and choose **Open with the effect**. The playlist opens
  and the effect plays over it. Plugins can't see a playlist's songs, so press Play on it
  yourself. You can do that while the effect is still playing: taps go straight through it.
- **Effects:**
  - **Storm:** a storm rolls in over Shelf and lightning strikes, shaking the screen.
  - **Flip:** Shelf's screen flickers, then turns upside down into a red world.
  - **Storm then flip:** both.

  Each ends with the title in lights and is over in about six seconds. Its ✕ ends it sooner.
- **Choosing an effect:** pick your default in Settings → Plugins. To give one album or playlist
  its own effect, choose **Choose an effect…** in its menu.
- **Sound:** the thunder is made on your device, and you can turn it off in Settings → Plugins.
- **Reduced motion:** if your device asks for reduced motion, only the title fades in and out.
- **Older Shelf apps:** Shelf before 2.1 can't play effects over its own screens, so it opens the
  effect page instead.

## A title font

The title uses a serif font from your system. To use a different font, put it at
`pages/title.woff2`.

## Trying it

1. Copy this folder, without `docs/`, `mockups/` and `.git/`, into `plugins-dev/flip-side/` in
   Shelf's data folder (`~/.local/share/shelf/plugins-dev/` on Linux).
2. Turn on Admin → Plugins → Developer mode, then turn the plugin on there and in
   Settings → Plugins.
3. Run the tests with `python -m pytest tests`, and the store check with
   `python -m shelf.plugins.check .`.
