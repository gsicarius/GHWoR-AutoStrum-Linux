# GHWoR-AutoStrum-Linux

Respaldo privado de GHWoR Ultimate Edition con AutoStrum, ajustes nativos para Linux, menú F4 y logros. Basado en la revisión upstream indicada en `dependencies.json`.

## Instalación (Linux x86-64)

Requiere Python 3.12+, Vulkan y las bibliotecas del sistema que usa el port. Compilado en CachyOS.

1. Clona este repositorio privado.
2. Descarga de [Releases](https://github.com/gsicarius/GHWoR-AutoStrum-Linux/releases) los archivos `GHWoR-AutoStrum-Linux-x86_64.tar.gz` y, si deseas recuperar tu progreso, `GHWoR-partidas-y-logros.tar.gz`. Colócalos en la raíz del repositorio. Si tienes GitHub CLI autenticada, el instalador los descarga automáticamente.
3. Ejecuta:

```bash
./install.py "/ruta/a/Warriors of Rock.iso" --restore-saves
```

El instalador crea un acceso directo `GHWoR-AutoStrum-Linux.desktop` en el repositorio y registra **Guitar Hero WoR - AutoStrum** en el menú de aplicaciones. También puedes ejecutar `./play.sh`.

Omite `--restore-saves` para iniciar sin el respaldo. Se extrae tu ISO local en `game/assets` y el ejecutable se instala en `game/`. AutoStrum está activado y puede configurarse desde F4 → Juego. La ISO debe contener el `default.xex` con CRC32 62201F03.

## Recompilar

```bash
./restore-source.py
./install.py "/ruta/a/Warriors of Rock.iso" --assets-only
cd source
cmake --preset linux-amd64-release -DREXGLUE_ENABLE_TRACY=OFF
cmake --build --preset linux-amd64-release --target ghwor --parallel 5
./out/build/linux-amd64-release/GHWoRRecomp --ghwor.hold_strum=true --hid.mnk_mode=true --ui.debug_hotkeys=true
```

El código del port está en `source/`. Las revisiones exactas de las dependencias figuran en `dependencies.json`; sus cambios locales se restauran desde `patches/`. Consulta `source/docs/technical/development.md` y `source/docs/technical/hold-strum.md` para detalles.

Los archivos de juego, ISO, código generado, compilaciones intermedias, caché y registros se excluyen de Git. El respaldo de partidas y logros está en un archivo separado dentro del Release. Conserva tu ISO original por separado.
