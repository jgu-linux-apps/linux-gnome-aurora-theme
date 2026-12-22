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

## 4. Etapy

| Etap | Zakres | Glify | Nazw (z aliasami) |
|---|---|---|---|
| 0 — gotowe | język wizualny, generator, raport pokrycia, 31 próbek | 31 | 281 |
| 1 — **gotowe** (2026-12-22) | GNOME 51 i Ubuntu 26.10 + wszystkie Twoje aplikacje spoza serii `linux-*`, narzędzie do snapów | 87 glifów, 93 ikony | 607 |
| 2 — następna wersja | **lista aplikacji z Papirusa, także tych, których nie masz** (decyzja z 2026-12-22): cele wybierane z ~3800 prawdziwych ikon Papirusa, od najpopularniejszych (przeglądarki, komunikatory, IDE, gry, grafika, audio, narzędzia KDE/XFCE) | ~400 najpierw, potem dalej | ~2500+ |
| 3 — długi ogon | ikony folderów (`places`) i typów plików (`mimetypes`) w stylu Aurora; opcjonalnie „owijanie” obcej ikony w kafel Aurora dla aplikacji bez glifu (generowane lokalnie) | +~150 | — |
| 4 — wydanie | paczka `.deb` w `jgu-apt`, przełączanie Dark/Light w Aurora Theme, README, zrzuty | — | — |

Rodzina `slate` (grafit: jasny glif na granacie, grafitowy kafel w jasnym) doszła w etapie 1 dla marek czarno-białych i narzędzi niskiego poziomu (Terminal, X, Aparat, FreeRDP, LibreOffice Math).\nArkusze przeglądowe: `build/stage1-dark.png`, `build/stage1-light.png`.

## 5. Decyzje do podjęcia

1. **Marki** (Firefox, Chrome, Steam, Discord…): uproszczony znak marki w kolorach Aurory (jak w próbkach) czy neutralny glif kategorii (np. globus dla każdej przeglądarki)? Proponuję uproszczony znak, bo jest szybciej rozpoznawalny.
2. **Licencja**: glify są własne, więc wolna ręka. Proponuję GPL-3.0, zgodnie z Papirusem, z którego bierzemy listy nazw.
3. **Długi ogon**: dziedziczyć z Papirusa (spójnie, ale w innym stylu) czy owijać obce ikony w kafel Aurora?
4. **Naprawa snapów** przez kopie `.desktop` w `~/.local/share/applications`: zgoda?

## 6. Instalacja (próbna)

`tools/install.sh` kopiuje oba motywy do `~/.local/share/icons` (bez sudo), `tools/install.sh --uninstall` je usuwa. Skrypt nie zmienia aktywnego motywu ikon. Zainstalowane 2026-12-22. Aktywny motyw w chwili instalacji: `Yaru-blue-dark`.

## 7. Podgląd

`python3 tools/build.py` → otwórz `build/preview.html`: 4 tła (ciemny pasek, ciemny dok, jasny pasek, jasne okno) × rozmiary 16/24/32/48/96 px, plus porównanie z ikonami JGu Linux Apps.
