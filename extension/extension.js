// Aurora Theme: the look of the JGu Linux Apps for the whole GNOME Shell.
// No system file or GNOME setting is changed; disable() puts back the look from before (the dock and the apps too).
import Gio from 'gi://Gio';
import GLib from 'gi://GLib';
import St from 'gi://St';
import * as BoxPointer from 'resource:///org/gnome/shell/ui/boxpointer.js';
import * as Main from 'resource:///org/gnome/shell/ui/main.js';
import {Extension, InjectionManager} from 'resource:///org/gnome/shell/extensions/extension.js';

import {applyApps, restoreApps} from './lib/apps.js';
import {applyDock, dockCss, restoreDock} from './lib/dock.js';
import {applyIcons, forgetIcons, isAuroraIcons, restoreIcons} from './lib/icons.js';
import {Blur} from './lib/blur.js';
import {glassCss} from './lib/glass.js';
import {LockScreen} from './lib/lockscreen.js';
import {ShellThemeChoice} from './lib/shelltheme.js';
import {LegacyTray} from './lib/tray.js';
import {LoginScreen, LoginShare, readLoginData} from './lib/login.js';
import {PALETTES} from './lib/palette.js';
import {recolor} from './lib/recolor.js';

// style classes of the glass surfaces that are not menus
const GLASS = ['osd-window', 'switcher-list', 'workspace-switcher', 'modal-dialog', 'notification-banner'];
const MAX_DEPTH = 6;

export default class AuroraTheme extends Extension {
    enable() {
        if (Main.sessionMode.isGreeter) {
            this._enableGreeter();
            return;
        }
        this._blurs = new Map();
        this._settings = this.getSettings();
        this._settings.connectObject('changed::blur', () => this._restart(), 'changed::apps', () => this._restart(),
            'changed::icons', () => this._icons(), 'changed::dark-variant', () => this._applyTheme(), this);
        this._previousTheme = Main.getThemeStylesheet()?.get_path() ?? null;
        this._tray = new LegacyTray();
        this._shellChoice = new ShellThemeChoice();      // Aurora-Light / Aurora-Dark picked in Tweaks switch the system style
        this._guard(() => this._shellChoice.enable());
        this._applyTheme();
        this._guard(() => this._tray.enable());
        St.Settings.get().connectObject('notify::color-scheme', () => this._applyTheme(),
            'notify::high-contrast', () => this._applyTheme(), this);
        // the User Themes extension, enabled after this one, resets the theme: put ours back
        St.ThemeContext.get_for_stage(global.stage).connectObject('changed', () => this._keepTheme(), this);

        this._injections = new InjectionManager();
        const self = this;
        this._injections.overrideMethod(BoxPointer.BoxPointer.prototype, 'open', original => function (...args) {
            self._guard(() => self._blurMenu(this));
            return original.apply(this, args);
        });
        // the dock may start after this extension
        Main.extensionManager.connectObject('extension-state-changed', (_m, ext) => {
            if (ext.uuid === 'dhruva@narkagni' && this._variant && ext.state === 1)
                this._guard(() => applyDock(this._variant));
        }, this);
        this._lockScreen = new LockScreen();
        this._guard(() => this._lockScreen.enable(this._injections));
        this._watch(Main.layoutManager.uiGroup);
        this._watch(Main.layoutManager.modalDialogGroup);
        this._watch(Main.messageTray._bannerBin);
        this._addPanelBlur();
        // Settings or a theme switcher may pick another GTK theme while ours is on: take it as the one to come back to
        this._interface = new Gio.Settings({schema_id: 'org.gnome.desktop.interface'});
        this._interface.connectObject('changed::gtk-theme', () => this._keepApps(),
            'changed::icon-theme', () => this._keepIcons(), this);
        // the login screen cannot see this session's wallpaper and light/dark choice: leave a copy for it
        this._loginShare = new LoginShare(() => this._variant);
        this._guard(() => this._loginShare.enable());
    }

    // the login screen (GDM): only the colours and the login dialog; no dock, apps, tray or panel blur there
    _enableGreeter() {
        this._greeter = true;
        this._blurs = new Map();
        this._settings = this.getSettings();
        this._previousTheme = Main.getThemeStylesheet()?.get_path() ?? null;
        this._loginData = null;
        this._guard(() => (this._loginData = readLoginData()));
        this._applyTheme();
        this._injections = new InjectionManager();
        this._loginScreen = new LoginScreen();
        this._loginScreen.enable(this._injections, this._loginData)
            .catch(e => console.error(`Aurora Theme: login screen: ${e}\n${e.stack}`));
    }

    _disableGreeter() {
        this._guard(() => this._loginScreen?.disable());
        this._loginScreen = null;
        this._injections?.clear();
        this._injections = null;
        this._settings = null;
        this._blurs = null;
        this._greeter = false;
        if (this._file && Main.getThemeStylesheet()?.equal(this._file)) {
            Main.setThemeStylesheet(this._previousTheme);
            Main.loadTheme();
        }
        this._file = this._variant = null;
    }

    _keepApps() {
        const now = this._interface.get_string('gtk-theme');
        if (!this._appVariant || now.startsWith('Aurora') || !this._settings.get_boolean('apps'))
            return;
        const time = GLib.get_monotonic_time();
        this._takeBacks = (this._takeBacks ?? []).filter(t => time - t < 10e6);
        if (this._takeBacks.push(time) > 3)        // someone else insists: let them have it
            return;
        this._guard(() => applyApps(this.path, this._appVariant, this._blurOn));
    }

    // Aurora icons on or off in the settings
    _icons() {
        if (this._settings.get_boolean('icons') && this._appVariant)
            this._guard(() => applyIcons(this._appVariant));
        else
            this._guard(() => restoreIcons());
    }

    // another icon theme picked in Tweaks or elsewhere while ours is on: the user's choice wins, the switch goes off
    _keepIcons() {
        const now = this._interface.get_string('icon-theme');
        if (isAuroraIcons(now) || !this._settings.get_boolean('icons'))
            return;
        this._guard(() => forgetIcons());
        this._settings.set_boolean('icons', false);
    }

    get _blurOn() {
        return this._settings.get_boolean('blur');
    }

    _addPanelBlur() {
        if (this._blurOn)
            this._guard(() => this._addBlur(Main.panel, Main.layoutManager.panelBox, {wallpaperOnly: true, vibrancy: this._panelVibrancy}));
    }

    get _panelVibrancy() {
        const p = PALETTES[this._variant ?? 'dark'];
        return [p.panelFrost, p.panelSaturation];
    }

    // a setting changed: new colours, and the blur on or off
    _restart() {
        for (const blur of [...this._blurs.values()])
            blur.destroy();
        if (!this._settings.get_boolean('apps'))
            this._guard(() => restoreApps());
        this._applyTheme();
        this._addPanelBlur();
    }

    disable() {
        if (this._greeter) {
            this._disableGreeter();
            return;
        }
        this._guard(() => this._loginShare?.disable());
        this._loginShare = null;
        this._guard(() => this._lockScreen?.disable());
        this._lockScreen = null;
        this._injections?.clear();
        this._injections = null;
        this._settings?.disconnectObject(this);
        this._interface?.disconnectObject(this);
        this._interface = null;
        this._settings = null;
        St.Settings.get().disconnectObject(this);
        Main.extensionManager.disconnectObject(this);
        St.ThemeContext.get_for_stage(global.stage).disconnectObject(this);
        for (const actor of this._watched ?? [])
            actor.disconnectObject(this);
        this._watched = null;
        for (const blur of [...this._blurs.values()])
            blur.destroy();
        this._blurs = null;
        if (this._keepId)
            GLib.source_remove(this._keepId);
        this._keepId = 0;
        this._loadDockSheet(null);
        this._variant = this._appVariant = null;
        this._guard(() => this._shellChoice?.disable());
        this._shellChoice = null;
        // locking the screen also ends here: apps and the dock must not change their look for that
        if (Main.sessionMode.currentMode !== 'unlock-dialog') {
            this._guard(() => restoreDock());
            this._guard(() => restoreApps());
            this._guard(() => restoreIcons());
        }
        // someone else's theme set in the meantime stays
        if (this._file && Main.getThemeStylesheet()?.equal(this._file)) {
            Main.setThemeStylesheet(this._previousTheme);
            Main.loadTheme();
        }
        this._file = null;
        this._guard(() => this._tray?.disable());
        this._guard(() => this._tray?.refreshNow());
        this._tray = null;
    }

    // a problem with one surface must never break the Shell: that surface just stays without the blur
    _guard(action) {
        try {
            action();
        } catch (e) {
            console.error(`Aurora Theme: ${e}\n${e.stack}`);
        }
    }

    _applyTheme() {
        this._guard(() => {
            if (St.Settings.get().high_contrast) {      // accessibility first: leave the high contrast theme alone
                this._file = this._variant = this._appVariant = null;
                this._loadDockSheet(null);
                Main.setThemeStylesheet(this._previousTheme);
                Main.loadTheme();
                return;
            }
            // the login screen takes the light/dark choice of the last person who used the computer
            // everything else follows the system style, the Shell and the dock as the apps (GTK does);
            // dark is the navy-violet one, or black when that is picked in the settings
            const system = this._systemStyle();
            const tone = system === 'dark' && !this._greeter && this._settings.get_string('dark-variant') === 'black' ? 'black' : system;
            const variant = this._loginData?.variant ?? tone;
            const dark = variant !== 'light';
            const p = this._blurOn ? PALETTES[variant] : {...PALETTES[variant], glass: PALETTES[variant].glassSolid, panel: PALETTES[variant].panelSolid};
            const css = `${recolor(this._baseCss(dark), p, dark)}\n${glassCss(p, dark)}`;
            const dir = GLib.build_filenamev([GLib.get_user_cache_dir(), 'gnome-aurora-theme']);
            GLib.mkdir_with_parents(dir, 0o700);
            const write = (name, text) => {
                const file = Gio.File.new_for_path(GLib.build_filenamev([dir, `${name}-${variant}.css`]));
                file.replace_contents(new TextEncoder().encode(text), null, false, Gio.FileCreateFlags.REPLACE_DESTINATION, null);
                return file;
            };
            this._variant = variant;
            this._appVariant = tone;
            this._blurs?.get(Main.panel)?.setVibrancy(...this._panelVibrancy);
            this._file = write('gnome-shell', css);
            this._loadDockSheet(null);
            Main.setThemeStylesheet(this._file.get_path());
            Main.loadTheme();
            if (this._greeter)
                return;
            this._loadDockSheet(write('dock', dockCss(PALETTES[variant])));
            applyDock(variant);
            if (this._settings.get_boolean('apps'))
                applyApps(this.path, tone, this._blurOn);
            if (this._settings.get_boolean('icons'))
                applyIcons(tone);
            this._tray?.schedule();
            this._loginShare?.sync();
        });
    }

    // the light/dark style the apps (GTK, libadwaita) and GNOME Settings show. The Shell itself reads the "default"
    // style as dark, but Settings calls it light and Night Theme Switcher sets it for the day: here it is light, so
    // the Shell, the dock, the apps and the icons switch together. The login screen keeps the Shell's own reading.
    _systemStyle() {
        const {colorScheme, shellColorScheme} = St.Settings.get();
        if (this._greeter || shellColorScheme === 'prefer-light' || shellColorScheme === 'prefer-dark')
            return Main.getStyleVariant() === 'light' ? 'light' : 'dark';
        return colorScheme === St.SystemColorScheme.PREFER_DARK ? 'dark' : 'light';
    }

    _loadDockSheet(file) {
        const theme = St.ThemeContext.get_for_stage(global.stage).get_theme();
        if (this._dockSheet)
            theme.unload_stylesheet(this._dockSheet);
        this._dockSheet = file;
        if (file)
            theme.load_stylesheet(file);
    }

    _keepTheme() {
        if (!this._file || this._keepId || Main.getThemeStylesheet()?.equal(this._file))
            return;
        this._keepId = GLib.idle_add_once(GLib.PRIORITY_DEFAULT_IDLE, () => {
            this._keepId = 0;
            Main.setThemeStylesheet(this._file.get_path());
            Main.loadTheme();
        });
    }

    _baseCss(dark) {
        const root = 'resource:///org/gnome/shell/theme';
        const names = dark
            ? ['Yaru/gnome-shell-dark.css', 'gnome-shell-dark.css']
            : ['Yaru/gnome-shell.css', 'Yaru/gnome-shell-light.css', 'gnome-shell-light.css'];
        for (const name of names) {
            const file = Gio.File.new_for_uri(`${root}/${name}`);
            if (file.query_exists(null))
                return new TextDecoder().decode(file.load_contents(null)[1]);
        }
        return '';
    }

    _addBlur(target, host, params) {
        if (this._blurs.has(target))
            return;
        const blur = new Blur(target, host, params);
        this._blurs.set(target, blur);
        blur.connect('destroy', () => this._blurs?.delete(target));
    }

    _hostOf(actor) {
        const {uiGroup} = Main.layoutManager;
        let host = actor;
        while (host && host.get_parent() !== uiGroup)
            host = host.get_parent();
        return host;
    }

    _blurMenu(boxPointer) {
        if (!this._blurOn || Main.sessionMode.isLocked)
            return;
        const content = boxPointer.bin.get_child();
        const host = this._hostOf(boxPointer);
        if (content instanceof St.Widget && host &&
            ['popup-menu-content', 'candidate-popup-content'].some(c => content.has_style_class_name(c)))
            this._addBlur(content, host);
    }

    // pop-ups come and go as children of a few known groups
    _watch(group) {
        (this._watched ??= []).push(group);
        const look = actor => {
            actor.connectObject('notify::mapped', () => this._guard(() => actor.mapped && this._scan(actor)), this);
            this._watched.push(actor);
            actor.connectObject('destroy', () => {
                this._watched = this._watched?.filter(a => a !== actor) ?? null;
            }, this);
            this._guard(() => this._scan(actor));
        };
        const skip = [global.window_group, Main.layoutManager.overviewGroup, Main.layoutManager.panelBox];
        group.get_children().filter(a => !skip.includes(a)).forEach(look);
        group.connectObject('child-added', (_g, actor) => {
            if (!(actor instanceof Blur))
                look(actor);
        }, this);
    }

    _scan(actor, depth = 0) {
        if (!this._blurOn || Main.sessionMode.isLocked)
            return;
        if (actor instanceof St.Widget && GLASS.some(c => actor.has_style_class_name(c))) {
            const host = this._hostOf(actor);
            if (host)
                this._addBlur(actor, host);
            return;
        }
        if (depth < MAX_DEPTH)
            actor.get_children().forEach(child => this._scan(child, depth + 1));
    }
}
