// Coloca o dist/leitores.js do repositório sigillum-leitores no lugar do bloco LEITORES do app
// e, se o repositório privado tiver suporte.json, o endereço do formulário de suporte e o da lista de formatos já recebidos
// (que não ficam no código público).
const fs=require("fs"),path=require("path");const [,,page,dist]=process.argv;
const h=fs.readFileSync(page,"utf8"),d=fs.readFileSync(dist,"utf8").trim();
const a=h.indexOf("/*LEITORES:INI*/"),b=h.indexOf("/*LEITORES:FIM*/");
if(a<0||b<a||h.indexOf("/*LEITORES:INI*/",a+1)>=0){console.error("Bloco LEITORES não encontrado no app");process.exit(1)}
if(!d.startsWith("/*LEITORES:INI*/")||!d.endsWith("/*LEITORES:FIM*/")){console.error("dist/leitores.js incompleto");process.exit(1)}
let out=h.slice(0,a)+d+h.slice(b+"/*LEITORES:FIM*/".length);
const sj=path.join(path.dirname(dist),"..","suporte.json"),vazio='var HP_FORM={url:"",field:"",tipo:"",lista:""};';
if(fs.existsSync(sj)){const s=JSON.parse(fs.readFileSync(sj,"utf8"));
 if(!/^https:\/\/docs\.google\.com\/forms\/d\/e\/[\w-]+\/formResponse$/.test(s.url)||!/^entry\.\d+$/.test(s.field)||!/^entry\.\d+$/.test(s.tipo)||s.lista&&!/^https:\/\/script\.google\.com\/macros\/s\/[\w-]+\/exec$/.test(s.lista)||out.split(vazio).length!==2){console.error("suporte.json ou HP_FORM inválido");process.exit(1)}
 out=out.replace(vazio,"var HP_FORM="+JSON.stringify({url:s.url,field:s.field,tipo:s.tipo,lista:s.lista||""})+";");console.log("Formulário de suporte aplicado")}
fs.writeFileSync(page,out);
console.log("Leitores aplicados: "+((d.match(/LEITORES_V="([^"]+)"/)||[])[1]||"?"));
