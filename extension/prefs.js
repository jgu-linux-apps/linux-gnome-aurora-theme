// Settings window of Aurora Theme.
import Adw from 'gi://Adw';
import Gio from 'gi://Gio';
import GLib from 'gi://GLib';
import {ExtensionPreferences} from 'resource:///org/gnome/Shell/Extensions/js/extensions/prefs.js';

const polish = GLib.get_language_names().some(l => l.startsWith('pl'));

export default class AuroraPrefs extends ExtensionPreferences {
    fillPreferencesWindow(window) {
        const t = polish ? {
            look: 'Wygląd', blur: 'Rozmycie', blurSub: 'Rozmyte tło za paskiem, menu, okienkami i oknami aplikacji. Wyłączone: te same kolory, prawie pełne.',
            apps: 'Motyw w aplikacjach', appsSub: 'Pliki, Kalkulator, Ustawienia i inne aplikacje GTK też w kolorach Aurory.',
            icons: 'Ikony Aurora', iconsSub: 'Ikony Aurora-Icons-Dark lub -Light, zgodnie z trybem. Wyłączone: wracają ikony wybrane wcześniej.',
            mode: 'Tryb jasny i ciemny', modeSub: 'Przełącza się razem z ustawieniem „Styl” GNOME.',
        } : {
            look: 'Look', blur: 'Blur', blurSub: 'Blur what is behind the top bar, menus, pop-ups and app windows. Off: the same colours, nearly solid.',
            apps: 'Theme apps too', appsSub: 'Files, Calculator, Settings and other GTK apps in Aurora colours as well.',
            icons: 'Aurora icons', iconsSub: 'Aurora-Icons-Dark or -Light, to match the mode. Off: the icons chosen before come back.',
            mode: 'Light and dark', modeSub: 'Follows the GNOME Style setting.',
        };
        const settings = this.getSettings();
        const page = new Adw.PreferencesPage({icon_name: 'applications-graphics-symbolic'});
        const group = new Adw.PreferencesGroup({title: t.look, description: t.modeSub});
        for (const [key, title, subtitle] of [['blur', t.blur, t.blurSub], ['apps', t.apps, t.appsSub], ['icons', t.icons, t.iconsSub]]) {
            const row = new Adw.SwitchRow({title, subtitle});
            settings.bind(key, row, 'active', Gio.SettingsBindFlags.DEFAULT);
            group.add(row);
        }
        page.add(group);
        window.add(page);
        window.set_default_size(560, 440);
    }
}
