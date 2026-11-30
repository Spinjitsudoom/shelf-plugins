"""The Flip Side: open an album or playlist with thunder, lightning and an upside-down flip.

- album menus: "Play with the effect" plays the album, opens it and plays the effect over it
- playlist menus: "Open with the effect" opens the playlist and plays the effect over it (plugins
  can't read a playlist's songs, so the person presses Play on Shelf's own screen)
- both: "Choose an effect…" opens the full page, where an effect is set for that one item
- the pages ask GET /now what to show, and POST /effect sets an effect for one album or playlist

The effect is an overlay (toolkit 1.1): it plays over Shelf's own screen, taps go through it, and
it fades away by itself. A Shelf from before 1.1 drops the overlay and opens the full page instead.

What the menu entry was used on is kept as a snapshot under "now" in this person's storage,
so the pages never have to look it up again.
"""

from shelf.plugins import Plugin

plugin = Plugin()

EFFECTS = ("Storm", "Flip", "Storm then flip")
KINDS = ("album", "playlist")


def _cover(album_id, version) -> str | None:
    return f"/api/albums/{album_id}/cover?size=600&v={version}" if version else None


def _effect_for(ctx, kind, item_id) -> tuple[str, bool]:
    """The effect this person set for the item (if it's still a real one), else their default."""
    own = (ctx.store.get("effects") or {}).get(f"{kind}:{item_id}")
    return (own, True) if own in EFFECTS else (ctx.settings["effect"], False)


def _keep_album(ctx, album) -> list:
    """Keep the album as "now" for the pages, and hand back its songs."""
    full = ctx.library.album(album["id"], tracks=True) or album
    tracks = full.get("tracks") or []
    cover = _cover(album["id"], full.get("cover"))
    ctx.store.set("now", {
        "kind": "album", "id": album["id"], "title": full.get("title", ""), "subtitle": full.get("artist", ""),
        "covers": [cover] if cover else [],
        "songs": [{"title": t["title"], "duration": t.get("duration")} for t in tracks],
        "count": len(tracks),
    })
    return tracks


def _keep_playlist(ctx, playlist) -> None:
    n = int(playlist.get("trackCount") or 0)
    covers = [_cover(c.get("albumId"), c.get("cover")) for c in playlist.get("covers") or []]
    ctx.store.set("now", {
        "kind": "playlist", "id": playlist["id"], "title": playlist.get("name", ""),
        "subtitle": "1 song" if n == 1 else f"{n} songs",
        "covers": [c for c in covers if c], "songs": [], "count": n,
    })


@plugin.menu_action("Play with the effect", on="album")
def play_album(ctx, album):
    tracks = _keep_album(ctx, album)
    return {"songs": [t["id"] for t in tracks], "open": {"album": album["id"]},
            "overlay": "overlay.html", "page": "index.html"}


@plugin.menu_action("Open with the effect", on="playlist")
def open_playlist(ctx, playlist):
    _keep_playlist(ctx, playlist)
    return {"open": {"playlist": playlist["id"]}, "overlay": "overlay.html", "page": "index.html"}


@plugin.menu_action("Choose an effect…", on="album")
def choose_album(ctx, album):
    _keep_album(ctx, album)
    return {"page": "index.html"}


@plugin.menu_action("Choose an effect…", on="playlist")
def choose_playlist(ctx, playlist):
    _keep_playlist(ctx, playlist)
    return {"page": "index.html"}


@plugin.route("GET", "/now")
def now(ctx, request):
    picked = ctx.store.get("now")
    if not picked:
        return {"kind": None, "effect": ctx.settings["effect"], "sounds": bool(ctx.settings["sounds"])}
    effect, own = _effect_for(ctx, picked["kind"], picked["id"])
    return {**picked, "effect": effect, "own": own, "sounds": bool(ctx.settings["sounds"])}


@plugin.route("POST", "/effect")
def set_effect(ctx, request):
    body = request.get("json")
    if not isinstance(body, dict):
        return {"error": "Send {kind, id, effect}"}
    kind, item_id, effect = body.get("kind"), body.get("id"), body.get("effect")
    if kind not in KINDS:
        return {"error": "kind is album or playlist"}
    if not isinstance(item_id, int) or isinstance(item_id, bool):
        return {"error": "id is a number"}
    if effect is not None and effect not in EFFECTS:
        return {"error": f"effect is one of {', '.join(EFFECTS)}, or null for your default"}
    effects = dict(ctx.store.get("effects") or {})
    if effect is None:
        effects.pop(f"{kind}:{item_id}", None)
    else:
        effects[f"{kind}:{item_id}"] = effect
    ctx.store.set("effects", effects)
    return {"ok": True, "effect": _effect_for(ctx, kind, item_id)[0]}
