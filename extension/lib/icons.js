// Aurora icons that follow light and dark.
//
// The icon theme is a GNOME setting (org.gnome.desktop.interface icon-theme). While this is on it is
// Aurora-Icons-Dark or Aurora-Icons-Light, whichever matches the Shell's light/dark style. The theme chosen
// before is kept in ~/.config/gnome-aurora-theme/icon-theme-before and put back by restoreIcons().
// Nothing happens when the Aurora icon themes are not installed.
import Gio from 'gi://Gio';
import GLib from 'gi://GLib';

const PREFIX = 'Aurora-Icons-';
const kept = () => Gio.File.new_for_path(GLib.build_filenamev([GLib.get_user_config_dir(), 'gnome-aurora-theme', 'icon-theme-before']));
const iface = () => new Gio.Settings({schema_id: 'org.gnome.desktop.interface'});

export const isAuroraIcons = name => name.startsWith(PREFIX);

function installed(name) {
    const dirs = [GLib.get_user_data_dir(), ...GLib.get_system_data_dirs()];
    return dirs.some(d => GLib.file_test(GLib.build_filenamev([d, 'icons', name, 'index.theme']), GLib.FileTest.EXISTS));
}

export function applyIcons(variant) {
    const name = `${PREFIX}${variant === 'light' ? 'Light' : 'Dark'}`;
    if (!installed(name))
        return;
    const settings = iface();
    const now = settings.get_string('icon-theme');
    if (!isAuroraIcons(now)) {          // the newest choice of the user is what comes back
        GLib.mkdir_with_parents(kept().get_parent().get_path(), 0o700);
        kept().replace_contents(new TextEncoder().encode(now), null, false, Gio.FileCreateFlags.REPLACE_DESTINATION, null);
    }
    if (now !== name)
        settings.set_string('icon-theme', name);
}

export function restoreIcons() {
    if (!kept().query_exists(null))
        return;
    const before = new TextDecoder().decode(kept().load_contents(null)[1]).trim();
    const settings = iface();
    if (before && isAuroraIcons(settings.get_string('icon-theme')))
        settings.set_string('icon-theme', before);
    kept().delete(null);
    Gio.Settings.sync();
}

// the user picked another icon theme while ours was on: that choice stands, and nothing is put back later
export function forgetIcons() {
    if (kept().query_exists(null))
        kept().delete(null);
}
