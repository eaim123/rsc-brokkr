#!/bin/bash
set -euo pipefail

cd "$(dirname "$0")"

VERSION="0.1.0"
APP="rsc-brokkr"
ROOT="$PWD"
PKG="$ROOT/build/debian"
DEB="$ROOT/dist/${APP}_${VERSION}_amd64.deb"

echo "===== COMPILANDO BROKKR ====="

.venv/bin/python -m PyInstaller \
    --noconfirm \
    --clean \
    rsc-brokkr.spec

echo "===== PREPARANDO PAQUETE ====="

rm -rf "$PKG"

mkdir -p \
    "$PKG/DEBIAN" \
    "$PKG/opt/$APP" \
    "$PKG/usr/bin" \
    "$PKG/usr/share/applications" \
    "$PKG/usr/share/icons/hicolor/256x256/apps"

cp -a dist/rsc-brokkr/. "$PKG/opt/$APP/"

cat > "$PKG/DEBIAN/control" <<EOF
Package: rsc-brokkr
Version: $VERSION
Section: utils
Priority: optional
Architecture: amd64
Maintainer: Eddy Infante M
Depends: zip, unzip, 7zip, rar, unrar, desktop-file-utils, libxcb-cursor0, libgl1, libegl1, libxkbcommon-x11-0, libdbus-1-3
Homepage: https://eaim123.github.io/apps/brokkr/
Description: RSC Brokkr - Compression and Archive Laboratory
 Graphical application for creating, extracting, inspecting
 and verifying ZIP, RAR and 7Z archives.
 Includes password protection and bundled Python runtime.
EOF

echo "===== LANZADOR ====="

cat > "$PKG/usr/bin/rsc-brokkr" <<'EOF'
#!/bin/sh

if [ "${1:-}" = "start" ]; then
    shift
fi

exec /opt/rsc-brokkr/rsc-brokkr "$@"
EOF

chmod 755 "$PKG/usr/bin/rsc-brokkr"

echo "===== MENU DE APLICACIONES ====="

cat > "$PKG/usr/share/applications/rsc-brokkr.desktop" <<EOF
[Desktop Entry]
Version=1.0
Type=Application
Name=RSC Brokkr
Comment=Compression and Archive Laboratory
Exec=/usr/bin/rsc-brokkr
Icon=rsc-brokkr
Terminal=false
Categories=Utility;Archiving;
StartupNotify=true
EOF

install -m 644 \
    rsc_brokkr/assets/rsc-brokkr-logo.png \
    "$PKG/usr/share/icons/hicolor/256x256/apps/rsc-brokkr.png"

chmod 755 "$PKG/opt/$APP/$APP"

echo "===== CONSTRUYENDO DEB ====="

dpkg-deb --root-owner-group \
    --build "$PKG" "$DEB"

echo "===== SHA-256 ====="

(
    cd "$ROOT/dist"
    sha256sum "$(basename "$DEB")" \
        > "$(basename "$DEB").sha256"

    sha256sum -c "$(basename "$DEB").sha256"
)

echo "===== INFORMACION DEL PAQUETE ====="

dpkg-deb -I "$DEB"

ls -lh "$DEB" "$DEB.sha256"

echo "===== INSTALADOR LISTO ====="
