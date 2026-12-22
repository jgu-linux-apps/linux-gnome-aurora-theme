#!/usr/bin/env python3
"""A pretend music player on the session bus (MPRIS), so the Shell shows its media card. Test use only."""
from gi.repository import Gio, GLib

XML = """<node>
<interface name="org.mpris.MediaPlayer2">
  <property name="Identity" type="s" access="read"/><property name="DesktopEntry" type="s" access="read"/>
  <property name="CanQuit" type="b" access="read"/><property name="CanRaise" type="b" access="read"/>
  <property name="HasTrackList" type="b" access="read"/>
  <property name="SupportedUriSchemes" type="as" access="read"/><property name="SupportedMimeTypes" type="as" access="read"/>
  <method name="Raise"/><method name="Quit"/>
</interface>
<interface name="org.mpris.MediaPlayer2.Player">
  <property name="PlaybackStatus" type="s" access="read"/><property name="Metadata" type="a{sv}" access="read"/>
  <property name="CanGoNext" type="b" access="read"/><property name="CanGoPrevious" type="b" access="read"/>
  <property name="CanPlay" type="b" access="read"/><property name="CanPause" type="b" access="read"/>
  <property name="CanControl" type="b" access="read"/><property name="CanSeek" type="b" access="read"/>
  <property name="Position" type="x" access="read"/><property name="Rate" type="d" access="read"/>
  <method name="PlayPause"/><method name="Play"/><method name="Pause"/><method name="Next"/><method name="Previous"/>
</interface></node>"""

PROPS = {
    'Identity': GLib.Variant('s', 'Music Player'), 'DesktopEntry': GLib.Variant('s', 'org.gnome.Nautilus'),
    'CanQuit': GLib.Variant('b', False), 'CanRaise': GLib.Variant('b', False), 'HasTrackList': GLib.Variant('b', False),
    'SupportedUriSchemes': GLib.Variant('as', []), 'SupportedMimeTypes': GLib.Variant('as', []),
    'PlaybackStatus': GLib.Variant('s', 'Playing'),
    'Metadata': GLib.Variant('a{sv}', {'mpris:trackid': GLib.Variant('o', '/test/track/1'),
                                       'xesam:title': GLib.Variant('s', 'Northern Lights'),
                                       'xesam:artist': GLib.Variant('as', ['Aurora Test Band']),
                                       'mpris:length': GLib.Variant('x', 240_000_000)}),
    'CanGoNext': GLib.Variant('b', True), 'CanGoPrevious': GLib.Variant('b', True), 'CanPlay': GLib.Variant('b', True),
    'CanPause': GLib.Variant('b', True), 'CanControl': GLib.Variant('b', True), 'CanSeek': GLib.Variant('b', False),
    'Position': GLib.Variant('x', 60_000_000), 'Rate': GLib.Variant('d', 1.0),
}

def on_bus(connection, _name):
    for interface in Gio.DBusNodeInfo.new_for_xml(XML).interfaces:
        connection.register_object('/org/mpris/MediaPlayer2', interface,
                                   lambda c, s, p, i, m, a, inv: inv.return_value(None),
                                   lambda c, s, p, i, prop: PROPS[prop], None)

Gio.bus_own_name(Gio.BusType.SESSION, 'org.mpris.MediaPlayer2.auroratest', Gio.BusNameOwnerFlags.NONE, on_bus, None, None)
GLib.MainLoop().run()
