// Assemble le jeu : src/game.html + src/logic.js + src/levels.json
//  -> index.html (version web) et android/assets/index.html (version hors ligne, polices locales).
const fs=require('fs'),path=require('path');
const root=path.join(__dirname,'..');
const rd=f=>fs.readFileSync(path.join(root,f),'utf8');
const levels=JSON.parse(rd('src/levels.json'));
if(levels.length!==40)throw Error('il faut 40 niveaux, trouvé '+levels.length);
const html=rd('src/game.html').replace('/*LOGIC*/',()=>rd('src/logic.js')).replace('/*LEVELS*/',()=>JSON.stringify(levels));
fs.writeFileSync(path.join(root,'index.html'),html);
const local=`<style>@font-face{font-family:Bungee;src:url(fonts/bungee.woff2) format("woff2")}@font-face{font-family:Nunito;font-weight:700;src:url(fonts/nunito-700.woff2) format("woff2")}@font-face{font-family:Nunito;font-weight:800;src:url(fonts/nunito-800.woff2) format("woff2")}</style>`;
fs.mkdirSync(path.join(root,'android/assets'),{recursive:true});
fs.writeFileSync(path.join(root,'android/assets/index.html'),html.replace(/<!--FONTS-->[\s\S]*?<!--\/FONTS-->/,local));
console.log('ok : index.html et android/assets/index.html');
