// The Shell, the dock, apps, icons and the wallpaper always follow the system light/dark style, so they never disagree.
// "Aurora-Light" or "Aurora-Dark" picked as the Shell theme in Tweaks (the User Themes extension's `name`) is only a
// shortcut: at the moment it is picked it switches the system style to match. A name left set from before does not
// hold anything. The package ships both names as theme folders so Tweaks lists them; their stylesheet is only plain
// Yaru, for when this extension is off.
import Gio from 'gi://Gio';

import * as Main from 'resource:///org/gnome/shell/ui/main.js';

const SCHEMA = 'org.gnome.shell.extensions.user-theme';
const UUID = 'user-theme@gnome-shell-extensions.gcampax.github.com';
const SCHEMES = {'Aurora-Light': 'prefer-light', 'Aurora-Dark': 'prefer-dark'};

// the schema comes with the User Themes extension, which may be installed for this person only
function userThemeSettings() {
    let schema = Gio.SettingsSchemaSource.get_default()?.lookup(SCHEMA, true);
    if (!schema) {
        const dir = Main.extensionManager.lookup(UUID)?.dir?.get_child('schemas');
        if (dir?.query_exists(null)) {
            const source = Gio.SettingsSchemaSource.new_from_directory(dir.get_path(),
                Gio.SettingsSchemaSource.get_default(), false);
            schema = source.lookup(SCHEMA, false);
        }
    }
    return schema ? new Gio.Settings({settings_schema: schema}) : null;
}

export class ShellThemeChoice {
    enable() {
        this._connect();
        // User Themes may be installed or start after this extension
        Main.extensionManager.connectObject('extension-state-changed', (_m, ext) => {
            if (ext.uuid === UUID && !this._settings)
                this._connect();
        }, this);
    }

    _connect() {
        this._settings = userThemeSettings();
        this._settings?.connectObject('changed::name', () => this._picked(), this);
    }

    // only a fresh pick in Tweaks switches the system style; the Shell then follows it like everything else
    _picked() {
        const scheme = SCHEMES[this._settings?.get_string('name')];
        if (!scheme)
            return;
        const iface = new Gio.Settings({schema_id: 'org.gnome.desktop.interface'});
        if (iface.get_string('color-scheme') !== scheme)
            iface.set_string('color-scheme', scheme);
    }

    disable() {
        Main.extensionManager.disconnectObject(this);
        this._settings?.disconnectObject(this);
        this._settings = null;
    }
}
