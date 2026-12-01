// Minimal stdio MCP client for the KiCad MCP server.
// usage: node mcp_call.mjs list | node mcp_call.mjs call <tool> '<json args>' [...more tool/args pairs]
import { spawn } from "node:child_process";
const srv = spawn("/opt/node22/bin/node", [process.env.KICAD_MCP_SERVER || "/home/user/tools/KiCAD-MCP-Server/dist/index.js"], {
  env: { ...process.env, KICAD_PYTHON: "/usr/bin/python3", LOG_LEVEL: "error" },
  stdio: ["pipe", "pipe", "pipe"],
});
let buf = "", id = 0; const pending = new Map();
srv.stdout.on("data", d => { buf += d; let i; while ((i = buf.indexOf("\n")) >= 0) { const line = buf.slice(0, i); buf = buf.slice(i + 1); if (!line.trim()) continue; let m; try { m = JSON.parse(line); } catch { continue; } if (m.id !== undefined && pending.has(m.id)) { pending.get(m.id)(m); pending.delete(m.id); } } });
srv.stderr.on("data", d => { if (process.env.MCP_DEBUG) process.stderr.write(d); });
const rpc = (method, params) => new Promise(r => { const i = ++id; pending.set(i, r); srv.stdin.write(JSON.stringify({ jsonrpc: "2.0", id: i, method, params }) + "\n"); });
const note = (method, params) => srv.stdin.write(JSON.stringify({ jsonrpc: "2.0", method, params }) + "\n");
(async () => {
  await rpc("initialize", { protocolVersion: "2025-06-18", capabilities: {}, clientInfo: { name: "cli", version: "0" } });
  note("notifications/initialized", {});
  const [cmd, ...rest] = process.argv.slice(2);
  if (cmd === "list") {
    const r = await rpc("tools/list", {});
    for (const t of r.result.tools) console.log(t.name + " :: " + (t.description || "").split("\n")[0].slice(0, 110));
  } else if (cmd === "schema") {
    const r = await rpc("tools/list", {});
    for (const n of rest) { const t = r.result.tools.find(x => x.name === n); console.log(JSON.stringify(t, null, 1)); }
  } else if (cmd === "call") {
    for (let k = 0; k < rest.length; k += 2) {
      const r = await rpc("tools/call", { name: rest[k], arguments: JSON.parse(rest[k + 1] || "{}") });
      const c = r.result?.content?.map(x => x.text ?? `[${x.type}]`).join("\n") ?? JSON.stringify(r.error ?? r);
      console.log(`== ${rest[k]}${r.result?.isError ? " (ERROR)" : ""}\n${c}`);
    }
  }
  srv.kill(); process.exit(0);
})();
