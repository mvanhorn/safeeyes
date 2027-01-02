import json

from safeeyes import utility
from safeeyes.configuration import Config


def test_load_sparse_plugin_overrides(tmp_path, monkeypatch):
    system = utility.load_json(utility.SYSTEM_CONFIG_FILE_PATH)
    config_path = tmp_path / "safeeyes.json"
    plugins_dir = tmp_path / "user_plugins"
    monkeypatch.setattr(utility, "CONFIG_FILE_PATH", str(config_path))
    monkeypatch.setattr(utility, "USER_PLUGINS_DIR", str(plugins_dir))
    monkeypatch.setattr(utility, "is_flatpak", lambda: True)

    directory = plugins_dir / "custom"
    directory.mkdir(parents=True)
    (directory / "plugin.py").touch()
    manifest = {"meta": {"version": "1.0"}, "settings": []}
    (directory / "config.json").write_text(json.dumps(manifest))

    overrides = [
        {"id": "notification", "enabled": False},
        {
            "id": "audiblealert",
            "version": "0.0.4",
            "settings": {"pre_break_alert": False},
        },
        {"id": "custom", "version": "1.0"},
    ]
    for user in (
        {"meta": system["meta"], "plugins": overrides},
        {"meta": system["meta"]},
    ):
        original = json.dumps(user)
        config_path.write_text(original)
        for _ in range(2):
            plugins = {p["id"]: p for p in Config.load().get("plugins")}
            assert set(plugins) == {p["id"] for p in system["plugins"]} | {"custom"}
            assert plugins["notification"]["enabled"] is ("plugins" not in user)
            assert plugins["custom"]["enabled"] is False
            assert plugins["audiblealert"]["enabled"] is True
            assert plugins["audiblealert"]["version"] == "0.0.4"
            assert plugins["audiblealert"]["settings"]["volume"] == 100
            assert plugins["audiblealert"]["settings"]["pre_break_alert"] is (
                "plugins" not in user
            )
            assert config_path.read_text() == original
