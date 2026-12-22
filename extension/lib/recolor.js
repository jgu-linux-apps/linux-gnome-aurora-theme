// Turns the stylesheet of the running Shell (Ubuntu's Yaru) into Aurora colours.
//
// Only the colour declarations are kept, under the same selectors, so every state of every widget is covered
// and sizes, spacing and fonts stay Yaru's. It works on the theme that is installed, so it follows its updates.
const COLOR_PROPS = /^(color|background|background-color|border|border-(top|right|bottom|left|color)|border-(top|right|bottom|left)-color|outline|box-shadow|text-shadow|caret-color|selection-background-color|selected-color|-barlevel-[a-z-]*color|-arrow-[a-z-]*color|warning-color|error-color|success-color)$/;
const LITERAL = /#[0-9a-fA-F]{6}\b|#[0-9a-fA-F]{3}\b|rgba?\([^()]*\)|\b(?:white|black)\b/g;
// the lock and login screens and the Ubuntu Dock keep their own colours
const SKIP = /unlock|login-|#lockDialog|screen-shield|dashtodock/;

function parse(text) {
    if (text === 'white')
        return [255, 255, 255, 1];
    if (text === 'black')
        return [0, 0, 0, 1];
    if (text.startsWith('#')) {
        let hex = text.slice(1);
        if (hex.length === 3)
            hex = [...hex].map(c => c + c).join('');
        return [0, 2, 4].map(i => parseInt(hex.slice(i, i + 2), 16)).concat(1);
    }
    const n = text.match(/[\d.]+/g)?.map(Number) ?? [];
    return n.length >= 3 ? [n[0], n[1], n[2], n[3] ?? 1] : null;
}

const mix = (a, b, t) => a.map((v, i) => v + (b[i] - v) * t);

// greys -> the navy (dark end) to lavender-white (light end) scale; real colours (red, orange…) stay
const STOPS = {
    dark: [[0, [5, 6, 14]], [0.08, [12, 14, 26]], [0.22, [33, 30, 66]], [0.36, [62, 57, 104]], [0.70, [170, 168, 206]], [1, [240, 239, 255]]],
    light: [[0, [16, 12, 34]], [0.14, [31, 26, 58]], [0.45, [100, 93, 140]], [0.85, [205, 196, 234]], [0.95, [226, 219, 246]], [1, [247, 245, 255]]],
    // the black variant: neutral greys down to black
    black: [[0, [0, 0, 0]], [0.08, [8, 8, 10]], [0.22, [26, 26, 29]], [0.36, [52, 52, 56]], [0.70, [168, 168, 174]], [1, [245, 245, 247]]],
};
// tone: 'dark' | 'light' | 'black', or true / false for dark / light
const toneOf = tone => typeof tone === 'string' ? tone : tone ? 'dark' : 'light';

function scale(l, tone) {
    const stops = STOPS[toneOf(tone)];
    for (let i = 1; i < stops.length; i++) {
        if (l <= stops[i][0]) {
            const [l0, c0] = stops[i - 1];
            const [l1, c1] = stops[i];
            return mix(c0, c1, (l - l0) / (l1 - l0));
        }
    }
    return stops.at(-1)[1];
}

const isGrey = ([r, g, b]) => Math.max(r, g, b) - Math.min(r, g, b) <= 14;
// the black variant has no violet: Yaru-purple's accent (a blue violet) becomes a grey of the same lightness
function isViolet([r, g, b]) {
    const max = Math.max(r, g, b), min = Math.min(r, g, b);
    if (max - min <= 14 || b !== max)
        return false;
    const hue = 60 * (4 + (r - g) / (max - min));
    return hue >= 225 && hue <= 300;
}
const lightness = ([r, g, b]) => (r + g + b) / 765;

export function recolorLiteral(text, dark, invert = false) {
    const c = parse(text);
    if (!c)
        return text;
    if (!isGrey(c) && !(toneOf(dark) === 'black' && isViolet(c)))
        return text;
    const a = c[3];
    const l = lightness(c);
    const [nr, ng, nb] = scale(invert ? 1 - l : l, dark).map(Math.round);
    return a < 1 ? `rgba(${nr}, ${ng}, ${nb}, ${a})` : `#${[nr, ng, nb].map(v => v.toString(16).padStart(2, '0')).join('')}`;
}

// Yaru's light theme keeps some places dark (overview, app switcher, screenshot tool, pop-ups). Here they are light
// too, so their dark backgrounds and light texts have to swap ends of the scale.
function isDarkPlace(name, value, onColour) {
    const literals = (value.match(LITERAL) ?? []).map(parse).filter(c => c && isGrey(c));
    if (!literals.length)
        return false;
    if (name === 'color' || name === 'caret-color')
        return !onColour && literals.every(c => lightness(c) > 0.75);
    if (name === 'text-shadow' || /^(outline|warning|error|success)/.test(name))
        return false;
    const shadow = name === 'box-shadow' && !value.includes('inset');
    return !shadow && literals.some(c => (c[3] > 0.6 && lightness(c) < 0.45) || (c[0] === 242 && c[3] < 1));
}

export function recolor(css, palette, dark) {
    const out = [];
    const tone = palette.tone ?? toneOf(dark);
    const rules = css.replace(/\/\*[\s\S]*?\*\//g, '').matchAll(/([^{}]+)\{([^{}]*)\}/g);
    for (const [, rawSelector, body] of rules) {
        if (rawSelector.includes('@'))
            continue;
        const selectors = rawSelector.split(',').map(s => s.trim().replace(/\s+/g, ' ')).filter(s => s && !SKIP.test(s));
        if (!selectors.length)
            continue;
        const kept = [];
        // light text on a coloured button (accent, red, orange) stays light
        const background = body.match(/background(?:-color)?\s*:([^;]*)/)?.[1] ?? '';
        const onColour = (background.includes('accent') && !background.includes('st-mix')) || (body.match(LITERAL) ?? []).map(parse).some(c => c && !isGrey(c));
        const onAccent = background.includes('-st-accent-color') && !background.includes('st-mix');
        for (const part of body.split(';')) {
            const at = part.indexOf(':');
            if (at < 0)
                continue;
            const name = part.slice(0, at).trim();
            if (!COLOR_PROPS.test(name))
                continue;
            const raw = part.slice(at + 1).trim();
            // the silver accent of the black variant: the light text on it turns dark
            if (palette.accentText && name === 'color' && onAccent) {
                kept.push(`color: ${palette.accentText};`);
                continue;
            }
            const invert = !dark && isDarkPlace(name, raw, onColour);
            const value = raw
                .replace(LITERAL, t => recolorLiteral(t, tone, invert))
                .replace(/-st-accent-fg-color/g, palette.accentText ?? '#ffffff')
                .replace(/-st-accent-color/g, palette.accent);
            kept.push(`${name}: ${value};`);
        }
        if (kept.length)
            out.push(`${selectors.join(', ')} { ${kept.join(' ')} }`);
    }
    return out.join('\n');
}

// a whole stylesheet, everything kept but the greys (for the GTK 3 theme)
export function recolorAll(css, dark) {
    return css.replace(LITERAL, t => recolorLiteral(t, dark));
}
