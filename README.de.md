<div align="center">

[English](README.md) · [**Deutsch**](README.de.md)

<img src="docs/logo.png" alt="LightX Launcher" width="96" height="96" />

# LightX Launcher

**Ein moderner Minecraft: Java Edition Launcher für Android im Stil von Spektrum-Glas auf Obsidian.**

[![Lizenz: GPL-3.0](https://img.shields.io/badge/license-GPL--3.0-blue)](LICENSE)
[![Tauri 2](https://img.shields.io/badge/Tauri-2-24C8DB?logo=tauri&logoColor=white)](https://tauri.app)
[![Nuxt 4](https://img.shields.io/badge/Nuxt-4-00DC82?logo=nuxt&logoColor=white)](https://nuxt.com)

[Workflow](../../actions) · [Lizenz](LICENSE) · [Hinweise](NOTICE)

</div>

> [!NOTE]
> LightX Launcher ist ein eigenständiger, veränderter Build des [Cubiq Launchers](https://github.com/PwiePixel/Cubiq-launcher)
> (GPL-3.0, © 2026 PwiePixel). Lizenz-, Urheber- und Drittanbieter-Hinweise bleiben unverändert in [LICENSE](LICENSE)
> und [NOTICE](NOTICE) erhalten. LightX bringt eine neue, eigene visuelle Identität mit – ein Prisma-/Lichtstrahl-X als
> Logo, Obsidian-Flächen und Akzente in elektrischem Cyan → Violett – und erhält die Kernfunktionen des Launchers.

## Was LightX ist

Ein Android-Launcher für Minecraft: Java Edition auf Basis des Cubiq-Launchers (Tauri 2 + Nuxt 4, Rust-`cubiq-core`
und die auf Amethyst/PojavLauncher basierende Android-Spiel-Engine). Die Oberfläche ist für Smartphones angepasst:
Tab-Leiste unten, touch-freundliche Sheets und ein Obsidian-Glas-Design.

## Funktionen

- **Minecraft-Versionen** von alten Releases bis zu den neuesten Snapshots
- **Fabric, Quilt, Forge und NeoForge**, wo kompatibel
- **Java-Laufzeitverwaltung** mit automatischem Download der passenden Mojang-Laufzeit
- **Renderer-Auswahl** (MobileGlues, Krypton, SDL3, SPIR-V, LWJGL) in der Spiel-Engine
- **Mods und Modpacks** von Modrinth (und CurseForge mit API-Schlüssel), inklusive Abhängigkeiten
- **Anpassbare Touch-Steuerung** mit In-Game-Overlay und Layout-Editor
- **RAM-Zuweisung und JVM-Argumente** pro Instanz
- **Microsoft-Anmeldung**, mehrere Konten, Skins und Capes
- **Spielverzeichnis-, Log- und Absturzverwaltung** mit Log-Ansicht in der App
- **Eigene LightX-Identität**: Prisma-X-Logo und adaptives Icon (inklusive Eclipse-Event-Variante), Ladebildschirm und
  Startanimation, Spektrum-Glas-Karten, Cyan-→-Violett-Akzente und eine Stahl-Obsidian-Palette

## Android-APK bauen

Das Repository enthält einen GitHub-Actions-Workflow (`.github/workflows/lightx-android.yml`), der eine Debug-APK für
arm64-v8a baut:

1. Auf den Branch `lightx` pushen oder **LightX Android Debug APK** manuell starten.
2. Den Gradle-Build abwarten (der erste Lauf kompiliert den Rust-Kern und die Android-Spiel-Engine).
3. Das Artefakt `lightx-debug-apk` aus dem Workflow-Lauf herunterladen.

Örtliche Voraussetzungen entsprechen der Android-Build-Dokumentation: JDK 21, Android SDK, NDK 28.2 (`NDK_HOME`) und
NDK 27.3 für die Spiel-Engine, Rust mit Ziel `aarch64-linux-android`, Node 22 und pnpm 11.

```bash
pnpm install --frozen-lockfile
pnpm generate
pnpm tauri android build --apk --debug --target aarch64 --ci
```

Die Paket-ID ist `com.lightx.launcher`; der interne Kotlin/JNI-Namensraum bleibt `dev.pwiepixel.cubiqlauncher` für die
Kompatibilität der Engine.

## Marken-Assets

Die eigenen LightX-Marken (App-Icon, adaptives Icon, Splash-/Logo-PNGs und SVG) werden von
`scripts/lightx-brand-assets.py` ohne externe Bildwerkzeuge prozedural erzeugt:

```bash
python3 scripts/lightx-brand-assets.py
```

## Danksagung und Lizenz

LightX Launcher ist freie Software unter der **GNU General Public License v3.0** (siehe [LICENSE](LICENSE)).
Er basiert auf dem **Cubiq Launcher** von PwiePixel und enthält Komponenten und Hinweise aus [NOTICE](NOTICE),
darunter OneLauncher (GPL-3.0), Amethyst-Android/PojavLauncher (LGPL-3.0), Chat Heads (MPL-2.0), Schriften (OFL) und
vorgebaute Engine-Bibliotheken. Name und Erscheinungsbild von LightX kennzeichnen diesen veränderten Build; die
Cubiq-Dienste, der Client-Mod und das Server-Plugin bleiben das Werk ihrer jeweiligen Urheber.
