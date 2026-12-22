// Old X11 tray icons (XEmbed, e.g. Chrome or Electron apps without StatusNotifier) cannot be see-through: the
// AppIndicator extension paints the panel colour behind them, read once when its tray starts. After a light/dark
// switch the icons would keep the old colour as a square around them, so the tray is started again with the new one.

import Gio from 'gi://Gio';
import GLib from 'gi://GLib';
import GObject from 'gi://GObject';
import Shell from 'gi://Shell';
import * as Main from 'resource:///org/gnome/shell/ui/main.js';
import {ExtensionState} from 'resource:///org/gnome/shell/misc/extensionUtils.js';

const APPINDICATOR = 'ubuntu-appindicators@ubuntu.com';
const SETTLE_MS = 400;      // the panel takes its new style on the next frames after the theme is loaded

Gio._promisify(Shell.Screenshot.prototype, 'pick_color');

export class LegacyTray {
    enable() {
        this._colour = null;
        // the panel is see-through in the overview and on the lock screen: wait until it is back
        Main.overview.connectObject('hidden', () => this.schedule(), this);
        Main.sessionMode.connectObject('updated', () => this.schedule(), this);
        this.schedule();
        // at login the panel blur may still be on its way: look once more when all is drawn
        this._lateId = GLib.timeout_add_seconds(GLib.PRIORITY_DEFAULT, 3, () => {
            this._lateId = 0;
            this.schedule();
            return GLib.SOURCE_REMOVE;
        });
    }

    disable() {
        Main.overview.disconnectObject(this);
        Main.sessionMode.disconnectObject(this);
        if (this._lateId)
            GLib.source_remove(this._lateId);
        this._lateId = 0;
        if (this._timeoutId)
            GLib.source_remove(this._timeoutId);
        this._timeoutId = 0;
    }

    // once our theme is gone the icons should take the stock panel colour again (no timer may outlive disable)
    refreshNow() {
        this._refresh().catch(e => console.error(`Aurora Theme: tray: ${e}`));
    }

    schedule() {
        if (this._timeoutId)
            GLib.source_remove(this._timeoutId);
        this._timeoutId = GLib.timeout_add(GLib.PRIORITY_DEFAULT, SETTLE_MS, () => {
            this._timeoutId = 0;
            this._refresh().catch(e => console.error(`Aurora Theme: tray: ${e}`));
            return GLib.SOURCE_REMOVE;
        });
    }

    async _refresh() {
        if (Main.sessionMode.isLocked || Main.overview.visible)
            return;
        const extension = Main.extensionManager.lookup(APPINDICATOR);
        if (extension?.state !== ExtensionState.ACTIVE)
            return;
        if (Main.panel.get_theme_node().get_background_color().alpha < 128)
            return;
        // the panel is glass: the colour seen on screen is its tint over the blurred wallpaper, not the tint alone
        const colour = await this._seen();
        if (!colour)
            return;
        const key = `rgb(${colour.red}, ${colour.green}, ${colour.blue})`;
        // the same module the extension uses (one module per URL), so initialize() hands back its own manager
        const {TrayIconsManager} = await import(extension.dir.get_child('trayIconsManager.js').get_uri());
        const manager = TrayIconsManager.initialize();
        if (!manager?._tray || key === this._colour)
            return;
        // the tray reads the panel's background once, as it starts: for that moment the panel says the seen colour
        // (set and put back in one go, before anything is drawn)
        const style = Main.panel.get_style();
        try {
            Main.panel.set_style(`background-color: ${key} !important;`);
            this._stop(manager);    // apps put their icons back on their own when a new tray appears
            manager._enable();
        } finally {
            Main.panel.set_style(style);
        }
        this._colour = key;
    }

    // the extension's own way, icons first (stopping the tray under live icons can bring the Shell down); its
    // 'removed' handler would then look for icons already gone and log an error, so that old tray is unhooked first
    _stop(manager) {
        try {
            GObject.signal_handlers_disconnect_matched(manager._tray, {signalId: 'tray-icon-removed'});
        } catch {}
        manager._disable();
    }

    // the panel just above the first status icons: no glyph there, and the same blur as behind them
    async _seen() {
        const [x, y] = Main.panel._rightBox.get_transformed_position();
        const [colour] = await new Shell.Screenshot().pick_color(Math.round(x) + 8, Math.round(y) + 3);
        return colour;
    }
}
