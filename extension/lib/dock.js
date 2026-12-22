// Matches the Dhruva dock (and its right-click menus) to the theme, when that dock is in use.
//
// Dhruva draws its glass from its own settings, so these few keys are changed while the theme is on. The user's
// values are kept in a file first (the Shell may end without disable(), e.g. at log-out) and put back by restore().
import Gio from 'gi://Gio';
import GLib from 'gi://GLib';
import * as Main from 'resource:///org/gnome/shell/ui/main.js';

const UUID = 'dhruva@narkagni';
const LOOK = {
    dark: {
        'blur-tint-color': ['s', '#281e4e'], 'blur-tint-opacity': ['d', 0.82], 'blur-brightness': ['d', 0.55],
        'stroke-color': ['s', '#7ca0ff'], 'stroke-opacity': ['i', 22],
        'grid-icon-color': ['s', '#ffffff'], 'separator-color': ['s', '#ffffff'], 'running-separator-color': ['s', '#ffffff'],
    },
    // the black variant: near-black glass, a faint white edge
    black: {
        'blur-tint-color': ['s', '#08080a'], 'blur-tint-opacity': ['d', 0.84], 'blur-brightness': ['d', 0.45],
        'stroke-color': ['s', '#ffffff'], 'stroke-opacity': ['i', 12],
        'grid-icon-color': ['s', '#ffffff'], 'separator-color': ['s', '#ffffff'], 'running-separator-color': ['s', '#ffffff'],
    },
    // over a bright window the dock must still read as a shape: a deeper lavender, a navy edge and navy glyphs
    light: {
        'blur-tint-color': ['s', '#c6bbea'], 'blur-tint-opacity': ['d', 0.92], 'blur-brightness': ['d', 0.88],
        'stroke-color': ['s', '#3a3480'], 'stroke-opacity': ['i', 28],
        'grid-icon-color': ['s', '#3a3480'], 'separator-color': ['s', '#3a3480'], 'running-separator-color': ['s', '#3a3480'],
    },
};

const backupFile = () => Gio.File.new_for_path(
    GLib.build_filenamev([GLib.get_user_config_dir(), 'gnome-aurora-theme', 'dhruva-before.json']));

function dockSettings() {
    const dock = Main.extensionManager.lookup(UUID)?.stateObj;
    const settings = dock?.getSettings?.() ?? null;
    return settings && Object.keys(LOOK.dark).every(key => settings.settings_schema.has_key(key)) ? settings : null;
}

function readBackup() {
    try {
        return JSON.parse(new TextDecoder().decode(backupFile().load_contents(null)[1]));
    } catch {
        return null;
    }
}

export function applyDock(variant) {
    const settings = dockSettings();
    if (!settings)
        return;
    // a backup from an older version lacks the keys added since: those still hold the user's own values
    const backup = readBackup() ?? {};
    const missing = Object.keys(LOOK.dark).filter(key => !(key in backup));
    if (missing.length) {
        const saved = backup;
        for (const key of missing)
            saved[key] = settings.get_user_value(key)?.print(true) ?? null;      // null: was at its default
        GLib.mkdir_with_parents(backupFile().get_parent().get_path(), 0o700);
        backupFile().replace_contents(new TextEncoder().encode(JSON.stringify(saved, null, 2)), null, false,
            Gio.FileCreateFlags.REPLACE_DESTINATION, null);
    }
    for (const [key, [type, value]] of Object.entries(LOOK[variant]))
        settings.set_value(key, new GLib.Variant(type, value));
}

export function restoreDock() {
    const saved = readBackup();
    const settings = saved && dockSettings();
    if (!settings)
        return;
    for (const [key, text] of Object.entries(saved)) {
        if (text === null)
            settings.reset(key);
        else
            settings.set_value(key, GLib.Variant.parse(settings.settings_schema.get_key(key).get_value_type(), text, null, null));
    }
    Gio.Settings.sync();
    backupFile().delete(null);
}

// Dhruva's stylesheet has white text only; this one is loaded beside it, with stronger selectors
export function dockCss(p) {
    return `
.context-menu-panel .context-menu-header-title, .context-menu-panel .context-menu-action-label { color: ${p.text}; text-shadow: none; }
.context-menu-panel .context-menu-action-btn:hover, .context-menu-panel .context-menu-action-btn:focus { background-color: ${p.cardHover}; }
.context-menu-panel .context-menu-separator-line { background-color: ${p.cardRim}; }
.context-menu-panel .context-menu-thumb-title { color: ${p.text}; background-color: ${p.solid}; }
`;
}
