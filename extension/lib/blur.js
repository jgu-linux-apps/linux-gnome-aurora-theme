// Blurred glass behind a surface.
//
// The blur is a sibling placed just below the surface's top-level actor. It shows clones of the desktop and the
// overview, moved so that they line up with what is really behind, blurs them and cuts the rounded corners.
// (Shell.BlurEffect's own BACKGROUND mode neither rounds corners nor works inside menus, which GNOME draws
// off-screen.) A blur exists only while its surface is on the screen, so closed menus cost nothing.
import Clutter from 'gi://Clutter';
import Cogl from 'gi://Cogl';
import GObject from 'gi://GObject';
import Shell from 'gi://Shell';
import St from 'gi://St';
import * as Main from 'resource:///org/gnome/shell/ui/main.js';

const RADIUS = 52;
// Mutter 51 draws a clone of an actor without a size of its own (the window group and the overview group are 0 x 0) at
// its natural size, and brought Clutter.Clone.get_source_transform with that change. Mutter 50 divides by the size and
// draws nothing, so there every window gets a clone of its own.
const WHOLE_GROUP_CLONES = typeof Clutter.Clone.prototype.get_source_transform === 'function';
const PAD = RADIUS;      // extra blurred area around the surface, so its edges do not fade

function float(number) {
    const value = new GObject.Value();
    value.init(GObject.TYPE_FLOAT);
    value.set_float(number);
    return value;
}

// A custom effect that runs a piece of GLSL on what the actor draws. GNOME Shell 51 takes it from
// Clutter.ShaderEffect as a Cogl snippet; GNOME Shell 50's Clutter.ShaderEffect has no such hook and the same snippet goes
// through Shell.GLSLEffect instead, which 51 removed. Which one is used depends only on what this Shell has.
function glslEffect(name, declarations, code) {
    if (Shell.GLSLEffect) {
        return GObject.registerClass({GTypeName: name}, class extends Shell.GLSLEffect {
            vfunc_build_pipeline() {
                this.add_glsl_snippet(Cogl.SnippetHook.FRAGMENT, declarations, code, false);
            }

            setUniform(uniform, number) {
                this.set_uniform_float(this.get_uniform_location(uniform), 1, [number]);
            }
        });
    }
    return GObject.registerClass({GTypeName: name}, class extends Clutter.ShaderEffect {
        vfunc_get_static_snippet() {
            return Cogl.Snippet.new(Cogl.SnippetHook.FRAGMENT, declarations, code);
        }

        setUniform(uniform, number) {
            this.set_uniform_value(uniform, float(number));
        }
    });
}

const RoundedCornersBase = glslEffect('AuroraThemeRoundedCornersBase', `
    uniform float au_width;
    uniform float au_height;
    uniform float au_target_width;
    uniform float au_target_height;
    uniform float au_radius;
`, `
    vec2 au_half = vec2(au_width, au_height) * 0.5;
    vec2 au_pos = abs((cogl_tex_coord0_in.xy - vec2(0.5)) * vec2(au_target_width, au_target_height));
    vec2 au_q = au_pos - au_half + vec2(au_radius);
    float au_dist = length(max(au_q, 0.0)) + min(max(au_q.x, au_q.y), 0.0) - au_radius;
    cogl_color_out *= clamp(-au_dist, 0.0, 1.0);
`);

const RoundedCorners = GObject.registerClass({
    GTypeName: 'AuroraThemeRoundedCorners',
}, class RoundedCorners extends RoundedCornersBase {
    // the texture an effect draws from is a few pixels larger than the actor
    vfunc_paint_target(...args) {
        const [ok, width, height] = this.get_target_size();
        if (ok) {
            this.setUniform('au_target_width', width);
            this.setUniform('au_target_height', height);
        }
        super.vfunc_paint_target(...args);
    }

    setShape(width, height, radius) {
        this.setUniform('au_width', width);
        this.setUniform('au_height', height);
        this.setUniform('au_radius', Math.min(radius, width / 2, height / 2));
    }
});

// the macOS "vibrancy" of the top bar: the blurred wallpaper a little more colourful and veiled in white, so the glass
// shows even over an even, dark sky, where a blur alone changes nothing
const VibrancyBase = glslEffect('AuroraThemeVibrancyBase', `
    uniform float au_frost;
    uniform float au_saturation;
`, `
    float au_a = max(cogl_color_out.a, 0.0001);
    vec3 au_rgb = cogl_color_out.rgb / au_a;
    float au_grey = dot(au_rgb, vec3(0.2126, 0.7152, 0.0722));
    au_rgb = clamp(mix(vec3(au_grey), au_rgb, au_saturation), 0.0, 1.0);
    au_rgb = mix(au_rgb, vec3(1.0), au_frost);
    cogl_color_out.rgb = au_rgb * au_a;
`);

const Vibrancy = GObject.registerClass({
    GTypeName: 'AuroraThemeVibrancy',
}, class Vibrancy extends VibrancyBase {
    set(frost, saturation) {
        this.setUniform('au_frost', frost);
        this.setUniform('au_saturation', saturation);
        this.queue_repaint();
    }
});

export const Blur = GObject.registerClass({
    GTypeName: 'AuroraThemeBlur',
}, class Blur extends Clutter.Actor {
    // target: the glass surface; host: its ancestor directly in the uiGroup, the blur goes just below it
    // vibrancy: [frost, saturation] for the top bar
    _init(target, host, {wallpaperOnly = false, vibrancy = null} = {}) {
        super._init({name: 'aurora-theme-blur', reactive: false, clip_to_allocation: true, visible: false});
        this._target = target;
        this._host = host;
        this._panel = wallpaperOnly;

        this._blurred = new St.Widget({clip_to_allocation: true, x: -PAD, y: -PAD});
        this._blurred.add_effect(new Shell.BlurEffect({
            mode: Shell.BlurMode.ACTOR, radius: RADIUS * St.ThemeContext.get_for_stage(global.stage).scale_factor, brightness: 1,
        }));
        this.add_child(this._blurred);
        const sources = wallpaperOnly
            ? [Main.layoutManager._backgroundGroup]
            : [global.window_group, Main.layoutManager.overviewGroup];
        // one holder per source; it holds a clone of the source, or with Mutter 50 of each of its children
        this._holders = sources.map(source => {
            const holder = new Clutter.Actor();
            holder._auroraSource = source;
            holder._auroraClones = new Map();
            this._blurred.add_child(holder);
            return holder;
        });
        if (vibrancy) {
            this._vibrancy = new Vibrancy();
            this._vibrancy.set(...vibrancy);
            this.add_effect(this._vibrancy);
        }
        if (!wallpaperOnly) {
            this._corners = new RoundedCorners();
            this.add_effect(this._corners);
        }

        target.connectObject('destroy', () => this.destroy(), 'notify::mapped', () => this._track(),
            'notify::allocation', () => this.queue_redraw(), this);
        this.connect('destroy', () => {
            this._target?.disconnectObject(this);
            if (this._updateId)
                global.stage.disconnect(this._updateId);
            this._updateId = 0;
            this._target = null;
        });
        Main.layoutManager.uiGroup.insert_child_below(this, host);
        this._track();
    }

    setVibrancy(frost, saturation) {
        this._vibrancy?.set(frost, saturation);
    }

    // follow the surface frame by frame, only while it is on the screen
    _track() {
        if (!this._target)
            return;
        const {mapped} = this._target;
        if (mapped && !this._updateId) {
            this._updateId = global.stage.connect('before-update', () => this._sync());
        } else if (!mapped && this._updateId) {
            global.stage.disconnect(this._updateId);
            this._updateId = 0;
        }
        this._sync();
    }

    _sync() {
        const target = this._target;
        if (!target)
            return;
        const inOverview = Main.layoutManager.overviewGroup.visible;
        // nothing from behind the lock screen may show through
        // a surface waiting for a new layout (Quick Settings while it opens) still has its last place: keep the blur on
        // it instead of hiding it, which showed the bare glass for a frame or two
        if (!target.mapped || (this._panel && inOverview) || Main.sessionMode.isLocked) {
            this.visible = false;
            return;
        }
        const parent = this.get_parent();
        if (parent && this.get_next_sibling() !== this._host)
            parent.set_child_below_sibling(this, this._host);

        const extents = target.get_transformed_extents();
        const {x, y} = extents.origin;
        const {width, height} = extents.size;
        // before its first layout an actor reports NaN
        this.visible = [x, y, width, height].every(Number.isFinite) && width >= 1 && height >= 1;
        if (!this.visible)
            return;
        this.opacity = target.get_paint_opacity();
        const scale = width / Math.max(target.width, 1);
        const radius = this._panel ? 0 : target.get_theme_node().get_border_radius(St.Corner.TOPLEFT) * scale;
        if (this._holders[1])
            this._holders[1].visible = inOverview;
        // the clones of single windows follow them on every frame; a clone of a whole group follows by itself
        for (const holder of this._holders) {
            if (holder.visible)
                this._syncClones(holder, x, y);
        }
        const key = [x, y, width, height, radius, inOverview].join();
        if (key === this._key)
            return;
        this._key = key;
        this.set_position(x, y);
        this.set_size(width, height);
        this._blurred.set_size(width + 2 * PAD, height + 2 * PAD);
        this._corners?.setShape(width, height, radius);
    }

    _syncClones(holder, x, y) {
        const group = holder._auroraSource;
        const clones = holder._auroraClones;
        const sources = WHOLE_GROUP_CLONES || group.width >= 1 ? [group] : group.get_children().filter(c => c.visible);
        if (sources.length !== clones.size || sources.some(source => !clones.has(source))) {
            for (const [source, clone] of clones) {
                if (!sources.includes(source)) {
                    clone.destroy();
                    clones.delete(source);
                }
            }
            sources.forEach((source, i) => {
                let clone = clones.get(source);
                if (!clone) {
                    clone = new Clutter.Clone({source});
                    clone.connect('destroy', () => clones.delete(source));
                    clones.set(source, clone);
                    holder.add_child(clone);
                }
                holder.set_child_at_index(clone, i);     // the stacking of the windows
            });
        }
        for (const [source, clone] of clones) {
            const [sx, sy] = source.get_transformed_position().map(v => Number.isFinite(v) ? v : 0);
            clone.set_position(Math.round(sx - x + PAD), Math.round(sy - y + PAD));
        }
    }
});
