// Depois de colocar os leitores no app, confere que toda função im…/au… chamada no index.html existe.
// (Foi assim que um app saiu com o leitor quebrado: o app chamava uma função que o bloco dos leitores não tinha.)
const fs = require("fs");
const h = fs.readFileSync(process.argv[2] || "www/index.html", "utf8");
const defined = new Set();
for (const m of h.matchAll(/(?:^|[^\w.$])(?:async\s+)?function\s+([A-Za-z_$][\w$]*)/g)) defined.add(m[1]);
for (const m of h.matchAll(/(?:^|[;{}\n,]\s*)(?:var|let|const)\s+([A-Za-z_$][\w$]*)/g)) defined.add(m[1]);
const missing = new Set();
for (const m of h.matchAll(/(?<![\w.$"'`])((?:im|au)[A-Z][A-Za-z0-9]*)\s*\(/g)) if (!defined.has(m[1])) missing.add(m[1]);
if (missing.size) { console.error("Funções chamadas e não definidas: " + [...missing].join(", ")); process.exit(1); }
console.log("Referências dos leitores conferidas.");
// Nome dos leitores usado de novo no app apaga o leitor sem avisar (0.2.166: o ícone IMC tomou o lugar da lista de colunas).
const blk = h.slice(h.indexOf("/*LEITORES:INI*/"), h.indexOf("/*LEITORES:FIM*/")), rest = h.replace(blk, "");
const again = [...blk.matchAll(/^(?:async )?(?:function|var) ([A-Za-z_$][\w$]*)/gm)].map((m) => m[1]).filter((n) => new RegExp("function\\s+" + n.replace(/\$/g, "\\$") + "\\s*\\(|(?<![\\w.$])" + n.replace(/\$/g, "\\$") + "\\s*=(?![=>])").test(rest));
if (again.length) { console.error("Nomes dos leitores repetidos no app: " + again.join(", ")); process.exit(1); }
