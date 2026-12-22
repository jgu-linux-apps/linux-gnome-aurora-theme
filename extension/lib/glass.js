// The hand-made part of the look: the glass surfaces and the gradients, on top of the recoloured theme.
const down = (a, b) => `background-gradient-direction: vertical; background-gradient-start: ${a}; background-gradient-end: ${b};`;
const across = (a, b) => `background-gradient-direction: horizontal; background-gradient-start: ${a}; background-gradient-end: ${b};`;

export function glassCss(p, dark) {
    const onAccent = p.accentText ?? '#ffffff';      // the black variant's silver accent needs dark text
    const glass = `background-color: ${p.glass}; border: 1px solid ${p.rim}; color: ${p.text};`;
    const solid = `background-color: ${p.solid}; border: 1px solid ${p.rim}; color: ${p.text};`;
    const card = `background-color: ${p.card}; border: 1px solid ${p.cardRim}; box-shadow: none; color: ${p.text};`;
    const accent = `background-color: transparent; ${across(p.accent, p.accent2)} color: ${onAccent};`;
    const accentHover = `background-color: transparent; ${across(p.accentHover, p.accent2Hover)} color: ${onAccent};`;
    const on = dark ? '255, 255, 255' : '124, 92, 255';
    return `
/* top bar */
#panel { background-color: ${p.panel} !important;
  border: none; border-bottom: 1px solid ${p.rim}; }
#panel:overview { background-color: transparent !important; border-bottom-color: transparent; }
#panel .panel-button, #panel .panel-button.clock-display, #panel .system-status-icon { color: ${p.text} !important; }
#panel .panel-button:hover, #panel .panel-button:focus, #panel .panel-button.clock-display:hover .clock, #panel .panel-button.clock-display:focus .clock
  { box-shadow: inset 0 0 0 100px rgba(${on}, 0.13); }
#panel .panel-button:active, #panel .panel-button:checked, #panel .panel-button.clock-display:active .clock, #panel .panel-button.clock-display:checked .clock
  { box-shadow: inset 0 0 0 100px rgba(${on}, 0.20); }
#panel .panel-button#panelActivities .workspace-dot { background-color: ${p.text} !important; }
#panel:overview .panel-button#panelActivities .workspace-dot { background-color: ${p.dotOverview} !important; }
/* in the overview Yaru marks the Activities button with a white wash, which the recolouring turns into a grey pill */
#panel:overview .panel-button:focus, #panel:overview .panel-button:hover { box-shadow: inset 0 0 0 100px rgba(${on}, 0.13); }
#panel:overview .panel-button:active, #panel:overview .panel-button:checked { box-shadow: inset 0 0 0 100px rgba(${on}, 0.20); }
#panel:overview .panel-button:active:hover, #panel:overview .panel-button:checked:hover { box-shadow: inset 0 0 0 100px rgba(${on}, 0.24); }
#panel .clock-display .clock { font-weight: 600; }
/* on the lock screen the bar is only white icons on the wallpaper */
#panel.unlock-screen, #panel.login-screen { background-color: transparent !important; border-bottom-color: transparent; }
#panel.unlock-screen .panel-button, #panel.unlock-screen .system-status-icon, #panel.login-screen .panel-button, #panel.login-screen .system-status-icon { color: #ffffff !important; text-shadow: 0 1px 6px rgba(0, 0, 0, 0.35); icon-shadow: 0 1px 4px rgba(0, 0, 0, 0.35); }

/* lock screen (lockscreen.js): white clock and names on the wallpaper, glass cards and password field */
.aurora-lock .aurora-lock-clock { spacing: 0; }
.aurora-lock .aurora-lock-clock .unlock-dialog-clock-date { font-size: 28px; font-weight: 600; color: #ffffff; text-shadow: 0 1px 10px rgba(0, 0, 0, 0.30); }
.aurora-lock .aurora-lock-clock .unlock-dialog-clock-time { font-size: 184px; font-weight: 600; letter-spacing: -3px; color: #f6f3ff; padding: 0; text-shadow: 0 2px 18px rgba(20, 10, 60, 0.35); }
.aurora-lock .unlock-dialog-clock { spacing: 14px; margin-top: 0; }   /* the layout places it: Yaru's 150 px would only steal room from notifications */
.aurora-lock .login-dialog-prompt-layout { margin-top: 0; }
.aurora-lock .unlock-dialog-clock-hint { font-size: 15px; font-weight: 600; color: #ffffff; text-shadow: 0 1px 8px rgba(0, 0, 0, 0.55); }
.aurora-lock .user-icon { border-radius: 999px; border: none; color: ${onAccent}; background-color: ${p.accent}; ${across(p.accent, p.accent2)} box-shadow: 0 4px 16px rgba(20, 10, 60, 0.35); }
.aurora-lock .user-icon.user-avatar { background-gradient-direction: none; background-color: transparent; }   /* the user's own picture shows as it is */
.aurora-lock .user-icon StIcon { color: ${onAccent}; }
.aurora-lock .user-widget.vertical .user-icon { icon-size: 128px; }
.aurora-lock .user-widget.vertical { spacing: 12px; }
.aurora-lock .user-widget.vertical .user-widget-label { font-size: 21px; font-weight: 600; color: #ffffff; text-shadow: 0 1px 8px rgba(0, 0, 0, 0.35); }
.aurora-lock .login-dialog-prompt-entry { width: 290px; border-radius: 21px; padding: 10px 18px; background-color: ${p.lockEntry}; border: 1px solid ${p.rim}; color: ${p.text}; box-shadow: 0 4px 14px ${p.shadow}; caret-color: ${p.text}; selection-background-color: ${p.select}; selected-color: ${p.text}; }
.aurora-lock .login-dialog-prompt-entry:focus, .aurora-lock .login-dialog-prompt-entry:hover { border-color: ${p.selectRim}; background-color: ${p.lockEntry}; box-shadow: 0 4px 14px ${p.shadow} !important; }
.aurora-lock .login-dialog-prompt-entry StLabel.hint-text { color: ${p.text2}; }
.aurora-lock .login-dialog-button.next-button StIcon { margin: 0; }   /* the Shell's '.login-dialog-default-button-well :ltr' margin also hits the arrow and squeezes it */
.aurora-lock .login-dialog-button.next-button { width: 16px; height: 16px; padding: 5px; border-radius: 999px; border: none; color: ${onAccent}; ${across(p.accent, p.accent2)} background-gradient-start: ${p.accent} !important; }   /* the Shell's own 'background-color: transparent !important' is the gradient's start in St */
.aurora-lock .login-dialog-button.next-button:hover, .aurora-lock .login-dialog-button.next-button:focus { ${across(p.accentHover, p.accent2Hover)} background-gradient-start: ${p.accentHover} !important; }
.aurora-lock .login-dialog-button.cancel-button, .aurora-lock .login-dialog-button.switch-user-button, .aurora-lock .login-dialog-button.login-dialog-auth-menu-button { border-radius: 999px; background-color: ${p.lockEntry}; border: 1px solid ${p.rim}; color: ${p.text}; }
.aurora-lock .login-dialog-message, .aurora-lock .login-dialog-message-hint { color: #ffffff; text-shadow: 0 1px 6px rgba(0, 0, 0, 0.40); }
.aurora-lock .login-dialog-message-warning { color: #ffd2dc; text-shadow: 0 1px 6px rgba(0, 0, 0, 0.40); }
.aurora-lock .unlock-dialog-notifications-container { spacing: 10px; }
/* the login screen: users in a row at the bottom, as the lock screen's user (Yaru's own rules here have three classes) */
.aurora-login .login-dialog-user-selection-box { padding: 0 0 54px; spacing: 18px; }
.aurora-login .login-dialog-user-list-view { width: 1200px; padding: 0; }
.aurora-login .login-dialog-user-list-view .login-dialog-user-list { spacing: 36px; margin: 0; padding: 6px 12px; }
.aurora-login .login-dialog-user-list-view .login-dialog-user-list .login-dialog-user-list-item { padding: 12px 18px; border-radius: 26px; color: #ffffff; background-color: transparent; border: none; box-shadow: none !important; }
.aurora-login .login-dialog-user-list-view .login-dialog-user-list .login-dialog-user-list-item:hover { background-color: rgba(255, 255, 255, 0.12); }
.aurora-login .login-dialog-user-list-view .login-dialog-user-list .login-dialog-user-list-item:focus, .aurora-login .login-dialog-user-list-view .login-dialog-user-list .login-dialog-user-list-item:selected { background-color: rgba(255, 255, 255, 0.14); box-shadow: inset 0 0 0 2px ${p.selectRim} !important; }
.aurora-login .login-dialog-user-list-view .login-dialog-user-list .login-dialog-user-list-item .user-widget.vertical .user-icon { icon-size: 112px; }
.aurora-login .login-dialog-user-list-view .login-dialog-user-list .login-dialog-user-list-item .user-widget.vertical .user-widget-label { font-size: 21px; }
.aurora-login .login-dialog-not-listed-button { padding: 7px 16px; border-radius: 999px; background-color: ${p.lockEntry}; border: 1px solid ${p.rim}; }
.aurora-login .login-dialog-not-listed-button:hover, .aurora-login .login-dialog-not-listed-button:focus { border-color: ${p.selectRim}; }
.aurora-login .login-dialog-not-listed-label { color: ${p.text}; font-size: 14px; font-weight: 600; text-shadow: none; }
.aurora-login .login-dialog-bottom-button-group .login-dialog-button { border-radius: 999px; background-color: ${p.lockEntry}; border: 1px solid ${p.rim}; color: ${p.text}; }
.aurora-login .login-dialog-logo-bin { opacity: 0; }
.aurora-login-fallback { background-color: #241a52; ${p.tone === 'black' ? down('#18181b', '#000000') : down('#2b1f66', '#0e3a5a')} }
.aurora-lock .unlock-dialog-notifications-container .unlock-dialog-notification-source, .aurora-lock .unlock-dialog-notifications-container .message
  { background-color: ${p.lockCard}; border: 1px solid ${p.rim}; border-radius: 20px; color: ${p.text}; box-shadow: none; }   /* a shadow here is drawn square and cut by the scroll view */
.aurora-lock .unlock-dialog-notification-label, .aurora-lock .unlock-dialog-notification-count-text, .aurora-lock .unlock-dialog-notifications-container .message-title,
.aurora-lock .unlock-dialog-notifications-container .message-body, .aurora-lock .unlock-dialog-notifications-container .message-source-title { color: ${p.text}; }

/* menus: calendar, Quick Settings, right-click menus, app menus */
.popup-menu-content, .candidate-popup-content { ${glass} border-radius: 18px; box-shadow: 0 3px 10px ${p.shadow}; }
.datemenu-popover, .quick-settings { border-radius: 22px; box-shadow: 0 4px 14px ${p.shadow}; }
.popup-menu-item { border-radius: 10px; }
.popup-menu-item:hover, .popup-menu-item:selected, .popup-menu-item:focus { background-color: ${p.select} !important; color: ${p.text}; }
.popup-menu-item:active { background-color: ${p.selectActive} !important; }
.message-list-controls .message-list-clear-button { ${card} }
.message-list-controls .message-list-clear-button:hover { background-color: ${p.select}; }
.message-list-controls .message-list-clear-button:insensitive { background-color: transparent; color: ${p.text3}; }
.popup-menu-item:checked { background-color: ${p.card}; }
.popup-sub-menu { background-color: transparent; border: none; }
.popup-separator-menu-item .popup-separator-menu-item-separator { background-color: ${p.cardRim}; }

/* calendar and notifications */
.events-button, .world-clocks-button, .weather-button, .events-button:insensitive, .world-clocks-button:insensitive, .weather-button:insensitive { ${card} border-radius: 15px; }
.events-button:hover, .world-clocks-button:hover, .weather-button:hover, .events-button:focus, .world-clocks-button:focus, .weather-button:focus { background-color: ${p.cardHover}; }
.message { ${card} background-color: ${p.message}; border-radius: 15px; }
.message:hover, .message:focus { background-color: ${p.messageHover}; }
.message-list { border-color: ${p.cardRim}; }
.calendar .calendar-day, .calendar .calendar-day-heading, .calendar .calendar-week-number, .calendar .calendar-month-header .calendar-month-label,
.calendar .calendar-month-header .pager-button, .datemenu-today-button,
.calendar .calendar-day-heading:insensitive, .calendar .calendar-month-header .calendar-month-label:insensitive { background-color: transparent; border-color: transparent; box-shadow: none; }
.calendar .calendar-day:hover, .calendar .calendar-day:focus, .calendar .calendar-month-header .pager-button:hover, .calendar .calendar-month-header .pager-button:focus,
.datemenu-today-button:hover, .datemenu-today-button:focus { background-color: ${p.cardHover}; }
.calendar .calendar-day:selected { background-color: ${p.cardActive}; color: ${p.text}; }
.calendar .calendar-today, .calendar .calendar-today:hover, .calendar .calendar-today:focus, .calendar .calendar-today:selected, .calendar .calendar-today:active
  { background-color: transparent; ${p.today ? `background-color: ${p.today};` : down(dark ? '#a855f7' : p.accent, p.accent2)} color: ${onAccent}; font-weight: bold; }

/* Quick Settings (the arrow half of a toggle is an icon button too, so those rules go first) */
.quick-settings .icon-button { background-color: ${p.card}; color: ${p.text}; box-shadow: none; }
.quick-settings .icon-button:hover, .quick-settings .icon-button:focus { background-color: ${p.cardHover}; }
.quick-settings .icon-button:active, .quick-settings .icon-button:checked { background-color: ${p.cardActive}; }
.quick-slider .icon-button { background-color: transparent; }
.quick-toggle, .quick-toggle-has-menu .quick-toggle, .quick-settings .quick-toggle-menu-button { background-color: ${p.card}; border: none; box-shadow: none; color: ${p.text}; }
.quick-toggle-has-menu, .quick-toggle-has-menu:checked { background-color: transparent; }
.quick-toggle:hover, .quick-toggle:focus, .quick-toggle-has-menu .quick-toggle:hover, .quick-toggle-has-menu .quick-toggle:focus,
.quick-settings .quick-toggle-menu-button:hover, .quick-settings .quick-toggle-menu-button:focus { background-color: ${p.cardHover}; }
.quick-toggle:active, .quick-settings .quick-toggle-menu-button:active { background-color: ${p.cardActive}; }
.quick-toggle:checked, .quick-toggle-has-menu .quick-toggle:checked { ${accent} }
.quick-toggle:checked:hover, .quick-toggle:checked:focus, .quick-toggle-has-menu .quick-toggle:checked:hover, .quick-toggle-has-menu .quick-toggle:checked:focus { ${accentHover} }
.quick-settings .quick-toggle-menu-button:checked { background-color: ${p.accent2}; color: ${onAccent}; }
.quick-settings .quick-toggle-menu-button:checked:hover, .quick-settings .quick-toggle-menu-button:checked:focus { background-color: ${p.accent2Hover}; }
.quick-toggle-has-menu .quick-toggle-separator, .quick-toggle-has-menu:checked .quick-toggle-separator { background-color: ${p.cardRim}; }
.quick-toggle-menu, .quick-toggle-menu:insensitive { ${solid} border-radius: 18px; box-shadow: 0 3px 10px ${p.shadow}; }
.quick-toggle-menu .header .icon.active { ${accent} }
.background-app-item { background-color: ${p.card}; }
.slider { color: ${p.knob}; -barlevel-background-color: ${p.track}; -barlevel-active-background-color: ${p.accent}; }

/* pop-ups over the windows */
.notification-banner, .notification-banner:hover, .notification-banner:focus { ${glass} border-radius: 18px; box-shadow: 0 3px 10px ${p.shadow}; }
.osd-window, .workspace-switcher { ${glass} box-shadow: 0 3px 10px ${p.shadow}; }
.osd-window .level { -barlevel-background-color: ${p.track}; -barlevel-active-background-color: ${p.accent}; }
.ws-switcher-indicator { background-color: ${p.track}; }
.ws-switcher-indicator:active { background-color: ${p.accent}; }
.switcher-list { ${glass} border-radius: 22px; box-shadow: 0 4px 14px ${p.shadow}; }
.switcher-list .item-box { background-color: transparent; border-radius: 14px; }
.switcher-list .item-box:hover { background-color: ${p.card}; }
.switcher-list .item-box:selected { background-color: ${p.select}; box-shadow: inset 0 0 0 2px ${p.selectRim} !important; }
.dash-label, .window-caption, .screenshot-ui-tooltip { ${solid} }

/* dialogs */
.modal-dialog { ${glass} border-radius: 22px; box-shadow: 0 4px 14px ${p.shadow}; }
.modal-dialog .modal-dialog-button { background-color: ${p.card}; color: ${p.text}; border-radius: 12px; }
.modal-dialog .modal-dialog-button:hover, .modal-dialog .modal-dialog-button:focus { background-color: ${p.cardHover}; }
.modal-dialog .modal-dialog-button:default { ${accent} }
.modal-dialog .modal-dialog-button:default:hover, .modal-dialog .modal-dialog-button:default:focus { ${accentHover} }
.screenshot-ui-panel { ${solid} }
.screenshot-ui-capture-button { border-color: ${p.accent}; }

/* overview */
.page-indicator .page-indicator-icon, .app-grid-running-dot { background-color: ${p.text}; }
.overview-tile, .overview-tile:focus, .overview-tile:hover, .grid-search-result, .grid-search-result:focus, .search-entry StLabel.hint-text, .search-section-content, .list-search-result-title, .app-folder-dialog .folder-name-container .folder-name-label { color: ${p.text}; }
.list-search-result .list-search-result-description, .search-entry StLabel.hint-text { color: ${p.text2}; }
#overviewGroup { background-color: transparent; ${down(p.overviewTop, p.overviewBottom)} }
.search-entry { background-color: ${p.card}; border: 1px solid ${p.cardRim}; color: ${p.text}; }
.search-entry:hover, .search-entry:focus { background-color: ${p.cardHover}; border-color: ${p.accent}; }
.search-section-content { ${card} }
.dash-background { ${glass} }
.app-folder-dialog { ${solid} }
.overview-tile.app-folder { background-color: ${p.card}; }
.tile-preview { background-color: ${p.tile ?? 'rgba(139, 92, 246, 0.28)'}; border: 1px solid ${p.accent}; }
`;
}
