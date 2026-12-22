#!/usr/bin/env python3
"""An old style X11 tray icon (XEmbed) with see-through corners, as Chrome or Electron apps still make. Test use only.
Run with GDK_BACKEND=x11; argv[1] is the picture."""
import sys
import gi
gi.require_version('Gtk', '3.0')
from gi.repository import Gtk  # noqa: E402

icon = Gtk.StatusIcon.new_from_file(sys.argv[1])
icon.set_title('xembed-test')
Gtk.main()
