#!/bin/bash
# AmbeRomM - Install/Deploy Script for AmberELEC
# Usage: bash install.sh [--local]
#   --local  : Install to current directory (for testing on PC)
#   (no flag): Install to /storage/roms/ports/amberomm (AmberELEC)

set -e

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"

if [ "$1" = "--local" ]; then
    APP_DIR="$SCRIPT_DIR"
    echo "Installing locally at $APP_DIR"
else
    APP_DIR="/storage/roms/ports/amberomm"
    echo "Installing to AmberELEC: $APP_DIR"
fi

echo ""
echo "=== AmbeRomM Installer ==="
echo ""

# Create app directories
mkdir -p "$APP_DIR/core" "$APP_DIR/ui" "$APP_DIR/.cache"

# Copy all source files
echo "[1/2] Copying source files..."
cp "$SCRIPT_DIR/AmbeRomM.py"       "$APP_DIR/"
cp "$SCRIPT_DIR/core/__init__.py" "$APP_DIR/core/"
cp "$SCRIPT_DIR/core/config.py"   "$APP_DIR/core/"
cp "$SCRIPT_DIR/core/api.py"      "$APP_DIR/core/"
cp "$SCRIPT_DIR/core/log.py"      "$APP_DIR/core/"
cp "$SCRIPT_DIR/core/sync.py"      "$APP_DIR/core/"
cp "$SCRIPT_DIR/core/controller.py" "$APP_DIR/core/"
cp "$SCRIPT_DIR/core/sdl2w.py"    "$APP_DIR/core/"
cp "$SCRIPT_DIR/core/version.py"  "$APP_DIR/core/"
cp "$SCRIPT_DIR/ui/__init__.py" "$APP_DIR/ui/"
cp "$SCRIPT_DIR/ui/theme.py"   "$APP_DIR/ui/"
cp "$SCRIPT_DIR/ui/widgets.py" "$APP_DIR/ui/"
cp "$SCRIPT_DIR/ui/app.py"     "$APP_DIR/ui/"
cp "$SCRIPT_DIR/ui/screens.py" "$APP_DIR/ui/"
if [ -f "$SCRIPT_DIR/CHANGELOG.md" ]; then
    cp "$SCRIPT_DIR/CHANGELOG.md" "$APP_DIR/"
fi

# Create launcher script
echo "[2/2] Creating launcher..."
cat > "$APP_DIR/launch.sh" << 'LAUNCHER'
#!/bin/bash
cd /storage/roms/ports/amberomm
python3 AmbeRomM.py
LAUNCHER
chmod +x "$APP_DIR/launch.sh"

# Create EmulationStation port entry (only for AmberELEC install)
if [ "$1" != "--local" ]; then
    if [ -d "/storage/roms/ports" ]; then
        cat > "/storage/roms/ports/AmbeRomM.sh" << 'PORTS'
#!/bin/bash
/storage/roms/ports/amberomm/launch.sh
PORTS
        chmod +x "/storage/roms/ports/AmbeRomM.sh"
        echo "  EmulationStation port entry created."
    fi
fi

echo ""
echo "=== Install Complete ==="
echo ""
echo "Launch:"
echo "  - From EmulationStation: Ports -> AmbeRomM"
echo "  - From terminal: python3 $APP_DIR/AmbeRomM.py"
echo ""
echo "Edit config: $APP_DIR/config.json"
echo ""

# Verify
if [ -f "$APP_DIR/AmbeRomM.py" ]; then
    echo "Verification: OK - all files present."
    exit 0
else
    echo "Verification: FAILED - AmbeRomM.py not found!"
    exit 1
fi
