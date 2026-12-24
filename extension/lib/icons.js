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
    applyLaunchers(name);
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
    restoreLaunchers();
}

// the user picked another icon theme while ours was on: that choice stands, and nothing is put back later
export function forgetIcons() {
    if (kept().query_exists(null))
        kept().delete(null);
    restoreLaunchers();
}

// Snaps (Firefox, Firmware Updater, App Center, Security Center...) name an icon file in their launchers
// (Icon=/snap/firefox/current/default256.png), which no icon theme can replace. While the Aurora icons are on, such a
// launcher gets a copy in ~/.local/share/applications that names the Aurora icon instead; GNOME prefers that copy. Each
// copy carries a marker line, so exactly these are taken away again, and a copy someone made by hand is never touched.
const LAUNCHERS = '/var/lib/snapd/desktop/applications';
const MARK = '# made by gnome-aurora-theme; original Icon=';
// launcher file -> icon name, where the snap's own name is not the icon's
const NAMES = {
    'brave_brave': 'brave-browser',
    'inkscape_inkscape': 'org.inkscape.Inkscape',
    'libreoffice_libreoffice': 'libreoffice-startcenter',
    'libreoffice_writer': 'libreoffice-writer',
    'libreoffice_calc': 'libreoffice-calc',
    'libreoffice_impress': 'libreoffice-impress',
    'libreoffice_draw': 'libreoffice-draw',
    'libreoffice_base': 'libreoffice-base',
    'libreoffice_math': 'libreoffice-math',
    'firmware-updater_firmware-updater-app': 'firmware-updater',
};
const userApps = () => GLib.build_filenamev([GLib.get_user_data_dir(), 'applications']);

function children(path) {
    const dir = Gio.File.new_for_path(path);
    if (dir.query_file_type(Gio.FileQueryInfoFlags.NONE, null) !== Gio.FileType.DIRECTORY)
        return [];
    const list = [];
    const it = dir.enumerate_children('standard::name', Gio.FileQueryInfoFlags.NONE, null);
    for (let info; (info = it.next_file(null));) {
        if (info.get_name().endsWith('.desktop'))
            list.push(dir.get_child(info.get_name()));
    }
    it.close(null);
    return list;
}

const text = file => new TextDecoder().decode(file.load_contents(null)[1]);

function themeIcon(theme, stem, icon) {
    const apps = name => GLib.build_filenamev([GLib.get_system_data_dirs().find(d =>
        GLib.file_test(GLib.build_filenamev([d, 'icons', theme, 'index.theme']), GLib.FileTest.EXISTS)) ?? '/usr/share',
    'icons', theme, 'scalable', 'apps', `${name}.svg`]);
    const candidates = [NAMES[stem], stem.split('_')[0], icon.match(/^\/snap\/([^/]+)\//)?.[1]];
    return candidates.find(c => c && GLib.file_test(apps(c), GLib.FileTest.EXISTS)) ?? null;
}

function applyLaunchers(theme) {
    const target = userApps();
    for (const source of children(LAUNCHERS)) {
        const original = text(source);
        const icon = original.match(/^Icon=(\/.*)$/m)?.[1];
        const name = icon && themeIcon(theme, source.get_basename().replace(/\.desktop$/, ''), icon);
        if (!name)
            continue;
        const copy = Gio.File.new_for_path(GLib.build_filenamev([target, source.get_basename()]));
        const ours = copy.query_exists(null) && text(copy).includes(MARK);
        if (copy.query_exists(null) && !ours)
            continue;               // someone's own copy
        const wanted = original.replace(/^Icon=\/.*$/m, `Icon=${name}`)
            .replace(/^\[Desktop Entry\]$/m, `[Desktop Entry]\n${MARK}${icon}`);
        if (ours && text(copy) === wanted)
            continue;
        GLib.mkdir_with_parents(target, 0o755);
        copy.replace_contents(new TextEncoder().encode(wanted), null, false, Gio.FileCreateFlags.REPLACE_DESTINATION, null);
    }
}

function restoreLaunchers() {
    for (const copy of children(userApps())) {
        if (text(copy).includes(MARK))
            copy.delete(null);
    }
}
