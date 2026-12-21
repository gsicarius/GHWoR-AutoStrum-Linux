#!/usr/bin/env python3
"""Install the Linux runtime and extract the user's Xbox 360 disc."""
import argparse
import os
from pathlib import Path
import shutil
import struct
import subprocess
import tarfile
import tempfile
import zlib

ROOT = Path(__file__).resolve().parent
RUNTIME = "GHWoR-AutoStrum-Linux-x86_64.tar.gz"
BACKUP = "GHWoR-partidas-y-logros.tar.gz"
MAGIC = b"MICROSOFT*XBOX*MEDIA"
SECTOR = 2048
EXPECTED_CRC = 0x62201F03


def image_files(disc):
    size = os.fstat(disc.fileno()).st_size

    def read(offset, length):
        if offset < 0 or offset + length > size:
            raise ValueError("ISO dañada: datos fuera de la imagen")
        disc.seek(offset)
        data = disc.read(length)
        if len(data) != length:
            raise ValueError("ISO incompleta")
        return data

    for partition in (0, 0xFD90000, 0x2080000, 0x18300000):
        offset = partition + 32 * SECTOR
        if offset + SECTOR > size:
            continue
        volume = read(offset, SECTOR)
        if volume[:20] == MAGIC and volume[0x7EC:0x800] == MAGIC:
            break
    else:
        raise ValueError("No se encontró una partición XDVDFS")

    files = []
    names = set()

    def walk(sector, length, prefix, depth=0):
        if not length:
            return
        if depth > 32 or length > 64 * 1024 * 1024:
            raise ValueError("Directorio inválido")
        data = read(partition + sector * SECTOR, length)
        pending = [0]
        visited = set()
        while pending:
            pos = pending.pop()
            if pos in visited:
                raise ValueError("Árbol de directorios inválido")
            visited.add(pos)
            left, right, start, count, attr, name_len = struct.unpack_from("<HHIIBB", data, pos)
            if left == right == 0xFFFF:
                continue
            end = pos + 14 + name_len
            if end > len(data):
                raise ValueError("Nombre incompleto")
            name = data[pos + 14:end].decode("latin-1")
            if not name or name in (".", "..") or any(c in name for c in '/\\\0'):
                raise ValueError("Nombre inseguro en ISO")
            path = prefix / name
            if path in names or len(names) >= 100000:
                raise ValueError("Entrada duplicada o demasiados archivos")
            names.add(path)
            for child in (left, right):
                if child:
                    pending.append(child * 4)
            if attr & 0x10:
                walk(start, count, path, depth + 1)
            else:
                offset = partition + start * SECTOR
                if offset + count > size:
                    raise ValueError("Archivo fuera de la ISO")
                files.append((path, offset, count))

    walk(*struct.unpack_from("<II", volume, 0x14), Path())
    xex = next((entry for entry in files if str(entry[0]).lower() == "default.xex"), None)
    if not xex:
        raise ValueError("No se encontró default.xex")
    if zlib.crc32(read(xex[1], xex[2])) != EXPECTED_CRC:
        raise ValueError("La versión de la ISO no corresponde a este port")
    return files


def extract_iso(iso, assets):
    if assets.exists() and any(p.name != "README.md" for p in assets.iterdir()):
        xex = assets / "default.xex"
        if xex.is_file() and zlib.crc32(xex.read_bytes()) == EXPECTED_CRC:
            print("Assets existentes verificados.")
            return
        raise ValueError(f"Ya existe una carpeta de assets incompatible: {assets}")
    assets.parent.mkdir(parents=True, exist_ok=True)
    with iso.open("rb") as disc, tempfile.TemporaryDirectory(dir=assets.parent) as tmp:
        files = image_files(disc)
        target = Path(tmp) / "assets"
        target.mkdir()
        total = sum(size for _, _, size in files)
        if shutil.disk_usage(target).free < total:
            raise ValueError("Espacio insuficiente para extraer la ISO")
        for path, offset, size in files:
            dest = target / path
            dest.parent.mkdir(parents=True, exist_ok=True)
            disc.seek(offset)
            with dest.open("wb") as output:
                remaining = size
                while remaining:
                    chunk = disc.read(min(remaining, 8 * 1024 * 1024))
                    if not chunk:
                        raise ValueError("ISO incompleta")
                    output.write(chunk)
                    remaining -= len(chunk)
        if assets.exists():
            # The source tree contains only its tracked assets README.
            for existing in assets.iterdir():
                if existing.name != "README.md":
                    raise ValueError("Assets cambiaron durante la extracción")
                shutil.copy2(existing, target / existing.name)
                existing.unlink()
            assets.rmdir()
        target.rename(assets)
        print(f"ISO extraída: {len(files)} archivos.")


def unpack(archive, destination):
    with tarfile.open(archive, "r:gz") as tar:
        tar.extractall(destination, filter="data")


def release_file(name):
    for path in (ROOT / "dist" / name, ROOT / name):
        if path.is_file():
            return path
    if shutil.which("gh"):
        (ROOT / "dist").mkdir(exist_ok=True)
        subprocess.run(["gh", "release", "download", "--pattern", name,
                        "--dir", str(ROOT / "dist")], cwd=ROOT, check=True)
        return ROOT / "dist" / name
    raise FileNotFoundError(f"Descarga {name} desde Releases y colócalo en {ROOT}")


def create_shortcut(game):
    def desktop_value(value):
        return str(value).replace("\\", "\\\\").replace("\n", "\\n")

    # Exec uses a second escaping layer for quoted arguments.
    command = str(ROOT / "play.sh").replace("\\", "\\\\")
    for char in ('"', '`', '$'):
        command = command.replace(char, "\\" + char)
    command = desktop_value(command.replace("%", "%%"))
    desktop = (
        "[Desktop Entry]\n"
        "Type=Application\n"
        "Name=Guitar Hero WoR - AutoStrum\n"
        f'Exec="{command}"\n'
        f"Path={desktop_value(game)}\n"
        f"Icon={desktop_value(game / 'icon.svg')}\n"
        "Terminal=false\n"
        "Categories=Game;\n"
        "StartupWMClass=GHWoRRecomp\n"
    )
    name = "GHWoR-AutoStrum-Linux.desktop"
    data_home = Path(os.environ.get("XDG_DATA_HOME") or Path.home() / ".local/share")
    applications = data_home / "applications"
    applications.mkdir(parents=True, exist_ok=True)
    for path in (ROOT / name, applications / name):
        path.write_text(desktop, encoding="utf-8")
        path.chmod(0o755)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("iso", type=Path)
    parser.add_argument("--restore-saves", action="store_true")
    parser.add_argument("--assets-only", action="store_true",
                        help="Extraer la ISO en source/assets para recompilar")
    args = parser.parse_args()
    game = ROOT / "game"
    if args.assets_only:
        extract_iso(args.iso, ROOT / "source" / "assets")
        return
    game.mkdir(exist_ok=True)
    if not (game / "GHWoRRecomp").is_file():
        unpack(release_file(RUNTIME), game)
        (game / "GHWoRRecomp").chmod(0o755)
    extract_iso(args.iso, game / "assets")
    if args.restore_saves:
        if (game / "userdata").exists():
            raise ValueError("Ya existen partidas. Conserva una copia antes de restaurar.")
        unpack(release_file(BACKUP), game)
    create_shortcut(game)
    print("Listo. Abre Guitar Hero WoR - AutoStrum desde el menú de aplicaciones o el archivo .desktop.")


if __name__ == "__main__":
    main()
