#!/bin/bash

set -euo pipefail

APP="rsc-compresslab"
VERSION="0.1.0"
ARCH="amd64"

PROJECT_DIR="$(cd "$(dirname "$0")" && pwd)"

BUILD_ROOT="$PROJECT_DIR/packaging/build"
DIST_DIR="$PROJECT_DIR/packaging/dist"

PKG_ROOT="$BUILD_ROOT/${APP}_${VERSION}_${ARCH}"

APP_DIR="$PKG_ROOT/usr/lib/rsc-compresslab"
BIN_DIR="$PKG_ROOT/usr/bin"
DESKTOP_DIR="$PKG_ROOT/usr/share/applications"
ICON_DIR="$PKG_ROOT/usr/share/icons/hicolor/256x256/apps"
DEBIAN_DIR="$PKG_ROOT/DEBIAN"

DEB="$DIST_DIR/${APP}_${VERSION}_${ARCH}.deb"

echo "============================================"
echo "RSC COMPRESSLAB - BUILD DEB"
echo "============================================"

echo
echo "===== LIMPIANDO BUILD ANTERIOR ====="

rm -rf "$PKG_ROOT"

mkdir -p \
    "$APP_DIR/rsc_compresslab/assets" \
    "$APP_DIR/rsc_compresslab/core" \
    "$APP_DIR/rsc_compresslab/gui" \
    "$BIN_DIR" \
    "$DESKTOP_DIR" \
    "$ICON_DIR" \
    "$DEBIAN_DIR" \
    "$DIST_DIR"

echo
echo "===== COPIANDO APLICACIÓN ====="

cp \
    "$PROJECT_DIR/rsc_compresslab/__init__.py" \
    "$APP_DIR/rsc_compresslab/"

cp \
    "$PROJECT_DIR/rsc_compresslab/core/__init__.py" \
    "$PROJECT_DIR/rsc_compresslab/core/archive.py" \
    "$APP_DIR/rsc_compresslab/core/"

cp \
    "$PROJECT_DIR/rsc_compresslab/gui/__init__.py" \
    "$PROJECT_DIR/rsc_compresslab/gui/app.py" \
    "$APP_DIR/rsc_compresslab/gui/"

cp \
    "$PROJECT_DIR/rsc_compresslab/assets/rsc-compresslab-logo.png" \
    "$APP_DIR/rsc_compresslab/assets/"

echo
echo "===== LANZADOR ====="

cp \
    "$PROJECT_DIR/bin/rsc-compresslab" \
    "$BIN_DIR/rsc-compresslab"

chmod 755 \
    "$BIN_DIR/rsc-compresslab"

echo
echo "===== DESKTOP ENTRY ====="

cat > "$DESKTOP_DIR/rsc-compresslab.desktop" <<'DESKTOP'
[Desktop Entry]
Version=1.0
Type=Application
Name=RSC CompressLab
Comment=Compression & Archive Laboratory
Exec=rsc-compresslab start
Icon=rsc-compresslab
Terminal=false
Categories=Utility;
StartupNotify=true
DESKTOP

chmod 644 \
    "$DESKTOP_DIR/rsc-compresslab.desktop"

echo
echo "===== ICONO ====="

cp \
    "$PROJECT_DIR/rsc_compresslab/assets/rsc-compresslab-logo.png" \
    "$ICON_DIR/rsc-compresslab.png"

chmod 644 \
    "$ICON_DIR/rsc-compresslab.png"

echo
echo "===== CONTROL ====="

cat > "$DEBIAN_DIR/control" <<EOF
Package: rsc-compresslab
Version: $VERSION
Section: utils
Priority: optional
Architecture: $ARCH
Maintainer: RSC CompressLab
Depends: python3, python3-pyside6.qtcore, python3-pyside6.qtgui, python3-pyside6.qtwidgets, zip, unzip, 7zip, rar, unrar, desktop-file-utils
Description: RSC CompressLab - Compression & Archive Laboratory
 Herramienta gráfica para crear, inspeccionar y extraer
 archivos ZIP, 7Z y RAR, con soporte para contraseña opcional.
EOF

chmod 644 \
    "$DEBIAN_DIR/control"

echo
echo "===== POSTINST ====="

cat > "$DEBIAN_DIR/postinst" <<'POSTINST'
#!/bin/bash

set -e

if command -v update-desktop-database >/dev/null 2>&1; then
    update-desktop-database \
        /usr/share/applications \
        >/dev/null 2>&1 || true
fi

if command -v gtk-update-icon-cache >/dev/null 2>&1; then
    gtk-update-icon-cache \
        -f \
        /usr/share/icons/hicolor \
        >/dev/null 2>&1 || true
fi

echo
echo "RSC CompressLab instalado correctamente."
echo
echo "Iniciar:"
echo "  rsc-compresslab start"
echo

exit 0
POSTINST

chmod 755 \
    "$DEBIAN_DIR/postinst"

echo
echo "===== POSTRM ====="

cat > "$DEBIAN_DIR/postrm" <<'POSTRM'
#!/bin/bash

if command -v update-desktop-database >/dev/null 2>&1; then
    update-desktop-database \
        /usr/share/applications \
        >/dev/null 2>&1 || true
fi

if command -v gtk-update-icon-cache >/dev/null 2>&1; then
    gtk-update-icon-cache \
        -f \
        /usr/share/icons/hicolor \
        >/dev/null 2>&1 || true
fi

exit 0
POSTRM

chmod 755 \
    "$DEBIAN_DIR/postrm"

echo
echo "===== PERMISOS ====="

find "$APP_DIR" \
    -type d \
    -exec chmod 755 {} \;

find "$APP_DIR" \
    -type f \
    -exec chmod 644 {} \;

echo
echo "===== CONSTRUYENDO DEB ====="

rm -f "$DEB"

dpkg-deb \
    --root-owner-group \
    --build \
    "$PKG_ROOT" \
    "$DEB"

echo
echo "===== SHA-256 ====="

sha256sum "$DEB" \
    | tee "$DEB.sha256"

echo
echo "===== VERIFICAR AUSENCIA DE VENV ====="

if dpkg-deb -c "$DEB" | \
    grep -Eq \
    '/\.venv/|/venv/|site-packages|python3\.13|python3\.14'
then
    echo "ERROR: se encontraron archivos Python preconstruidos."
    exit 1
else
    echo "OK: paquete sin venv ni Python preconstruido."
fi

echo
echo "===== VERIFICAR LANZADOR ====="

dpkg-deb -c "$DEB" | \
    grep '/usr/bin/rsc-compresslab$'

echo
echo "===== VERIFICAR DESKTOP ====="

TMP_DIR="$(mktemp -d)"

dpkg-deb -x "$DEB" "$TMP_DIR"

grep '^Exec=' \
    "$TMP_DIR/usr/share/applications/rsc-compresslab.desktop"

rm -rf "$TMP_DIR"

echo
echo "============================================"
echo "RSC COMPRESSLAB $VERSION LISTO PARA PROBAR"
echo "============================================"

ls -lh \
    "$DEB" \
    "$DEB.sha256"
