# Tooling

| Tool | Version | Notes |
|---|---|---|
| KiCad | 10.0.8 (Ubuntu PPA `kicad/kicad-10.0-releases`) | The project files are KiCad 10 format. KiCad 9 cannot open them. |
| KiCAD MCP Server | mixelpixx/KiCAD-MCP-Server v2.9.0, commit 17af85a | Writes KiCad 10 files. Driven over stdio. |
| Python | system `/usr/bin/python3`, with KiCad's `pcbnew` module | Server requirements installed with pip |

## Setting up a Linux machine

`tools/setup-kicad.sh` does all of the following and is safe to re-run.

```sh
add-apt-repository -y ppa:kicad/kicad-10.0-releases
apt-get update && apt-get install -y --no-install-recommends kicad kicad-symbols kicad-footprints
git clone https://github.com/mixelpixx/KiCAD-MCP-Server && cd KiCAD-MCP-Server
npm ci && npm run build
python3 -m pip install -r requirements.txt   # into the Python that can import pcbnew
```

Run the server with `KICAD_PYTHON` pointing at that Python. Don't force
`PYTHONPATH` to KiCad's dist-packages: that loads Debian's older Pillow
ahead of the one pip installed.

## Calling the server

`.mcp.json` at the repository root registers the server as the `kicad` MCP
server for Claude Code (paths as installed by `tools/setup-kicad.sh`). Claude
Code loads it when a session starts in this repository, after you approve the
project server once.

To use the server in an MCP client such as Claude Code or Claude Desktop,
register `node <server>/dist/index.js` as a stdio server.

From a shell, `tools/mcp_call.mjs` is a minimal client:

```sh
node tools/mcp_call.mjs list
node tools/mcp_call.mjs schema run_erc
node tools/mcp_call.mjs call run_erc '{"schematicPath":"hardware/kicad/bldc-24v-controller.kicad_sch"}'
```

Set `KICAD_MCP_SERVER` if the server lives somewhere other than
`/home/user/tools/KiCAD-MCP-Server`.

Every result must be checked with `kicad-cli` (ERC, DRC, export), not taken
from the tool's own report. The first project the server created was KiCad 10
format, and the KiCad 9 that was installed at the time refused to open it.
