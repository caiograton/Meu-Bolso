// Compacta e embaralha o código do app no build (não mexe no index.html do repositório).
// - JavaScript: tira comentários e espaços e troca os nomes internos das funções
//   (variáveis locais) por letras. Os nomes globais ficam iguais, porque o lado nativo
//   (Java) e alguns trechos chamam funções pelo nome.
// - Estilos: só tira os comentários.
// Roda depois de os leitores serem injetados e antes da política de segurança (CSP),
// que calcula a impressão digital de cada script já compactado.
const fs = require("fs");
const esbuild = require("esbuild");
const file = process.argv[2];
let html = fs.readFileSync(file, "utf8");
const antes = Buffer.byteLength(html);
let n = 0;
html = html.replace(/<script(\s[^>]*)?>([\s\S]*?)<\/script>/g, (all, attrs, code) => {
  if (!code.trim() || /\bsrc=/.test(attrs || "") || /type=["']?(application\/json|text\/template)/.test(attrs || "")) return all;
  const out = esbuild.transformSync(code, {
    loader: "js", minify: true, legalComments: "none", charset: "utf8", target: "esnext",
  }).code.trim();
  if (/<\/script/i.test(out)) throw new Error("código compactado contém </script>");
  n++;
  return "<script" + (attrs || "") + ">" + out + "</script>";
});
html = html.replace(/<style([^>]*)>([\s\S]*?)<\/style>/g, (all, attrs, css) =>
  "<style" + attrs + ">" + css.replace(/\/\*[\s\S]*?\*\//g, "") + "</style>");
if (/\/\*LEITORES:INI\*\//.test(html)) throw new Error("ainda há comentários dos leitores no app");
fs.writeFileSync(file, html);
const depois = Buffer.byteLength(html);
console.log(`Código compactado: ${n} scripts, ${(antes / 1024).toFixed(0)} KB → ${(depois / 1024).toFixed(0)} KB`);
