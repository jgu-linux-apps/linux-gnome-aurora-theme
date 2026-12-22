# Aurora Icons — projekt i plan

Motyw ikon do Aurora Theme (Ubuntu 26.10 / GNOME 51), w dwóch wariantach: ciemnym i jasnym.
Stan: projekt plus 31 przykładowych ikon. Nic nie jest zainstalowane ani włączone.

## 1. Język wizualny (wzięty z ikon JGu Linux Apps)

| | Ciemny (`Aurora-Icons-Dark`) | Jasny (`Aurora-Icons-Light`) |
|---|---|---|
| Kafel | squircle, granatowy gradient `#262b52 → #0f1120` | squircle, gradient rodziny kolorów |
| Glif | gradient rodziny kolorów | biały `#ffffff → #eef2ff` |
| Detale | wycięcia (prześwituje kafel) | wycięcia (prześwituje kafel) |
| Obramowanie | **brak** | **brak** |

- **Jak macOS, bez przesady** (decyzja z 2026-12-22):
  - kafel to **squircle**, czyli superelipsa n=5 z ciągłym narożnikiem jak w macOS, 228 px na siatce 256 (margines na cień);
  - **miękki cień pod kaflem** (dy 4, rozmycie 4, krycie 30% w ciemnym, 20% w jasnym);
  - **połysk u góry**: biel 8% w ciemnym, 24% w jasnym, zanika do ok. 2/3 wysokości. To wypełnienie, nie krawędź;
  - **głębia glifu**: mały cień pod glifem (czarny w ciemnym, w kolorze rodziny w jasnym) i drugi plan `#ALT` w jaśniejszym tonie (tył folderu, druga kartka, ściana sześcianu, druga dymka);
  - **bez** szklanych obwódek Liquid Glass, odbić i ilustracyjnej szczegółowości. Glif zostaje prosty, w stylu Aurory.
- Glif mieści się w polu ok. 48–208 px. Proste, pełne kształty, kreska co najmniej 9 px (przy 16 px to ok. 0,6 px, a detale wciąż widać).
- Obramowania nadal nie ma: bryłę dają gradient, połysk i cień.
- **Kolor niesie znaczenie**: rodzina kolorów wynika z kategorii aplikacji, a dla marek z barwy marki.

| Rodzina | Ciemny glif | Jasny kafel | Do czego |
|---|---|---|---|
| aurora | `#a855f7 → #22d3ee` | `#7c5cff → #22b8e6` | system, pulpit, własne Aurory |
| teal | `#2dd4bf → #60a5fa` | `#0d9488 → #2563eb` | narzędzia systemowe, monitoring, bezpieczeństwo |
| ocean | `#22d3ee → #3b82f6` | `#0891b2 → #2563eb` | internet, sieć, tekst biurowy, wirtualizacja |
| mint | `#2ee59d → #22b8e6` | `#059669 → #0891b2` | komunikacja, kontakty, arkusze |
| dusk | `#22d3ee → #8b5cf6 → #ec4899` | `#4f46e5 → #9333ea → #db2777` | grafika, projektowanie |
| ember | `#fbbf24 → #f97316 → #ec4899` | `#ea580c → #db2777` | media, zdjęcia, prezentacje, gry |
| rose | `#ff7a7a → #e11d48` | `#e11d48 → #9f1239` | muzyka, audio, czerwone marki |
| gold | `#fde047 → #f59e0b` | `#f59e0b → #ea580c` | czas, pogoda, klucze, notatki |

### Czytelność na pasku i w doku (sprawdzone na podglądzie)

- **Ciemny pasek** `#1e173c` i ciemny przegląd: kafel prawie zlewa się z tłem. Kształt niesie jasny glif, tak jak w Twoich aplikacjach `linux-*`. Czytelne przy 16 px.
- **Jasny pasek** `#c0b4e6` i jasne okno `#e2dbf6`: kafel jest nasycony i ciemniejszy od tła, glif biały. Czytelne przy 16 px.
- Ikony **symboliczne** (ikony stanu na pasku, przyciski w aplikacjach) zostają z Adwaity. GNOME sam je przekolorowuje: białe na ciemnym, ciemne na jasnym. Nie rysujemy ich na początek.

## 2. Jak to działa technicznie

```
src/glyphs/*.svg     glif jednym kolorem: #MAIN (glif), #ALT (drugi plan, jaśniejszy), #CUT (wycięcie), #TOP (nad wycięciem)
src/families.json    rodziny kolorów
src/catalog.json     glif + rodzina + nazwy Icon=, na które ikona odpowiada
tools/build.py       generuje build/Aurora-Icons-Dark i build/Aurora-Icons-Light oraz podgląd
tools/coverage.py    raport: które z TWOICH aplikacji już mają ikonę Aurora
```

- **Jeden rysunek, dwa warianty**: rysujemy sam glif, a generator robi z niego ikonę ciemną i jasną. Setki ikon to setki glifów, nie setki ręcznie kolorowanych par.
- **Papirus jako źródło nazw, nie grafik.** Papirus ma 8321 nazw ikon aplikacji na 3781 plikach. Pozostałe nazwy to aliasy (na przykład `firefox`, `org.mozilla.firefox`, `firefox-esr` itd.). Generator czyta te aliasy z zainstalowanego Papirusa i dodaje je jako dowiązania. Po etapie 1 87 glifów (93 ikony) daje **607 nazw** w każdym motywie. Nazwy wpisane w katalogu mają pierwszeństwo przed aliasami Papirusa. Grafik Papirusa (GPL-3) nie kopiujemy. Glify rysujemy sami.
- **Przełączanie ciemny/jasny**: GNOME nie zmienia motywu ikon razem ze schematem kolorów. Zrobi to rozszerzenie Aurora Theme: przy zmianie `color-scheme` ustawi `icon-theme` na Dark albo Light. To mała zmiana w Aurora Theme, którą zrobimy, gdy przyjdzie pora.
- **Dziedziczenie**: `Inherits=Papirus-Dark|Papirus-Light,Adwaita,hicolor`. Czego jeszcze nie narysowaliśmy, przyjdzie z Papirusa (spójny, płaski styl), a nie z przypadkowego hicolor.

## 3. Twoje aplikacje po etapie 1 (raport `tools/coverage.py`, 2026-12-22)

| Grupa | Ile | Co z nimi |
|---|---|---|
| ma ikonę Aurora | 63 | całe GNOME, narzędzia Ubuntu i wszystkie Twoje aplikacje spoza serii `linux-*` |
| tylko Papirus | 1 | The Witcher 3 (okładka gry ze Steama: zostaje) |
| własna ikona aplikacji | 30 | JGu Linux Apps (zostają bez zmian, już pasują), Bluesky, Viber-web, UBOAT |
| `Icon=` to ścieżka do pliku | 22 | snapy: ikona Aurora już jest, potrzebna jest naprawa launcherów (niżej) |
| brak | 3 | wpisy pomocnicze (TeXInfo, Input Method, macOS Tahoe) |

**Snapy**: jeśli w `.desktop` jest `Icon=/snap/...png`, żaden motyw ikon tego nie zmieni. `tools/fix-desktop.py` kopiuje takie launchery do `~/.local/share/applications/` z `Icon=<nazwa z motywu>` i dopisuje znacznik, więc `--undo` usuwa dokładnie te kopie. Bez flag tylko pokazuje, co by zrobił: dziś 23 launchery (Firefox, Steam, GIMP, Inkscape, LibreOffice ×7, Brave, Audacity, App Center ×3, Firmware Updater ×2, Security Center, Music Radar, Teams). **Uruchomione z `--apply` 2026-12-22 na prośbę użytkownika** (21 launcherów). Cofnięcie: `tools/fix-desktop.py --undo`.
Ograniczenie: kopia nie aktualizuje się razem ze snapem. Po dużej zmianie snapa trzeba ją odtworzyć (`--undo`, potem `--apply`). ZapZap miał już Twoją własną kopię launchera. Zmieniłem w niej `Icon=` na `zapzap`, a oryginał jest w `~/.local/share/aurora-icons-backup/`.

Ikony marek: Firefox to lis (rodzina ember) wokół globusa w kolorze drugiej rodziny (`"accent": "aurora"` w katalogu: plan `#ALT` dostaje wtedy pełny gradient innej rodziny), Brave to głowa lwa, LibreOffice (start) to kartka z siatką 2×2 modułów, App Center to pomarańczowa torba.


### Wersja 2026-12-22 (po zrzucie siatki aplikacji)

- `coverage.py` sprawdza teraz ikonę tak jak GTK, z zainstalowanym motywem, i przegląda launchery jak GNOME (kopie użytkownika najpierw, podkatalogi typu `wine/`, `OnlyShowIn`/`NotShowIn`). Stary raport przeoczył Vibera, Bluesky, iTunes (Wine), macOS Tahoe i dwie gry.
- `install.sh` podmienia katalog motywu jednym `mv --exchange`. Wcześniej usuwał go i kopiował od nowa, a GNOME Shell zaglądający w tej chwili zapamiętywał ikony jako brakujące (pusty ZapZap, stare ikony snapów).
- Dodane: Viber, Bluesky (nazwy `jaro-*`), iTunes i About iTunes z Wine, macOS Tahoe (launcher dostał `Icon=reims-macos-tahoe`, oryginał w `~/.local/share/aurora-icons-backup/`), The Witcher 3 (miecz), UBOAT (okręt podwodny). Aliasy Papirusa `steam_icon_*` nie trafiają już do logo Steama.
- Pierwsza porcja z listy Papirusa (122 ikony, 70 nowych glifów): przeglądarki (Opera, Vivaldi, Edge, Tor, LibreWolf, Zen), komunikatory (Discord, Telegram, Signal, Slack, Skype, Element, Evolution, Geary, HexChat, Pidgin, Mumble, TeamSpeak), Google (Zdjęcia, Gmail, Dysk, Dokumenty, Arkusze, Prezentacje, Mapy, Meet, YouTube, YouTube Music, Keep, Tłumacz, Chat, Earth), serwisy (Netflix, Reddit, Facebook, Instagram, GitHub, GitLab, Figma, Spotify, SoundCloud, Tidal, Deezer), media (VLC, Kodi, Celluloid, HandBrake, Kdenlive, Shotcut, Blender, darktable, RawTherapee, digiKam, Flameshot, nagrywarki), programowanie (VS Code, VSCodium, IntelliJ, PyCharm, Android Studio, Sublime, GitKraken, Postman, Docker, Builder, Meld, Wireshark, terminale), biuro (ONLYOFFICE, Obsidian, Joplin, Notion, Calibre, Zotero, Xournal++, Okular, menedżery plików i archiwów), system (Timeshift, BleachBit, Stacer, htop, VirtualBox, qBittorrent, Deluge, FileZilla, Syncthing, Nextcloud, Dropbox, Bitwarden, 1Password, AnyDesk, TeamViewer, Etcher, Ventoy, Wine) i gry (Lutris, Heroic, Epic, itch, Bottles, Minecraft, RetroArch).
- Viber przerysowany na wzór oryginału (dymek, słuchawka, fale sygnału) w nowej rodzinie `violet`, żeby nie przypominał Linux Google Chat.
- Razem 216 ikon, 1049 nazw w każdym motywie. U Ciebie bez ikony Aurora zostały tylko JGu Linux Apps (zgodnie z założeniem).

### Etap 2a — gotowe (2026-12-22)

Druga porcja z listy Papirusa: 81 ikon, 30 nowych glifów marek, 294 ikony i 1387 nazw w każdym motywie. Projekt ikon leży teraz w repo motywu (`icons/`).

- **Nowe glify marek:** HandBrake (ananas, zastąpił kieliszek), Notion, Prism Launcher, Anki, Dolphin, PPSSPP, Insomnia, IntelliJ IDEA i PyCharm (w stylu JetBrains), Neovim, Emacs, Mattermost, Shortwave, gPodder i Pocket Casts, MuseScore, Hydrogen, Godot, Blueman, Ghostty, Alacritty, czytniki RSS (NewsFlash, Liferea, Fluent Reader), Mastodon (Tootle, Tuba), Plex, Jellyfin, Microsoft Word, Excel, PowerPoint, Outlook i OneNote, Hugin.
- **Istniejące glify w nowych kolorach:** Zoom, Jitsi Meet, Code OSS, Sublime Merge, Proton Mail i Proton VPN, Mullvad, Rocket.Chat, Elisa, Amberol, EasyEffects, Ardour, LMMS, REAPER, Mixxx, OpenSCAD, FreeCAD, KiCad, LibreCAD, Scribus, Pinta, Drawing, MyPaint, KolourPaint, ksnip, dconf Editor, Synaptic, GDebi, Warehouse, Flatseal, Mission Center, btop, QEMU, RustDesk, Stremio, FreeTube, GeForce NOW, Chiaki, PCSX2, Fractal, Foliate, Zathura, Rnote, Qalculate, SpeedCrunch, Yakuake, Warp, X.
- Do istniejących wpisów doszły nazwy z flatpaków i snapów (Kooha, GNOME Tweaks, Extension Manager, WezTerm). Każda aplikacja ma jedną ikonę.
- Nowe narzędzie `tools/sheet.py --from N` renderuje arkusz przeglądowy samej porcji (96/48/24 px na ciemnym i jasnym panelu Aurory). Arkusze tej porcji: `build/batch2a-1.png`, `build/batch2a-2.png`.
- Glif `glass` (kieliszek) nie jest już używany. Został na zapas.

### Etap 2b — gotowe (2026-12-22)

Pełny GNOME: 97 ikon, 30 nowych glifów, razem 391 ikon i 1696 nazw w każdym motywie.

- **Gry GNOME (24):** pasjans Aisleriot (karty), Szachy (skoczek), Krzyżówki, Cztery w rzędzie, Hitori i Sudoku (siatka z cyframi), Klotski, Taquin, Tetravex i 2048 (klocki w różnych kolorach), Lights Off, Mahjongg, Saper, Nibbles (wąż), Quadrapassel, Reversi, Roboty (robot), Swell Foop i Five or More (kule), Tali (kości), Atomix (atom), gbrainy, GNOME Games, Highscore.
- **Aplikacje GNOME i GNOME Circle (73):** Dialect, Authenticator, Decoder (kod QR), Eyedropper (pipeta), Curtail, Text Pieces, Blanket (liść), Black Box, Fragments, Metadata Cleaner, Komikku, Emulsion, Mousai, Brasero i Sound Juicer (płyta), Break Timer (kubek), Calls i GSConnect/KDE Connect (słuchawka), Cheese, Devhelp, Dia, Słownik, EasyTAG (etykieta), Firmware, Font Manager, Czcionki i Typography (litery Aa), GHex (sześciokąt), GTG i To Do/Planify (lista zadań), Genius, Glade, Gtranslator, Hamster, Keysign, Network Displays (ekran z falami), Notatki, OCRFeeder, Secrets, Zdjęcia, Podcasty, Polari, Przepisy (czapka kucharza), Solanum (pomidor), Usage, Citations i Apostrophe (cudzysłów), Iotas, Pika Backup, narzędzia GNOME Design (App Icon Preview, Banner Viewer, Contrast, Emblem, Icon Library, Lorem, Palette, Symbolic Preview, Vector Slicer), D-Feet, D-Spy, gThumb, frogr, gedit, gitg, Identity, Video Trimmer, gLabels, GNOME LaTeX, Parabolic, Commit, Junction, Tangram.
- Pominięte celowo (przestarzałe albo techniczne): Adwaita Demo, Empathy, Eolie, Epiphany Canary, Passbook, Pinpoint, Social, Tau, Cowsay, CaptivePortal, OfficeRunner, Documents, ColorViewer, ChromeGnomeShell.
- Polari miał najpierw glif Signala (dymek z przerywaną obwódką). Dostał zwykły dymek czatu, żeby się nie myliły.
- Arkusze: `build/batch2b-1.png`, `build/batch2b-2.png`.

### Etap 4a — foldery i kosz, gotowe (2026-12-22)

Foldery z Papirusa (niebieskie) zastąpione folderami Aurora w obu wariantach: 32 rodzaje folderów i kosz (pusty i pełny), 109 nazw.

- **Kształt jak w macOS, po naszemu:** tylny płat z zakładką i szerszy przedni płat w gradiencie Aurory (fiolet → cyjan), bez obwódki, z cieniem i jasnym refleksem na górnej krawędzi. Ciemny wariant jest głębszy, jasny jaśniejszy.
- **Emblemat wytłoczony** w przednim płacie: ciemniejszy odcień folderu z jasną krawędzią pod spodem. Emblematem może być dowolny glif z `src/glyphs`. Nowe glify: `home`, `monitor`.
- **Pokryte:** katalog domowy, Pulpit, Dokumenty, Pobrane, Muzyka, Obrazy, Wideo, Szablony, Publiczny, Projekty (i development/code), git, sieć/zdalne, chmury (Nextcloud, Dropbox, Dysk Google i inne), snap, gry, Steam, Wine, ulubione, ostatnie, kopia zapasowa, zablokowane, książki, aparat, poczta, Android, CD, Syncthing, maszyny wirtualne.
- Dane w `src/places.json`, rysowanie w `tools/places.py`, arkusz `tools/places_sheet.py` (na kolorach okna Aurory) → `build/places.png`.
- Makieta `mockups/home_folders.py` porównała wersję A (gradient fiolet → cyjan) z B (spokojny barwinek, bliżej macOS). **Decyzja z 2026-12-22: zostaje A**, bo jest czytelniejsza na jasnym lawendowym oknie i spójna z ikonami aplikacji.
- Ikony symboliczne w pasku bocznym Plików (`*-symbolic`) zostają bez zmian, bo motyw już je przekolorowuje.

### Etap 4b — urządzenia i typy plików, gotowe (2026-12-22)

12 urządzeń i 25 rodzajów plików w obu wariantach. Razem w każdym motywie jest 2459 nazw: 391 ikon aplikacji, 34 miejsca, 12 urządzeń i 25 typów plików pod 565 nazwami.

- **Urządzenia** to przedmioty w kolorach folderów, bez obwódki, jak kosz: dysk, pendrive, napęd optyczny, płyta, karta SD, komputer (monitor), laptop, telefon, drukarka, aparat, słuchawki, mysz. Kształty są w `src/devices/*.svg` z tokenami `#BODY`, `#DARK`, `#METAL`, `#SCREEN`, `#PAPER`, `#HI`, `#INK`, `#LED`, nazwy w `src/devices.json`.
- **Typy plików:** strona papieru z zagiętym rogiem, emblemat i pasek u dołu w kolorze rodziny, jak dokumenty w macOS (zamiast napisu z rozszerzeniem jest kolor, czytelny także przy 16 px). Kategorie: PDF, arkusz, prezentacja, dokument, e-book, czcionka, grafika wektorowa, obraz, dźwięk, wideo, pakiet, obraz płyty, archiwum, HTML, Markdown/TeX, skrypt, kod, kalendarz, kontakt, baza danych, klucz/certyfikat, torrent, program, tekst, plik nieznany. Nowe glify: `pdf`, `lines`, `table`, `zipper`.
- **Dlaczego reguły:** GTK najpierw szuka dokładnej nazwy (np. `application-zip`) w całym łańcuchu motywów, a dopiero potem ogólnej. Gdybyśmy mieli tylko ikony ogólne, wygrałyby konkretne ikony Papirusa. Dlatego `src/mimetypes.json` ma reguły (regex), które przypisują ~565 nazw Papirusa do kategorii. Około 540 rzadkich nazw (np. dyskietki Commodore, formaty KDE) zostaje przy Papirusie.
- Arkusz: `tools/places_sheet.py build/files.png files` → `build/files.png`.

### Etap 3 — połączenie z motywem, gotowe w kodzie (2026-12-22)

- **Rozszerzenie Aurora Theme przełącza motyw ikon razem z trybem:** jasny daje Aurora-Icons-Light, ciemny Aurora-Icons-Dark (`extension/lib/icons.js`, wpięte w `_applyTheme()`).
- **Kopia poprzedniej wartości:** poprzedni motyw ikon trafia do `~/.config/gnome-aurora-theme/icon-theme-before` i wraca po wyłączeniu przełącznika albo całego rozszerzenia. Przy blokadzie ekranu nic się nie zmienia.
- **Twój wybór wygrywa:** jeśli w trakcie wybierzesz inny motyw ikon (Tweaks, Ustawienia), przełącznik „Ikony Aurora” sam się wyłącza i nic nie zostaje nadpisane.
- **Nic się nie dzieje,** jeśli motywy Aurora-Icons nie są zainstalowane.
- **Nowa opcja w ustawieniach:** „Ikony Aurora” (klucz `icons`, domyślnie włączony).
- **Paczka `.deb`:** `packaging/build.sh` buduje ikony przez `icons/tools/build.py` i instaluje oba motywy do `/usr/share/icons`. `postinst` robi `gtk-update-icon-cache`, `postrm` sprząta cache. Paczka ma `Recommends: papirus-icon-theme`, bo Papirus daje ikony jeszcze nienarysowane. Paczka testowa 0.4.1: 124 kB, 926 plików i 3994 dowiązania ikon.
- **Sprawdzone:** schemat (`glib-compile-schemas --strict`), składnia JS, logika `icons.js` w `gjs` na ustawieniach w pamięci (ciemny, jasny, wyłączenie, własny wybór użytkownika) oraz zawartość i uprawnienia paczki.
- **Niesprawdzone na żywo:** rozszerzenie z tą zmianą zadziała po instalacji nowej paczki i ponownym zalogowaniu. Ikony są już u Ciebie włączone ręcznie (Aurora-Icons-Light), więc rozszerzenie nie zapisze żadnej „poprzedniej” wartości. Twój pierwotny motyw (Yaru-blue-dark) jest w `~/.local/share/aurora-icons-backup/`.
- Zmiany w `extension.js`, `prefs.js`, schemacie i `build.sh` leżą obok niezacommitowanej pracy sesji motywu (ekran logowania 0.4.1), więc trzeba je zacommitować razem albo w uzgodnionej kolejności.

### Etapy 2c i 2d — marki i cały długi ogon, gotowe (2026-12-22)

Każda ikona aplikacji z listy Papirusa (8321 nazw, 3790 rysunków) ma teraz ikonę Aurora. Razem 9191 nazw w każdym motywie.

- **2c, marki:** 41 nowych wpisów w katalogu, razem 432. Nowe glify: `moonlight`, `dots9` (Tailscale), `logseq`, `flag` (SuperTuxKart), `train` (OpenTTD), `citrus` (Clementine), `guitar` (TuxGuitar), `wps`, `mega`, `search`. Pozostałe marki (Ryujinx, Cemu, Waydroid, ProtonUp, LocalSend, Proton Pass, Standard Notes, Zettlr, Betterbird, Minetest, 0 A.D., Wesnoth, Remmina, Nheko, Mullvad, Kazam, OpenShot, Pitivi, ghostwriter, Typora, Mailspring, KMail, Claws, Steam Link, Parsec, Celluloid, WhatsApp, Bottles, pakiet WPS) dostały istniejące glify w swoich kolorach.
- **2d, długi ogon** (`tools/longtail.py`, `src/longtail.json`), dla każdej grupy nazw Papirusa bez ikony:
  1. nazwy kategorii menu (`applications-*`, `preferences-*`) mają przypisane glify;
  2. gry Steam/Lutris dostają monogram w kolorze gier (rose), żeby każda była rozpoznawalna;
  3. słowa w nazwie (np. `editor`, `player`, `settings`, `terminal`) wybierają glif kategorii, około 530 ikon;
  4. wszystko inne dostaje **monogram Aurora**: pierwszą literę nazwy (Ubuntu Sans Bold, zamienione na ścieżki przez `tools/letters.py` do `src/letters.json`) w kolorze rodziny wybranym z nazwy. To około 2800 ikon.
- Papirus zostaje w `Inherits` tylko dla małych ikon symbolicznych, akcji i statusu (paski narzędzi, panel). To nie są ikony aplikacji.
- Arkusz próbki: `tools/sheet.py --longtail 60`. Rozmiar motywów: 2,8 MB po kompresji (paczka `.deb` urośnie do około 3 MB).

### Etap 5 — publikacja, przygotowane (2026-12-22)

- README ikon ma podglądy (`docs/preview-*.png`), wygenerowane z arkuszy, bez zrzutów pulpitu, więc bez nazwy Wi-Fi.
- Licencja: ikony są objęte licencją repozytorium (`LICENSE`, JGu Freeware No Modifications 1.0), tak jak cały motyw. Z Papirusa bierzemy tylko listę nazw, nie grafikę. Monogramy są rysunkami liter Ubuntu Sans (Ubuntu Font Licence pozwala na takie użycie, nie rozpowszechniamy samego fontu).
- Zostało: przełączenie repozytorium na publiczne. To robisz Ty albo na Twoje wyraźne „tak”.

### Stan i co dalej

Zrobione:
- [x] Etap 0: język wizualny, generator, raport pokrycia.
- [x] Etap 1: GNOME, Ubuntu i wszystkie Twoje aplikacje (bez ikony Aurora zostały tylko JGu Linux Apps, zgodnie z założeniem).
- [x] Pierwsza porcja z Papirusa (122 ikony) i etap 2a (81 ikon).
- [x] Etap 2b: pełny GNOME i GNOME Circle (97 ikon).
- [x] Etap 4a: foldery i kosz (34 ikony miejsc, 109 nazw).
- [x] Etap 4b: urządzenia (12) i typy plików (25 kategorii, 565 nazw).
- [x] Etap 3: przełączanie ikon z trybem w rozszerzeniu (opcja „Ikony Aurora”) i ikony w paczce `.deb`. Działanie na żywo sprawdzimy po instalacji paczki 0.4.1.
- [x] Etapy 2c i 2d: 41 marek, cały długi ogon Papirusa (3355 ikon: kategorie i monogramy). Żadna ikona aplikacji nie pochodzi już z Papirusa.
- [x] Etap 5 przygotowany: README z podglądami, licencja.
- [x] Pełny komplet w paczce `.deb` (od 0.4.3): 9191 nazw w każdym motywie, paczka ~420 kB. `build.sh` przerywa budowę bez Papirusa albo przy niepełnym komplecie.
- [x] Prywatne repo `jgu-linux-apps/linux-gnome-aurora-theme`, ikony w `icons/`.

Do zrobienia:
- [ ] **Upublicznienie repo** (`gh repo edit --visibility public`): tylko na Twoją decyzję.
- [ ] Potwierdzić na żywo przełączanie ikon z trybem po zainstalowaniu paczki 0.4.3 i ponownym zalogowaniu.

## 4. Etapy

| Etap | Zakres | Glify | Nazw (z aliasami) |
|---|---|---|---|
| 0 — gotowe | język wizualny, generator, raport pokrycia, 31 próbek | 31 | 281 |
| 1 — **gotowe** (2026-12-22) | GNOME 51 i Ubuntu 26.10 + wszystkie Twoje aplikacje spoza serii `linux-*`, narzędzie do snapów | 87 glifów, 93 ikony | 607 |
| 2 — w toku (pierwsza porcja, 2a i 2b gotowe, 391 ikon) | **lista aplikacji z Papirusa, także tych, których nie masz** (decyzja z 2026-12-22): cele wybierane z ~3800 prawdziwych ikon Papirusa, od najpopularniejszych (przeglądarki, komunikatory, IDE, gry, grafika, audio, narzędzia KDE/XFCE) | ~400 najpierw, potem dalej | ~2500+ |
| 3 — długi ogon | ikony folderów (`places`) i typów plików (`mimetypes`) w stylu Aurora; opcjonalnie „owijanie” obcej ikony w kafel Aurora dla aplikacji bez glifu (generowane lokalnie) | +~150 | — |
| 4 — wydanie | paczka `.deb` w `jgu-apt`, przełączanie Dark/Light w Aurora Theme, README, zrzuty | — | — |

Rodzina `slate` (grafit: jasny glif na granacie, grafitowy kafel w jasnym) doszła w etapie 1 dla marek czarno-białych i narzędzi niskiego poziomu (Terminal, X, Aparat, FreeRDP, LibreOffice Math).
Arkusze przeglądowe: `build/stage1-dark.png`, `build/stage1-light.png`.

## 5. Decyzje do podjęcia

1. **Marki** (Firefox, Chrome, Steam, Discord…): uproszczony znak marki w kolorach Aurory (jak w próbkach) czy neutralny glif kategorii (np. globus dla każdej przeglądarki)? Proponuję uproszczony znak, bo jest szybciej rozpoznawalny.
2. **Licencja**: glify są własne, więc wolna ręka. Proponuję GPL-3.0, zgodnie z Papirusem, z którego bierzemy listy nazw.
3. **Długi ogon**: dziedziczyć z Papirusa (spójnie, ale w innym stylu) czy owijać obce ikony w kafel Aurora?
4. **Naprawa snapów** przez kopie `.desktop` w `~/.local/share/applications`: zgoda?

## 6. Instalacja (próbna)

`tools/install.sh` kopiuje oba motywy do `~/.local/share/icons` (bez sudo), `tools/install.sh --uninstall` je usuwa. Skrypt nie zmienia aktywnego motywu ikon. Zainstalowane 2026-12-22. Aktywny motyw w chwili instalacji: `Yaru-blue-dark`.

## 7. Podgląd

`python3 tools/build.py` → otwórz `build/preview.html`: 4 tła (ciemny pasek, ciemny dok, jasny pasek, jasne okno) × rozmiary 16/24/32/48/96 px, plus porównanie z ikonami JGu Linux Apps.
