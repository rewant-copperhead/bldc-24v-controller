#!/usr/bin/env bash
# Install KiCad 10, its default library tables and the KiCAD MCP server (Ubuntu 24.04, run as root).
# Idempotent; tested in the cloud container on 2026-12-01.
set -e
if ! kicad-cli version 2>/dev/null | grep -q '^10\.'; then
  apt-get update -qq
  apt-get install -y -qq software-properties-common
  add-apt-repository -y ppa:kicad/kicad-10.0-releases
  apt-get update -qq
  DEBIAN_FRONTEND=noninteractive apt-get install -y --no-install-recommends kicad kicad-symbols kicad-footprints
fi
mkdir -p "$HOME/.config/kicad/10.0"
cp --update=none /usr/share/kicad/template/sym-lib-table /usr/share/kicad/template/fp-lib-table "$HOME/.config/kicad/10.0/"
mkdir -p /home/user/tools
if [ ! -d /home/user/tools/KiCAD-MCP-Server ]; then
  git clone --depth 1 https://github.com/mixelpixx/KiCAD-MCP-Server /home/user/tools/KiCAD-MCP-Server
fi
(cd /home/user/tools/KiCAD-MCP-Server && npm ci --silent && npm run build --silent)
/usr/bin/python3 -m pip install -q --break-system-packages -r /home/user/tools/KiCAD-MCP-Server/requirements.txt
