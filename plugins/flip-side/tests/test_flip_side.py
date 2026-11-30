"""Run with: python -m pytest tests (from the plugin's folder, with Shelf installed)."""

from pathlib import Path

from shelf.plugins.testing import fake_context, load, song

plugin = load(Path(__file__).parent.parent)

TRACKS = [song(1, "Atmosphere", "Joy Division", album_id=7), song(2, "Isolation", "Joy Division", album_id=7)]
ALBUM = {"id": 7, "title": "Closer", "artist": "Joy Division", "cover": "abc", "trackCount": 2}
PLAYLIST = {"id": 3, "name": "Night drive", "trackCount": 12,
            "covers": [{"albumId": 7, "cover": "abc"}, {"albumId": 9, "cover": "def"}]}


def ctx_with(album=ALBUM, tracks=TRACKS, **kw):
    ctx = fake_context(plugin=plugin, songs=TRACKS, **kw)
    ctx.library._lib.album = lambda album_id, tracks_=True, **_: (
        {**album, "tracks": tracks} if album and album_id == album["id"] else None)
    return ctx


def now(ctx):
    return plugin.call("route", "GET /now", ctx, {"method": "GET", "query": {}, "json": None})


def set_effect(ctx, body):
    return plugin.call("route", "POST /effect", ctx, {"method": "POST", "query": {}, "json": body})


def test_settings_defaults():
    assert fake_context(plugin=plugin).settings == {"effect": "Storm then flip", "sounds": True}


def test_album_entry_plays_opens_the_album_and_overlays_it():
    assert plugin.call("menu_action", "play_album", ctx_with(), ALBUM) == {
        "songs": [1, 2], "open": {"album": 7}, "overlay": "overlay.html", "page": "index.html"}


def test_album_snapshot():
    ctx = ctx_with()
    plugin.call("menu_action", "play_album", ctx, ALBUM)
    got = now(ctx)
    assert got["kind"] == "album" and got["id"] == 7
    assert got["title"] == "Closer" and got["subtitle"] == "Joy Division"
    assert got["covers"] == ["/api/albums/7/cover?size=600&v=abc"]
    assert got["songs"] == [{"title": "Atmosphere", "duration": 200.0}, {"title": "Isolation", "duration": 200.0}]
    assert got["count"] == 2
    assert got["effect"] == "Storm then flip" and got["sounds"] is True and got["own"] is False


def test_album_without_tracks_or_cover():
    bare = {**ALBUM, "cover": None}
    ctx = ctx_with(album=bare, tracks=[])
    assert plugin.call("menu_action", "play_album", ctx, bare)["songs"] == []
    got = now(ctx)
    assert got["covers"] == [] and got["songs"] == [] and got["count"] == 0


def test_playlist_entry_opens_the_playlist_and_overlays_it():
    ctx = ctx_with()
    assert plugin.call("menu_action", "open_playlist", ctx, PLAYLIST) == {
        "open": {"playlist": 3}, "overlay": "overlay.html", "page": "index.html"}
    got = now(ctx)
    assert got["kind"] == "playlist" and got["title"] == "Night drive" and got["subtitle"] == "12 songs"
    assert got["covers"] == ["/api/albums/7/cover?size=600&v=abc", "/api/albums/9/cover?size=600&v=def"]
    assert got["songs"] == [] and got["count"] == 12


def test_playlist_with_one_song_and_no_covers():
    ctx = ctx_with()
    plugin.call("menu_action", "open_playlist", ctx, {"id": 4, "name": "Solo", "trackCount": 1})
    got = now(ctx)
    assert got["subtitle"] == "1 song" and got["covers"] == []


def test_now_nothing_picked():
    ctx = ctx_with(settings={"effect": "Flip", "sounds": False})
    assert now(ctx) == {"kind": None, "effect": "Flip", "sounds": False}


def test_now_uses_item_effect_then_default():
    ctx = ctx_with()
    plugin.call("menu_action", "play_album", ctx, ALBUM)
    assert set_effect(ctx, {"kind": "album", "id": 7, "effect": "Flip"}) == {"ok": True, "effect": "Flip"}
    assert now(ctx)["effect"] == "Flip" and now(ctx)["own"] is True
    assert set_effect(ctx, {"kind": "album", "id": 7, "effect": None}) == {"ok": True, "effect": "Storm then flip"}
    assert now(ctx)["effect"] == "Storm then flip" and now(ctx)["own"] is False


def test_item_effects_are_kept_apart():
    ctx = ctx_with()
    set_effect(ctx, {"kind": "album", "id": 3, "effect": "Storm"})
    plugin.call("menu_action", "open_playlist", ctx, PLAYLIST)  # playlist 3, not album 3
    assert now(ctx)["effect"] == "Storm then flip"


def test_now_ignores_invalid_stored_effect():
    ctx = ctx_with()
    plugin.call("menu_action", "play_album", ctx, ALBUM)
    ctx.store.set("effects", {"album:7": "Disco"})
    assert now(ctx)["effect"] == "Storm then flip" and now(ctx)["own"] is False


def test_effect_rejects_bad_input():
    ctx = ctx_with()
    for body in [{"kind": "song", "id": 1, "effect": "Flip"}, {"kind": "album", "id": 7, "effect": "Disco"},
                 {"kind": "album", "id": "7", "effect": "Flip"}, {"kind": "album", "effect": "Flip"},
                 {"kind": "album", "id": True, "effect": "Flip"}, None]:
        assert "error" in set_effect(ctx, body), body
    assert ctx.store.get("effects") in (None, {})


def test_choose_entries_keep_the_item_and_open_the_full_page():
    ctx = ctx_with()
    assert plugin.call("menu_action", "choose_album", ctx, ALBUM) == {"page": "index.html"}
    assert now(ctx)["kind"] == "album" and now(ctx)["count"] == 2
    assert plugin.call("menu_action", "choose_playlist", ctx, PLAYLIST) == {"page": "index.html"}
    assert now(ctx)["kind"] == "playlist" and now(ctx)["id"] == 3


def test_answers_survive_shelfs_checks():
    """What Shelf keeps of each answer (toolkit 1.1): overlay and open aren't dropped."""
    from shelf.plugins import seams

    class Lib:
        def song(self, i):
            return {"id": i}

    a = seams.action_answer(Lib(), plugin.call("menu_action", "open_playlist", ctx_with(), PLAYLIST))
    assert a == {"open": {"playlist": 3}, "overlay": "overlay.html", "page": "index.html"}
