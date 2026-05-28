#!/bin/bash
# build.sh - Creates a single self-extracting executable for AmberELEC
# Output: AmbeRomM.sh (drop this file into /storage/roms/ports/)
#
# Usage: bash build.sh [--local]
#   --local  : Use ~/.cache/amberomm as app directory (for testing on PC)
#   (no flag): Use /storage/roms/ports/.amberomm (AmberELEC)

set -e

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
OUTPUT="$SCRIPT_DIR/AmbeRomM.sh"

BUILD_VERSION="$({
    cd "$SCRIPT_DIR"
    python3 - <<'PY'
from core.version import get_app_version
print(get_app_version())
PY
} )"
DISPLAY_VERSION="unknown"
if [ "$BUILD_VERSION" != "unknown" ]; then
    DISPLAY_VERSION="v$BUILD_VERSION"
fi

if [ "$1" = "--local" ]; then
    APP_DIR='${HOME}/.cache/amberomm'
else
    APP_DIR='/storage/roms/ports/.amberomm'
fi

echo "Building AmbeRomM single executable..."
echo ""

# --- Create payload archive ---
TMPDIR=$(mktemp -d)
trap "rm -rf '$TMPDIR'" EXIT

cp "$SCRIPT_DIR/AmbeRomM.py"   "$TMPDIR/"
mkdir -p "$TMPDIR/core"
cp "$SCRIPT_DIR/core/__init__.py" "$TMPDIR/core/"
cp "$SCRIPT_DIR/core/config.py"   "$TMPDIR/core/"
cp "$SCRIPT_DIR/core/api.py"      "$TMPDIR/core/"
cp "$SCRIPT_DIR/core/gamelist.py" "$TMPDIR/core/"
cp "$SCRIPT_DIR/core/log.py"      "$TMPDIR/core/"
cp "$SCRIPT_DIR/core/sync.py"     "$TMPDIR/core/"
cp "$SCRIPT_DIR/core/controller.py" "$TMPDIR/core/"
cp "$SCRIPT_DIR/core/sdl2w.py"    "$TMPDIR/core/"
cp "$SCRIPT_DIR/core/version.py"  "$TMPDIR/core/"
mkdir -p "$TMPDIR/ui"
cp "$SCRIPT_DIR/ui/__init__.py" "$TMPDIR/ui/"
cp "$SCRIPT_DIR/ui/theme.py"   "$TMPDIR/ui/"
cp "$SCRIPT_DIR/ui/widgets.py" "$TMPDIR/ui/"
cp "$SCRIPT_DIR/ui/app.py"     "$TMPDIR/ui/"
cp "$SCRIPT_DIR/ui/screens.py" "$TMPDIR/ui/"
if [ -f "$SCRIPT_DIR/CHANGELOG.md" ]; then
    cp "$SCRIPT_DIR/CHANGELOG.md" "$TMPDIR/"
fi

cd "$TMPDIR"
tar czf "$SCRIPT_DIR/.payload.tar.gz" .
cd "$SCRIPT_DIR"

# --- Create the self-extracting shell script ---
cat > "$OUTPUT" << 'SHELLSCRIPT'
#!/bin/bash
# AmbeRomM __DISPLAY_VERSION__ - AmberELEC client for RomM
# Single self-extracting executable (SDL2 via ctypes, zero Python deps)
# Put this file in /storage/roms/ports/ and run it.

set +e

APP_DIR="/storage/roms/ports/.amberomm"
THIS_DIR="$(cd "$(dirname "$0")" && pwd)"

if [ -n "$AMBEROMM_DIR" ]; then
    APP_DIR="$AMBEROMM_DIR"
fi

# Raise file descriptor limit as high as possible
ulimit -n 4096 2>/dev/null || ulimit -n unlimited 2>/dev/null || true

echo ""
echo "=== AmbeRomM ==="
echo ""

# Self-extract payload
echo "[setup] Extracting application..."
mkdir -p "$APP_DIR"
OFFSET=$(awk '/^__PAYLOAD__$/ { print NR + 1; exit 0 }' "$0")
if command -v base64 &>/dev/null; then
    tail -n +$OFFSET "$0" | base64 -d | tar xz -C "$APP_DIR" 2>/dev/null
else
    tail -n +$OFFSET "$0" | python3 -c "
import base64, sys, tarfile, io
data = base64.b64decode(sys.stdin.read())
tf = tarfile.open(fileobj=io.BytesIO(data))
tf.extractall('$APP_DIR')
" 2>/dev/null
fi

# Run
echo "[setup] Launching AmbeRomM..."
echo ""
cd "$APP_DIR"
export AMBEROMM_EXEC_DIR="$THIS_DIR"
python3 AmbeRomM.py
EXIT_CODE=$?

# Trigger EmulationStation rescan if needed
if [ -f "$THIS_DIR/amberomm_rescan" ]; then
    rm -f "$THIS_DIR/amberomm_rescan"
    echo "[setup] Restarting EmulationStation to scan new ROMs..."
    sleep 1
    systemctl restart emulationstation 2>/dev/null || killall emulationstation 2>/dev/null || true
fi

exit $EXIT_CODE

__PAYLOAD__
SHELLSCRIPT

sed -i "s/__DISPLAY_VERSION__/$DISPLAY_VERSION/" "$OUTPUT"

# Append base64-encoded payload
base64 .payload.tar.gz >> "$OUTPUT"
chmod +x "$OUTPUT"
rm .payload.tar.gz

echo "Done!"
echo "Created: $OUTPUT"
echo "Size: $(du -h "$OUTPUT" | cut -f1)"
echo ""
echo "To install on AmberELEC:"
echo "  cp $OUTPUT /storage/roms/ports/"
echo ""
echo "To run on PC for testing:"
echo "  AMBEROMM_DIR=~/.amberomm $OUTPUT"
echo ""
