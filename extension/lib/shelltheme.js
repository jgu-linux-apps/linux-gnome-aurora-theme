// "Aurora-Light" or "Aurora-Dark" picked as the Shell theme in Tweaks (the User Themes extension's `name`)
// keeps the Shell and the dock in that variant. Anything else, the default included, leaves the light/dark choice
// to the system style, as before. The package ships both names as theme folders so Tweaks lists them; their
// stylesheet is only plain Yaru, for when this extension is off.
import Gio from 'gi://Gio';

import * as Main from 'resource:///org/gnome/shell/ui/main.js';

const SCHEMA = 'org.gnome.shell.extensions.user-theme';
const UUID = 'user-theme@gnome-shell-extensions.gcampax.github.com';
const NAMES = {'Aurora-Light': 'light', 'Aurora-Dark': 'dark'};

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
    // onChange runs when the forced variant changes
    enable(onChange) {
        this._onChange = onChange;
        this._connect();
        // User Themes may be installed or start after this extension
        Main.extensionManager.connectObject('extension-state-changed', (_m, ext) => {
            if (ext.uuid === UUID && !this._settings && this._connect())
                this._onChange();
        }, this);
    }

    _connect() {
        this._settings = userThemeSettings();
        this._settings?.connectObject('changed::name', () => this._onChange(), this);
        return Boolean(this._settings);
    }

    disable() {
        Main.extensionManager.disconnectObject(this);
        this._settings?.disconnectObject(this);
        this._settings = null;
        this._onChange = null;
    }

    // 'light', 'dark' or null (follow the system style)
    get forced() {
        return NAMES[this._settings?.get_string('name')] ?? null;
    }
}
