// The Aurora look inside applications.
//
// GTK 4 / libadwaita apps read ~/.config/gtk-4.0/gtk.css: ours only imports the stylesheet of this extension.
// GTK 3 apps take a theme by name: Aurora, Aurora-dark and Aurora-black are made from the installed Yaru-purple, recoloured.
// What was there before is moved aside and put back by restoreApps().
import Gio from 'gi://Gio';
import GLib from 'gi://GLib';
import * as Config from 'resource:///org/gnome/shell/misc/config.js';

import {recolorAll} from './recolor.js';

const MARK = '/* made by gnome-aurora-theme */';
const BASE = '/usr/share/themes/Yaru-purple';
const NONE = Gio.FileQueryInfoFlags.NOFOLLOW_SYMLINKS;

const at = (...parts) => Gio.File.new_for_path(GLib.build_filenamev(parts));
const exists = file => {
    try {
        file.query_info('standard::type', NONE, null);      // true for a dangling link too
        return true;
    } catch {
        return false;
    }
};
const read = file => new TextDecoder().decode(file.load_contents(null)[1]);
const write = (file, text) => {
    GLib.mkdir_with_parents(file.get_parent().get_path(), 0o755);
    file.replace_contents(new TextEncoder().encode(text), null, false, Gio.FileCreateFlags.REPLACE_DESTINATION, null);
};

const gtk4Css = () => at(GLib.get_user_config_dir(), 'gtk-4.0', 'gtk.css');
const keptCss = () => at(GLib.get_user_config_dir(), 'gnome-aurora-theme', 'gtk-4.0-gtk.css-before');
const keptTheme = () => at(GLib.get_user_config_dir(), 'gnome-aurora-theme', 'gtk-theme-before');
const isOurs = file => {
    try {
        return read(file).startsWith(MARK);
    } catch {
        return false;
    }
};

// GTK blurs what is behind a window only through the compositor's background effect (Wayland ext-background-effect),
// which GNOME 51's Mutter brings together with GTK 4.24. Without it a see-through window would only show the windows
// behind it, sharp, so on GNOME 50 the glass of apps is a little more solid (gtk-4-frost.css); the Shell's own glass
// keeps its blur.
const COMPOSITOR_BLUR = parseInt(Config.PACKAGE_VERSION) >= 51;

function applyGtk4(extensionPath, variant, blur) {
    const css = gtk4Css();
    if (exists(css) && !isOurs(css)) {
        GLib.mkdir_with_parents(keptCss().get_parent().get_path(), 0o700);
        css.move(keptCss(), Gio.FileCopyFlags.NOFOLLOW_SYMLINKS | Gio.FileCopyFlags.OVERWRITE, null, null);
    }
    const sheet = name => `@import url("${at(extensionPath, 'gtk', name).get_uri()}");\n`;
    // the black variant: its own named colours, and its colours laid over the dark ones of gtk-4.css
    const black = variant === 'black';
    const text = `${MARK}\n${sheet(`colors-${variant}.css`)}${sheet('gtk-4.css')}${black ? sheet('gtk-4-black.css') : ''}` +
        `${blur ? '' : sheet('gtk-4-solid.css')}${blur || !black ? '' : sheet('gtk-4-black-solid.css')}` +
        `${blur && !COMPOSITOR_BLUR ? sheet('gtk-4-frost.css') + (black ? sheet('gtk-4-black-frost.css') : '') : ''}`;
    if (!isOurs(css) || read(css) !== text)                 // apps reload their style on every change
        write(css, text);
}

function makeGtk3(name, tone) {
    const dark = tone !== 'light';
    const from = at(BASE, 'gtk-3.0', 'gtk.gresource');
    if (!from.query_exists(null))
        return false;
    const resource = Gio.Resource.load(from.get_path());
    const path = `/com/ubuntu/themes/Yaru-purple/3.0/gtk${dark ? '-dark' : ''}.css`;
    const css = new TextDecoder().decode(resource.lookup_data(path, Gio.ResourceLookupFlags.NONE).get_data());
    const dir = GLib.build_filenamev([GLib.get_user_data_dir(), 'themes', name]);
    write(at(dir, 'gtk-3.0', 'gtk.css'), `${MARK}\n${recolorAll(css, tone)}`);
    write(at(dir, 'index.theme'), `[Desktop Entry]\nType=X-GNOME-Metatheme\nName=${name}\n\n[X-GNOME-Metatheme]\nGtkTheme=${name}\n`);
    const link = at(dir, 'gtk-3.0', 'gtk.gresource');       // the pictures the stylesheet uses
    if (!exists(link))
        link.make_symbolic_link(from.get_path(), null);
    return true;
}


export function applyApps(extensionPath, variant, blur = true) {
    applyGtk4(extensionPath, variant, blur);
    const name = {dark: 'Aurora-dark', black: 'Aurora-black'}[variant] ?? 'Aurora';
    if (!makeGtk3(name, variant))
        return;
    const settings = new Gio.Settings({schema_id: 'org.gnome.desktop.interface'});
    const now = settings.get_string('gtk-theme');
    if (!now.startsWith('Aurora'))      // the newest choice of the user is what comes back
        write(keptTheme(), now);
    if (now !== name)
        settings.set_string('gtk-theme', name);
}

export function restoreApps() {
    const css = gtk4Css();
    if (isOurs(css)) {
        css.delete(null);
        if (exists(keptCss()))
            keptCss().move(css, Gio.FileCopyFlags.NOFOLLOW_SYMLINKS, null, null);
    }
    if (keptTheme().query_exists(null)) {
        const settings = new Gio.Settings({schema_id: 'org.gnome.desktop.interface'});
        if (settings.get_string('gtk-theme').startsWith('Aurora'))
            settings.set_string('gtk-theme', read(keptTheme()));
        keptTheme().delete(null);
        Gio.Settings.sync();
    }
}
