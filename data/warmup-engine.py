#!/usr/bin/python3
"""Initialize the CPIS pinyin session before the first interactive keystroke."""
import getpass
import time
import dbus

started = time.monotonic()
uid = getpass.getuser() + '#im.module=fcitx5|im.name=sogou-ime-ng-fcitx5-kylin-desktop'
bus = dbus.SessionBus()
engine = None
ready = False
try:
    for attempt in range(10):
        try:
            engine = dbus.Interface(bus.get_object('com.cpis.engine', '/com/cpis/engine',
                                                   introspect=False), 'com.cpis.engine')
            engine.SetMode(uid, 'kb_zh_cn_pc_pinyin_26key', 'zh_cn', timeout=2)
            engine.Clear(uid, timeout=2)
            engine.PushChars(uid, dbus.Array([110, 105], signature='i'), timeout=2)
            candidates, _, composition, _, _ = engine.AcquireResult(uid, timeout=2)
            if candidates and composition:
                ready = True
                break
        except dbus.DBusException:
            pass
        time.sleep(0.2)
finally:
    try:
        if engine is not None:
            engine.Clear(uid, timeout=2)
    except dbus.DBusException:
        pass
print(f'sogou-native: event=startup_warmup ready={int(ready)} elapsed_ms={(time.monotonic()-started)*1000:.0f}', flush=True)
raise SystemExit(0 if ready else 1)
