#!/usr/bin/env bash
set -e

COPPELIA_DIR="${COPPELIA_DIR:-$HOME/Downloads/CoppeliaSim_Edu_V4_11_0_rev2_Ubuntu24_04}"
DINGO_DESC_DIR="$(ros2 pkg prefix dingo_description)/share/dingo_description"
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

if [ ! -x "$COPPELIA_DIR/coppeliaSim.sh" ]; then
  echo "CoppeliaSim not found at: $COPPELIA_DIR" >&2
  exit 1
fi

# Generate a URDF with resolved absolute mesh paths for CoppeliaSim's URDF importer
xacro "$DINGO_DESC_DIR/urdf/dingo.urdf" effort_limit:=10 \
  | sed "s|package://dingo_description|$DINGO_DESC_DIR|g" > /tmp/dingo_coppelia.urdf

exec "$COPPELIA_DIR/coppeliaSim.sh" -c "dofile('$SCRIPT_DIR/spawn_dingo.lua')"
