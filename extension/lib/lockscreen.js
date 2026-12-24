// The Aurora lock screen: the clock stays at the top, notifications under it, the user and the password field at the
// bottom; the wallpaper is smoked behind the clock and blurred behind the password field.
//
// Only the look is changed: the dialog, its authentication and its keyboard handling stay the Shell's own. Any error
// puts the stock lock screen back.
import Clutter from 'gi://Clutter';
import GObject from 'gi://GObject';
import St from 'gi://St';
import * as UnlockDialog from 'resource:///org/gnome/shell/ui/unlockDialog.js';
import * as UserWidget from 'resource:///org/gnome/shell/ui/userWidget.js';
import * as Main from 'resource:///org/gnome/shell/ui/main.js';

const SMOKE = 0.72;            // brightness of the wallpaper behind the clock, no blur
const PROMPT_BRIGHTNESS = 0.62;
const PROMPT_BLUR = 90;        // as the Shell's own lock screen
const CLOCK_AVATAR = 96;

const AuroraLockLayout = GObject.registerClass(
class AuroraLockLayout extends Clutter.LayoutManager {
    _init(dialog) {
        super._init();
        this._dialog = dialog;
    }

    vfunc_get_preferred_width(_container, forHeight) {
        return this._dialog._stack.get_preferred_width(forHeight);
    }

    vfunc_get_preferred_height(_container, forWidth) {
        return this._dialog._stack.get_preferred_height(forWidth);
    }

    vfunc_allocate(_container, box) {
        const d = this._dialog;
        const [width, height] = box.get_size();
        const put = (actor, x, y, w, h) => {
            const b = new Clutter.ActorBox();
            b.set_origin(Math.floor(x), Math.floor(y));
            b.set_size(Math.max(0, w), Math.max(0, h));
            actor.allocate(b);
        };

        const top = d._auroraTop;
        const [, , clockWidth, clockHeight] = top.get_preferred_size();
        const clockY = height * 0.05;
        put(top, (width - clockWidth) / 2, clockY, clockWidth, clockHeight);

        // the stack holds the clock state and the password state, both kept at its bottom; only the one on screen
        // takes room from the notifications (the hidden password box is as tall as both)
        const [, , stackWidth, stackHeight] = d._stack.get_preferred_size();
        const bottom = height * 0.95;
        put(d._stack, (width - stackWidth) / 2, Math.max(clockY + clockHeight, bottom - stackHeight), stackWidth, stackHeight);
        const progress = d._adjustment?.value ?? 0;
        const [, clockState] = d._clock.get_preferred_height(stackWidth);
        const [, promptState] = d._promptBox.get_preferred_height(stackWidth);
        const stackY = bottom - (clockState + (promptState - clockState) * progress);

        const [, , notesWidth, notesHeight] = d._notificationsBox.get_preferred_size();
        // everything between the clock and the user: a music player with notifications must fit without scrolling
        const notesY = clockY + clockHeight + height * 0.025;
        put(d._notificationsBox, (width - notesWidth) / 2, notesY, notesWidth,
            Math.min(notesHeight, stackY - notesY - 16));
        d._auroraRoom = [Math.round(stackY - notesY - 16), Math.round(notesHeight)];     // read by the tests

        // as the Shell: the unlock options at the bottom start, the switch user button at the bottom end (GNOME Shell 51
        // groups it with other buttons; 50 has only the switch user button there, and no unlock options)
        const rtl = d.get_text_direction() === Clutter.TextDirection.RTL;
        for (const [actor, start] of [[d._authIndicatorButton, true], [d._bottomButtonGroup ?? d._otherUserButton, false]]) {
            if (!actor?.visible)
                continue;
            const [, , w, h] = actor.get_preferred_size();
            put(actor, start !== rtl ? box.x1 : box.x2 - w, box.y2 - h, w, h);
        }
    }
});

export class LockScreen {
    constructor(guard) {
        this._guard = guard;
        this._dialogs = new Set();
    }

    enable(injections) {
        const self = this;
        const proto = UnlockDialog.UnlockDialog.prototype;
        injections.overrideMethod(proto, '_init', original => function (...args) {
            original.apply(this, args);
            self._safely(this, () => self._decorate(this));
        });
        injections.overrideMethod(proto, '_setTransitionProgress', original => function (progress) {
            original.call(this, progress);
            if (this._auroraTop) {
                self._safely(this, () => self._background(this, progress));
                this._stack.get_parent()?.queue_relayout();
            }
        });
        injections.overrideMethod(proto, '_updateBackgroundEffects', original => function () {
            if (this._auroraTop)
                self._safely(this, () => self._background(this, this._adjustment?.value ?? 0));
            else
                original.call(this);
        });
        const open = Main.screenShield?._dialog;
        if (open)
            this._safely(open, () => this._decorate(open));
    }

    disable() {
        for (const dialog of [...this._dialogs])
            this._undecorate(dialog);
    }

    // a failure leaves the stock lock screen, never a broken one
    _safely(dialog, action) {
        try {
            action();
        } catch (e) {
            console.error(`Aurora Theme: lock screen: ${e}\n${e.stack}`);
            this._undecorate(dialog);
        }
    }

    _decorate(dialog) {
        // anything missing (a later GNOME Shell may rename it) leaves the stock lock screen
        if (dialog._auroraTop || !dialog._clock?._time || !dialog._clock?._date || !dialog._stack || !dialog._promptBox || !dialog._notificationsBox)
            return;
        const mainBox = dialog._stack.get_parent();
        const clock = dialog._clock;
        dialog._auroraLayout = mainBox.layout_manager;
        this._dialogs.add(dialog);
        dialog.connectObject('destroy', () => this._dialogs.delete(dialog), this);

        // the date above the time, at the top, in both states
        const top = new St.BoxLayout({style_class: 'aurora-lock-clock', orientation: Clutter.Orientation.VERTICAL});
        for (const label of [clock._date, clock._time]) {
            clock.remove_child(label);
            top.add_child(label);
        }
        dialog._auroraTop = top;
        mainBox.add_child(top);

        // the clock state: the user's picture above the hint, at the bottom
        if (dialog._user) {
            const avatar = new UserWidget.Avatar(dialog._user,
                {styleClass: 'user-icon aurora-lock-avatar', iconSize: CLOCK_AVATAR});
            avatar.x_align = Clutter.ActorAlign.CENTER;
            clock.insert_child_below(avatar, clock._hint);
            avatar.update();
            dialog._auroraAvatar = avatar;
        }
        dialog._auroraAlign = [clock.y_align, dialog._promptBox.y_align];
        clock.y_align = dialog._promptBox.y_align = Clutter.ActorAlign.END;
        dialog.add_style_class_name('aurora-lock');
        mainBox.layout_manager = new AuroraLockLayout(dialog);
        this._background(dialog, dialog._adjustment?.value ?? 0);
    }

    _undecorate(dialog) {
        this._dialogs.delete(dialog);
        dialog.disconnectObject(this);
        const top = dialog._auroraTop;
        dialog._auroraTop = null;
        try {
            dialog.remove_style_class_name('aurora-lock');
            dialog._auroraAvatar?.destroy();
            dialog._auroraAvatar = null;
            const clock = dialog._clock;
            if (top && clock) {
                for (const [label, index] of [[clock._time, 0], [clock._date, 1]]) {
                    label.get_parent()?.remove_child(label);
                    clock.insert_child_at_index(label, index);
                }
                top.destroy();
            }
            if (dialog._auroraAlign)
                [dialog._clock.y_align, dialog._promptBox.y_align] = dialog._auroraAlign;
            dialog._auroraAlign = null;
            if (dialog._auroraLayout)
                dialog._stack.get_parent().layout_manager = dialog._auroraLayout;
            dialog._auroraLayout = null;
            dialog._updateBackgroundEffects?.();
        } catch (e) {
            console.error(`Aurora Theme: lock screen undo: ${e}`);
        }
    }

    // smoke behind the clock, more and more blur on the way to the password field
    _background(dialog, progress) {
        const scale = St.ThemeContext.get_for_stage(global.stage).scale_factor;
        for (const widget of dialog._backgroundGroup ?? []) {
            widget.get_effect('blur')?.set({
                brightness: SMOKE + (PROMPT_BRIGHTNESS - SMOKE) * progress,
                // the Shell skips the whole effect, the smoke too, at radius 0: 1 px of blur cannot be seen
                radius: Math.max(1, PROMPT_BLUR * scale * progress),
            });
        }
    }
}
