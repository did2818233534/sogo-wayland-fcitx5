#!/usr/bin/python3
"""Apply or restore the optional Fcitx5 desktop preset."""
import argparse
import json
from pathlib import Path

import dbus


def variants(values):
    return dbus.Dictionary({
        key: variants(value) if isinstance(value, dict) else dbus.String(value, variant_level=1)
        for key, value in values.items()
    }, signature='sv', variant_level=1)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action', choices=['apply', 'restore'])
    args = parser.parse_args()
    backup = Path.home() / '.local/state/sogo-wayland-fcitx5/input-settings.json'
    controller = dbus.Interface(dbus.SessionBus().get_object('org.fcitx.Fcitx5', '/controller'),
                                'org.fcitx.Fcitx.Controller1')
    uri = 'fcitx://config/global'
    config, _ = controller.GetConfig(uri)
    preset = {
        'Hotkey': {
            'TriggerKeys': {'0': 'Control+space', '1': 'Zenkaku_Hankaku'},
            'AltTriggerKeys': '',
            'EnumerateWithTriggerKeys': 'True',
            'PrevPage': {'0': 'comma'},
            'NextPage': {'0': 'period'},
            'PrevCandidate': {'0': 'Left', '1': 'Up'},
            'NextCandidate': {'0': 'Right', '1': 'Down'},
        },
        'Behavior': {'DefaultPageSize': '5', 'PreloadInputMethod': 'True',
                     'ShareInputState': 'No', 'PreeditEnabledByDefault': 'True'},
    }
    if args.action == 'restore':
        preset = json.loads(backup.read_text())
    elif not backup.exists():
        original = {section: {key: config[section][key] for key in fields}
                    for section, fields in preset.items()}
        backup.parent.mkdir(parents=True, exist_ok=True)
        with backup.open('x') as stream:
            json.dump(original, stream, indent=2)
    for section, fields in preset.items():
        config[section].update(variants(fields))
    controller.SetConfig(uri, config)
    actual, _ = controller.GetConfig(uri)
    for section, fields in preset.items():
        for key, value in fields.items():
            if actual[section][key] != value:
                raise SystemExit(f'Check Fcitx5 setting {section}/{key}. Backup: {backup}')
    if args.action == 'restore':
        backup.unlink()
    print('Fcitx5 settings:', args.action)


if __name__ == '__main__':
    main()
