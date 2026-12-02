from pathlib import Path
from urllib.parse import urlparse

import yaml
from loyalty_radar.sources import combine_packs, list_packs


def test_replacement_feeds_are_enabled_and_legacy_compatible():
    sources, _ = combine_packs(["core"])
    root = Path(__file__).resolve().parents[1]
    registry = root / "plugins/loyalty-radar/skills/loyalty-radar/references/sources.yaml"
    legacy = {s["id"]: s for s in yaml.safe_load(registry.read_text(encoding="utf-8"))["sources"]}
    by_id = {s["id"]: s for s in sources}
    for source_id in ("milelion", "frequent-flyer-bonuses", "live-from-a-lounge"):
        source = by_id[source_id]
        assert source["enabled"] and source["priority"] == "P1"
        assert source["fetch_method"] == "rss" and source["language"] == "en"
        assert source["url"] == legacy[source_id]["url"]


def test_builtin_sources_do_not_collect_retired_flyert():
    sources, _ = combine_packs(pack.pack_id for pack in list_packs())
    assert sources
    assert not [source["id"] for source in sources if
                (urlparse(source["url"]).hostname or "").endswith("flyert.com")]


def test_legacy_registry_does_not_reintroduce_retired_sources():
    root = Path(__file__).resolve().parents[1]
    registry = root / "plugins/loyalty-radar/skills/loyalty-radar/references/sources.yaml"
    sources = yaml.safe_load(registry.read_text(encoding="utf-8"))["sources"]
    assert not [source["id"] for source in sources if
                (urlparse(source["url"]).hostname or "").endswith("flyert.com")]
