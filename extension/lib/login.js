// The Aurora login screen (GDM), made like the lock screen: a large clock at the top, the users in a row at the bottom,
// the wallpaper smoked behind the user list and blurred behind the password field.
//
// GDM runs its own Shell as the system user "gdm", which cannot read anyone's home folder. So the user's own session
// leaves a copy of the wallpaper and the light/dark choice in LOGIN_DIR (made by the package: sticky, writable by
// everyone, not listable), one pair of files per user; the login screen shows the newest pair.
//
// Only the look is changed: the dialog, its authentication and its keyboard handling stay the Shell's own. Any error
// puts the stock login screen back.
import Clutter from 'gi://Clutter';
import Gio from 'gi://Gio';
import GLib from 'gi://GLib';
import GnomeDesktop from 'gi://GnomeDesktop';
import Shell from 'gi://Shell';
import St from 'gi://St';
import * as Layout from 'resource:///org/gnome/shell/ui/layout.js';
import * as Main from 'resource:///org/gnome/shell/ui/main.js';

export const LOGIN_DIR = GLib.getenv('AURORA_LOGIN_DIR') || '/var/lib/gnome-aurora-theme/login';
const MAX_WALLPAPER = 64 * 1024 * 1024;

const SMOKE = 0.72;            // as the lock screen
const PROMPT_BRIGHTNESS = 0.62;
const PROMPT_BLUR = 90;
const FADE_MS = 300;

Gio._promisify(Gio.File.prototype, 'copy_async');

// ---- the user's session: leave the wallpaper and the variant where the login screen can read them

export class LoginShare {
    constructor(variant) {
        this._variant = variant;        // () => 'dark' | 'black' | 'light' | null
    }

    enable() {
        this._background = new Gio.Settings({schema_id: 'org.gnome.desktop.background'});
        this._background.connectObject('changed::picture-uri', () => this.sync(),
            'changed::picture-uri-dark', () => this.sync(), this);
        this.sync();
    }

    disable() {
        this._background?.disconnectObject(this);
        this._background = null;
    }

    // one copy at a time: the light and the dark wallpaper often change together, and two copies at once wrote to the
    // same temporary file (the second found it already moved)
    sync() {
        this._queue = (this._queue ?? Promise.resolve()).then(() => this._sync())
            .catch(e => console.error(`Aurora Theme: login share: ${e}`));
    }

    async _sync() {
        const dir = Gio.File.new_for_path(LOGIN_DIR);
        const variant = this._variant();
        if (!this._background || !variant || dir.query_file_type(Gio.FileQueryInfoFlags.NONE, null) !== Gio.FileType.DIRECTORY)
            return;     // the package is not installed system-wide, or the theme is off: nothing to share
        const name = GLib.get_user_name();
        const uri = this._background.get_string(variant === 'light' ? 'picture-uri' : 'picture-uri-dark') ||
            this._background.get_string('picture-uri');
        const source = uri ? Gio.File.new_for_uri(uri) : null;
        let mtime = 0, image = false;
        try {
            const info = source.query_info('standard::content-type,standard::size,time::modified', Gio.FileQueryInfoFlags.NONE, null);
            image = (info.get_content_type() ?? '').startsWith('image/') && info.get_size() <= MAX_WALLPAPER;
            mtime = info.get_attribute_uint64('time::modified');
        } catch {}
        const meta = dir.get_child(`${name}.json`);
        const before = readJson(meta);
        // St picks the image loader by the file name: keep the picture's own extension
        const extension = (source?.get_basename()?.match(/\.(jpe?g|png|webp|avif|jxl|heic|tiff?|bmp|gif)$/i)?.[0] ?? '.jpg').toLowerCase();
        const data = {variant, source: image ? uri : null, mtime: image ? mtime : 0, wallpaper: image ? `${name}.wallpaper${extension}` : null};
        if (image && (before?.source !== uri || before?.mtime !== mtime || before?.wallpaper !== data.wallpaper)) {
            const temporary = dir.get_child(`${name}.wallpaper.new`);
            await source.copy_async(temporary, Gio.FileCopyFlags.OVERWRITE, GLib.PRIORITY_LOW, null, null);
            publish(temporary);
            temporary.move(dir.get_child(data.wallpaper), Gio.FileCopyFlags.OVERWRITE, null, null);
            if (before?.wallpaper && before.wallpaper !== data.wallpaper && /^[\w.-]+$/.test(before.wallpaper))
                dir.get_child(before.wallpaper).delete(null);       // the picture of another type, before
        }
        if (JSON.stringify(before) === JSON.stringify(data))
            return;
        const temporary = dir.get_child(`${name}.json.new`);
        temporary.replace_contents(new TextEncoder().encode(JSON.stringify(data)), null, false,
            Gio.FileCreateFlags.REPLACE_DESTINATION, null);
        publish(temporary);
        temporary.move(meta, Gio.FileCopyFlags.OVERWRITE, null, null);
    }
}

function publish(file) {
    file.set_attribute_uint32('unix::mode', 0o644, Gio.FileQueryInfoFlags.NONE, null);       // the "gdm" user reads it
}

function readJson(file) {
    try {
        return JSON.parse(new TextDecoder().decode(file.load_contents(null)[1]));
    } catch {
        return null;
    }
}

// ---- the login screen: which user's choice to show

// the folder cannot be listed, so ask for each person who can log in; the newest choice wins
export function readLoginData() {
    let people = [];
    try {
        people = new TextDecoder().decode(Gio.File.new_for_path('/etc/passwd').load_contents(null)[1]).split('\n')
            .map(line => line.split(':'))
            .filter(f => f.length > 6 && Number(f[2]) >= 1000 && Number(f[2]) < 60000 && !/nologin|false$/.test(f[6]))
            .map(f => [f[0], Number(f[2])]);
    } catch {}
    const extra = GLib.getenv('AURORA_LOGIN_USER');       // the tests run as someone else
    if (extra)
        people.push([extra, Number(GLib.getenv('AURORA_LOGIN_UID') ?? -1)]);
    // anyone may add files to the folder: a person's files count only when that person owns them
    const owned = (file, uid) => {
        const info = file.query_info('unix::uid,time::modified,standard::type', Gio.FileQueryInfoFlags.NOFOLLOW_SYMLINKS, null);
        return info.get_file_type() === Gio.FileType.REGULAR && info.get_attribute_uint32('unix::uid') === uid ? info : null;
    };
    let best = null, bestTime = -1;
    for (const [name, uid] of people) {
        try {
            const file = Gio.File.new_for_path(GLib.build_filenamev([LOGIN_DIR, `${name}.json`]));
            const info = owned(file, uid);
            const data = info && readJson(file);
            const time = info?.get_attribute_uint64('time::modified') ?? -1;
            if (!data || time <= bestTime || !['dark', 'black', 'light'].includes(data.variant))
                continue;
            // only a plain name inside the folder, and the same owner
            if (data.wallpaper && (!/^[\w.-]+$/.test(data.wallpaper) ||
                !owned(Gio.File.new_for_path(GLib.build_filenamev([LOGIN_DIR, data.wallpaper])), uid)))
                data.wallpaper = null;
            best = data;
            bestTime = time;
        } catch {}
    }
    return best;
}

// ---- the login screen: the look

export class LoginScreen {
    async enable(injections, data) {
        this._data = data;
        this._dialogs = new Set();
        const {LoginDialog} = await import('resource:///org/gnome/shell/gdm/loginDialog.js');
        if (this._disabled)
            return;
        const self = this;
        const proto = LoginDialog.prototype;
        injections.overrideMethod(proto, '_init', original => function (...args) {
            original.apply(this, args);
            self._safely(this, () => self._decorate(this));
        });
        // the dialog places the password box by the middle of the screen and the user list in the middle: both go down.
        // GNOME Shell 51 places the password box with its own method; 50 places it like the user list.
        const fixedTop = typeof proto._getFixedTopActorAllocation === 'function';
        if (fixedTop) {
            injections.overrideMethod(proto, '_getFixedTopActorAllocation', original => function (dialogBox, actor) {
                const box = original.call(this, dialogBox, actor);
                if (this._aurora && actor === this._authPrompt)
                    self._safely(this, () => self._toBottom(box, dialogBox));
                return box;
            });
        }
        injections.overrideMethod(proto, '_getCenterActorAllocation', original => function (dialogBox, actor) {
            const box = original.call(this, dialogBox, actor);
            if (this._aurora && !fixedTop && actor === this._authPrompt)
                self._safely(this, () => self._toBottom(box, dialogBox));
            if (this._aurora && actor === this._userSelectionBox) {
                // the whole height, so the dialog has nothing to add; a spacer inside pushes the users down
                box.y1 = dialogBox.y1;
                box.y2 = dialogBox.y2;
            }
            return box;
        });
        const open = Main.screenShield?._dialog;
        if (open instanceof LoginDialog)
            this._safely(open, () => this._decorate(open));
    }

    disable() {
        this._disabled = true;
        for (const dialog of [...this._dialogs ?? []])
            this._undecorate(dialog);
    }

    // a failure leaves the stock login screen, never a broken one
    _safely(dialog, action) {
        try {
            action();
        } catch (e) {
            console.error(`Aurora Theme: login screen: ${e}\n${e.stack}`);
            this._undecorate(dialog);
        }
    }

    _toBottom(box, dialogBox) {
        const height = box.y2 - box.y1;
        const bottom = dialogBox.y2 - (dialogBox.y2 - dialogBox.y1) * 0.05;
        box.y1 = Math.floor(bottom - height);
        box.y2 = box.y1 + height;
    }

    _decorate(dialog) {
        if (dialog._aurora || !dialog._userSelectionBox || !dialog._userList?._box || !dialog._authPrompt)
            return;
        this._dialogs.add(dialog);
        const parent = dialog.get_parent();
        dialog._auroraSaved = {
            listY: dialog._userList.y_expand,
            listOrientation: dialog._userList._box.orientation,
            boxAlign: dialog._userSelectionBox.y_align,
            centred: [dialog._userList, dialog._userList._box, dialog._notListedButton].filter(Boolean).map(a => [a, a.x_align, a.x_expand]),
            scroll: [dialog._userList.hscrollbar_policy, dialog._userList.vscrollbar_policy],
            logoOpacity: dialog._logoBin?.opacity ?? 255,
            dateMenu: Main.panel.statusArea.dateMenu?.container?.visible ?? null,
        };

        // users in a row, pushed to the bottom
        dialog._auroraSpacer = new St.Widget({y_expand: true});
        dialog._userSelectionBox.insert_child_at_index(dialog._auroraSpacer, 0);
        dialog._userList.y_expand = false;
        dialog._userSelectionBox.y_align = Clutter.ActorAlign.FILL;     // it is centred at its own height otherwise
        for (const [actor] of dialog._auroraSaved.centred) {
            actor.x_expand = false;
            actor.x_align = Clutter.ActorAlign.CENTER;
        }
        dialog._userList._box.orientation = Clutter.Orientation.HORIZONTAL;
        dialog._userList.set_policy(St.PolicyType.AUTOMATIC, St.PolicyType.NEVER);   // no room kept for a side scroll bar
        for (const item of dialog._userList._box.get_children())
            this._decorateItem(item);
        dialog._userList._box.connectObject('child-added', (_box, item) => this._safely(dialog, () => this._decorateItem(item)), this);
        if (dialog._logoBin)
            dialog._logoBin.opacity = 0;        // it sits at the bottom, where the users are now

        // our own clock: the login screen has none, only the small one in the panel
        dialog._auroraClock = this._clock();
        Main.panel.statusArea.dateMenu?.container?.hide();
        dialog._auroraBackground = this._background();
        if (parent) {
            parent.insert_child_below(dialog._auroraBackground, dialog);
            parent.insert_child_below(dialog._auroraClock, dialog);
        }
        Main.layoutManager.connectObject('monitors-changed', () => this._safely(dialog, () => this._fillMonitors(dialog)), this);
        this._fillMonitors(dialog);

        dialog._authPrompt.connectObject('notify::visible', () => this._safely(dialog, () => this._blur(dialog, true)), this);
        dialog.add_style_class_name('aurora-lock');
        dialog.add_style_class_name('aurora-login');
        dialog._aurora = true;
        this._blur(dialog, false);
        dialog.queue_relayout();
    }

    _decorateItem(item) {
        const widget = item?._userWidget;
        if (!widget || item._auroraItem)
            return;
        item._auroraItem = {xExpand: item.x_expand};
        item.x_expand = false;
        widget.orientation = Clutter.Orientation.VERTICAL;
        widget.x_align = Clutter.ActorAlign.CENTER;
        widget.remove_style_class_name('horizontal');
        widget.add_style_class_name('vertical');
    }

    _undecorateItem(item) {
        const widget = item?._userWidget;
        if (!widget || !item._auroraItem)
            return;
        item.x_expand = item._auroraItem.xExpand;
        item._auroraItem = null;
        widget.orientation = Clutter.Orientation.HORIZONTAL;
        widget.x_align = Clutter.ActorAlign.START;
        widget.remove_style_class_name('vertical');
        widget.add_style_class_name('horizontal');
    }

    _undecorate(dialog) {
        this._dialogs?.delete(dialog);
        dialog._authPrompt?.disconnectObject(this);
        dialog._userList?._box?.disconnectObject(this);
        Main.layoutManager.disconnectObject(this);
        const saved = dialog._auroraSaved;
        dialog._aurora = false;
        dialog._auroraSaved = null;
        try {
            dialog.remove_style_class_name('aurora-lock');
            dialog.remove_style_class_name('aurora-login');
            for (const key of ['_auroraSpacer', '_auroraClock', '_auroraBackground']) {
                dialog[key]?.destroy();
                dialog[key] = null;
            }
            this._wallClock?.disconnectObject(this);
            this._wallClock = null;
            for (const item of dialog._userList?._box?.get_children() ?? [])
                this._undecorateItem(item);
            if (saved) {
                dialog._userList.y_expand = saved.listY;
                dialog._userList._box.orientation = saved.listOrientation;
                dialog._userSelectionBox.y_align = saved.boxAlign;
                for (const [actor, align, expand] of saved.centred) {
                    actor.x_align = align;
                    actor.x_expand = expand;
                }
                dialog._userList.set_policy(...saved.scroll);
                if (dialog._logoBin)
                    dialog._logoBin.opacity = saved.logoOpacity;
                if (saved.dateMenu)
                    Main.panel.statusArea.dateMenu?.container?.show();
            }
            dialog.queue_relayout();
        } catch (e) {
            console.error(`Aurora Theme: login screen restore: ${e}`);
        }
    }

    _clock() {
        const box = new St.BoxLayout({
            style_class: 'aurora-lock-clock',
            orientation: Clutter.Orientation.VERTICAL,
        });
        const date = new St.Label({style_class: 'unlock-dialog-clock-date', x_align: Clutter.ActorAlign.CENTER});
        const time = new St.Label({style_class: 'unlock-dialog-clock-time', x_align: Clutter.ActorAlign.CENTER});
        box.add_child(date);
        box.add_child(time);
        this._wallClock = new GnomeDesktop.WallClock({time_only: true});
        const update = () => {
            time.text = this._wallClock.clock.trim();
            const today = new Date().toLocaleDateString(undefined, {weekday: 'long', day: 'numeric', month: 'long'});
            date.text = today;
        };
        this._wallClock.connectObject('notify::clock', update, this);
        update();
        const holder = new St.Widget({style_class: 'aurora-lock', reactive: false});
        holder.add_constraint(new Layout.MonitorConstraint({primary: true}));
        holder.add_child(box);
        box.add_constraint(new Clutter.AlignConstraint({source: holder, align_axis: Clutter.AlignAxis.X_AXIS, factor: 0.5}));
        holder._auroraBox = box;
        return holder;
    }

    // the user's wallpaper, one picture per screen; Aurora colours when there is none
    _background() {
        const group = new Clutter.Actor({reactive: false});
        group.add_constraint(new Clutter.BindConstraint({source: global.stage, coordinate: Clutter.BindCoordinate.SIZE}));
        group._auroraFile = null;
        const name = this._data?.wallpaper;
        if (name) {
            const file = Gio.File.new_for_path(GLib.build_filenamev([LOGIN_DIR, name]));
            if (file.query_exists(null))
                group._auroraFile = file;
        }
        return group;
    }

    _fillMonitors(dialog) {
        const group = dialog._auroraBackground;
        const clock = dialog._auroraClock;
        if (!group || !clock)
            return;
        group.destroy_all_children();
        // as the Shell's own login screen picture (ScreenShield._refreshBackground): St loads and scales it
        const uri = group._auroraFile?.get_uri();
        for (const monitor of Main.layoutManager.monitors) {
            // St draws no picture over a gradient: the Aurora colours only when there is no picture
            const actor = new St.Widget(uri ? {} : {style_class: 'aurora-login-fallback'});
            if (uri)
                actor.set_style(`background-image: url("${uri}"); background-size: cover; background-position: center;`);
            actor.set_position(monitor.x, monitor.y);
            actor.set_size(monitor.width, monitor.height);
            actor.add_effect(new Shell.BlurEffect({name: 'blur', brightness: SMOKE, radius: 1}));
            group.add_child(actor);
        }
        const primary = Main.layoutManager.primaryMonitor;
        if (primary)
            clock._auroraBox.y = Math.round(primary.height * 0.05);     // as the lock screen's clock
    }

    // smoked behind the users, blurred behind the password field, as the lock screen
    _blur(dialog, animate) {
        const prompt = dialog._authPrompt.visible;
        const scale = St.ThemeContext.get_for_stage(global.stage).scale_factor;
        // at radius 0 the Shell skips the whole effect, the smoke too: 1 px of blur cannot be seen
        const radius = prompt ? PROMPT_BLUR * scale : 1;
        const brightness = prompt ? PROMPT_BRIGHTNESS : SMOKE;
        for (const actor of dialog._auroraBackground?.get_children() ?? []) {
            const effect = actor.get_effect('blur');
            if (!effect)
                continue;
            if (!animate) {
                effect.radius = radius;
                effect.brightness = brightness;
                continue;
            }
            for (const [property, value] of [['radius', radius], ['brightness', brightness]]) {
                actor.ease_property(`@effects.blur.${property}`, value,
                    {duration: FADE_MS, mode: Clutter.AnimationMode.EASE_OUT_QUAD});
            }
        }
    }
}
