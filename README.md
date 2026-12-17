<div align="center">

[**English**](README.md) · [Deutsch](README.de.md)

<img src="docs/logo.png" alt="LightX Launcher" width="96" height="96" />

# LightX Launcher

**A sleek Minecraft: Java Edition launcher for Android, with spectrum-glass on obsidian styling.**

[![License: GPL-3.0](https://img.shields.io/badge/license-GPL--3.0-blue)](LICENSE)
[![Tauri 2](https://img.shields.io/badge/Tauri-2-24C8DB?logo=tauri&logoColor=white)](https://tauri.app)
[![Nuxt 4](https://img.shields.io/badge/Nuxt-4-00DC82?logo=nuxt&logoColor=white)](https://nuxt.com)

[Workflow](../../actions) · [License](LICENSE) · [Notices](NOTICE)

</div>

> [!NOTE]
> LightX Launcher is an independent, modified build of [Cubiq Launcher](https://github.com/PwiePixel/Cubiq-launcher)
> (GPL-3.0, © 2026 PwiePixel). It keeps the original licence, copyright and third-party notices in
> [LICENSE](LICENSE) and [NOTICE](NOTICE). LightX brings a new original visual identity — a prism/light-beam X mark,
> obsidian surfaces and electric cyan → violet gradient accents — while preserving the launcher's core features.

## What LightX is

An Android Minecraft: Java Edition launcher built on the Cubiq Launcher codebase (Tauri 2 + Nuxt 4 frontend, Rust
`cubiq-core` backend and the Amethyst/PojavLauncher-based Android game engine). The interface adapts to phones with
a bottom tab bar, touch-friendly sheets and an obsidian glass theme.

## Features

- **Minecraft versions** from old releases to the latest snapshots
- **Fabric, Quilt, Forge and NeoForge** loaders where compatible
- **Java runtime management** with automatic downloads of the right Mojang runtime
- **Renderer selection** (MobileGlues, Krypton, SDL3, SPIR-V, LWJGL) in the game engine
- **Mods and modpacks** from Modrinth (and CurseForge with an API key), with dependency handling
- **Customisable touch controls** with an in-game overlay and layout editor
- **RAM allocation and JVM arguments** per instance
- **Microsoft authentication**, multiple accounts, skins and capes
- **Game directory, log and crash management** with in-app log viewer
- **Original LightX identity**: prism-X logo and adaptive icon (including an eclipse event variant), splash and start
  animation, spectrum-glass cards, cyan → violet accents and a steel-obsidian palette

## Building the Android APK

The repository ships a GitHub Actions workflow (`.github/workflows/lightx-android.yml`) that builds an arm64-v8a
debug APK:

1. Push to the `lightx` branch or trigger **LightX Android Debug APK** manually.
2. Wait for the Gradle build (first run compiles the Rust core and the Android game engine).
3. Download the `lightx-debug-apk` artifact from the workflow run.

Local prerequisites match the upstream Android build docs: JDK 21, Android SDK, NDK 28.2 (`NDK_HOME`) and NDK 27.3
for the game engine, Rust with the `aarch64-linux-android` target, Node 22 and pnpm 11.

```bash
pnpm install --frozen-lockfile
pnpm generate
pnpm tauri android build --apk --debug --target aarch64 --ci
```

The package id is `com.lightx.launcher`; the internal Kotlin/JNI namespace stays `dev.pwiepixel.cubiqlauncher` for
engine compatibility.

## Branding assets

The original LightX marks (app icon, adaptive icon foreground, splash/logo PNGs and SVG) are generated
procedurally by `scripts/lightx-brand-assets.py` without external image tools:

```bash
python3 scripts/lightx-brand-assets.py
```

## Credits and licence

LightX Launcher is free software under the **GNU General Public License v3.0** (see [LICENSE](LICENSE)).
It is based on **Cubiq Launcher** by PwiePixel and includes components and notices listed in [NOTICE](NOTICE),
including OneLauncher (GPL-3.0), Amethyst-Android/PojavLauncher (LGPL-3.0), Chat Heads (MPL-2.0), fonts (OFL) and
prebuilt engine libraries. The LightX name and visual identity identify this modified build; the upstream Cubiq
services, client mod and server plugin remain the work of their respective authors.
