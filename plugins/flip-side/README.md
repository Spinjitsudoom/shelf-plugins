# The Flip Side

Open an album or playlist with thunder, lightning and an upside-down flip.

## Using it

- **Albums:** open an album's menu and choose **Play with the effect**. The album starts playing
  and its title, cover and songs are revealed with your effect.
- **Playlists:** open a playlist's menu and choose **Open with the effect**. Its name, cover and
  song count are revealed. Plugins can't see a playlist's songs, so press play on it yourself.
- **Effects:**
  - **Storm:** a lightning strike that shakes the screen.
  - **Flip:** the lights flicker and the screen turns upside down into a red world.
  - **Storm then flip:** both.
- **Choosing an effect:** pick your default in Settings → Plugins. To give one album or playlist
  its own effect, use the row at the bottom of the effect page.
- **Sound:** the thunder is made in your browser, and you can turn it off in Settings → Plugins.
  Some browsers only allow sound after a tap, so the page shows 🔊 when it needs one.
- **Reduced motion:** if your device asks for reduced motion, the page fades in instead of
  flashing, shaking or turning.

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
