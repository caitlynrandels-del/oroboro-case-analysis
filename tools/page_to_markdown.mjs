import { build } from "esbuild"; import { pathToFileURL } from "url"; import fs from "fs";
const [,, inp, out] = process.argv;
let src = fs.readFileSync(inp, "utf8");
// strip the Read tool wrapper (everything before the first import and after the last closing brace)
src = src.slice(src.indexOf("import {")); src = src.slice(0, src.lastIndexOf("}\n") + 1);
fs.writeFileSync("/tmp/page_in.tsx", src);
await build({ entryPoints: ["/tmp/page_in.tsx"], bundle: true, format: "esm", outfile: "/tmp/page_out.mjs", jsx: "automatic", jsxImportSource: "mdshim", alias: { "grok/canvas": "./shim/canvas.js", "mdshim/jsx-runtime": "./shim/jsx-runtime.js" }, logLevel: "error" });
const m = await import(pathToFileURL("/tmp/page_out.mjs") + "?" + Date.now());
fs.writeFileSync(out, m.default() + "\n");
