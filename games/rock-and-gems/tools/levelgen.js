// Génère et vérifie les niveaux de Rock & Gems.
// Usage : node tools/levelgen.js [graine] > src/levels.json
const RG=require('../src/logic.js');
const DIRS=[[1,0],[-1,0],[0,1],[0,-1]];
let seed=+(process.argv[2]||12345);
const rnd=()=>(seed=(seed*1664525+1013904223)>>>0)/4294967296;
const ri=(a,b)=>a+Math.floor(rnd()*(b-a+1));

// Explore tous les états accessibles (jusqu'à cap), puis marque ceux d'où l'on peut encore gagner.
function explore(s0,cap){
  const ids=new Map(),st=[s0],kids=[],par=[-1],pdir=[-1];ids.set(RG.key(s0),0);
  let deaths=0,win=-1;
  for(let a=0;a<st.length;a++){
    const s=st[a],ch=[];kids.push(ch);
    if(s.gems===0){if(win<0)win=a;continue}
    for(let di=0;di<4;di++){
      const t=RG.move(s,DIRS[di][0],DIRS[di][1]);if(!t)continue;
      if(t.dead){ch.push(-1);continue}
      const k=RG.key(t);let id=ids.get(k);
      if(id===undefined){id=st.length;ids.set(k,id);st.push(t);par.push(a);pdir.push(di);if(st.length>cap)return null}
      ch.push(id);
    }
  }
  if(win<0)return {ok:false};
  const n=st.length,rev=Array.from({length:n},()=>[]),good=new Uint8Array(n),q=[];
  for(let a=0;a<n;a++){for(const c of kids[a])if(c>=0)rev[c].push(a);if(st[a].gems===0){good[a]=1;q.push(a)}}
  for(let i=0;i<q.length;i++)for(const p of rev[q[i]])if(!good[p]){good[p]=1;q.push(p)}
  const path=[];for(let a=win;a>0;a=par[a])path.push(a);path.reverse();
  let traps=0,pushes=0,falls=0,lava=0,bad=0,pdeaths=0,prev=0;
  for(let a=0;a<n;a++)if(!good[a])bad++;
  for(const a of path){
    for(const c of kids[prev]){if(c<0)pdeaths++;else if(!good[c])traps++}
    const t=st[a];if(t.ev==='push')pushes++;if(t.ev==='lava')lava++;falls+=t.falls.length;prev=a;
  }
  const len=path.length,badRatio=bad/n;
  return {ok:true,len,n,traps,pdeaths,pushes,falls,lava,badRatio,
    score:traps*3+pdeaths+badRatio*25+len*.35+pushes*1.5+falls+lava*3};
}
function gen(w,h,o){
  const g=Array(w*h).fill('.');const at=(x,y)=>y*w+x;
  for(let i=0;i<w*h;i++){const r=rnd();if(r<o.wall)g[i]='#';else if(r<o.wall+o.empty)g[i]=' '}
  for(let k=0;k<o.tunnels;k++){let x=ri(0,w-1),y=ri(0,h-1);for(let s=0;s<ri(3,7);s++){g[at(x,y)]=' ';if(rnd()<.6)x=Math.max(0,Math.min(w-1,x+(rnd()<.5?-1:1)));else y=Math.max(0,Math.min(h-1,y+(rnd()<.5?-1:1)))}}
  let nb=o.nb,gb=0;while(nb>0&&gb++<400){const i=ri(0,w*h-w-1);if(g[i]==='#'||g[i]==='O')continue;g[i]='O';nb--}
  let lv=o.lava;while(lv-->0){const x=ri(0,w-1),y=ri(Math.floor(h/2),h-1);g[at(x,y)]='~'}
  let gm=o.gems,guard=0;
  while(gm>0&&guard++<500){
    const i=ri(w,w*h-1);if(g[i]==='#'||g[i]==='~'||g[i]==='*'||g[i]==='O')continue;
    if(rnd()<.45&&g[i-w]!=='O'&&g[i-w]!=='#')g[i-w]='O';
    g[i]='*';gm--;
  }
  for(let y=0;y<h;y++)for(let x=0;x<w;x++){
    if(g[at(x,y)]!=='.')continue;let near=false;
    for(let yy=0;yy<y&&!near;yy++)if(g[at(x,yy)]==='O')near=true;
    for(let xx=Math.max(0,x-2);xx<=Math.min(w-1,x+2)&&!near;xx++)if(g[at(xx,y)]==='O'||(y>0&&g[at(xx,y-1)]==='O'))near=true;
    if(!near&&rnd()<o.thin)g[at(x,y)]=' ';
  }
  const px=ri(0,w-1),py=ri(0,1);g[at(px,py)]='P';if(py+1<h&&g[at(px,py+1)]==='~')return null;
  const rows=[];for(let y=0;y<h;y++)rows.push(g.slice(y*w,y*w+w).join(''));
  const s=RG.parse(rows);if(s.dead||s.p<0||s.gems!==o.gems)return null;
  // niveau stocké après chute initiale des rochers
  const out=[];for(let y=0;y<h;y++){let r='';for(let x=0;x<w;x++){const i=y*w+x;r+=i===s.p?'P':s.g[i]}out.push(r)}
  return out;
}
const TUTO=[
  ["P...*...", ".##.##..", "..*...*.", "........"],
  ["P O  *", "### ##"],
  ["P   O   ", "    *   ", " ..   . ", "  O   O ", "  *   * "],
  ["P  O ~ *", "########"],
];
const FROM=+(process.argv[3]||0),TO=+(process.argv[4]||40);
const levels=[];
if(FROM===0)for(const rows of TUTO){const r=explore(RG.parse(rows),5e5);if(!r||!r.ok)throw Error('tuto insoluble '+rows);levels.push({rows,par:r.len})}
const N=40-TUTO.length;let retry=0;
for(let i=Math.max(0,FROM-TUTO.length);i<TO-TUTO.length;i++){
  seed=(+(process.argv[2]||1)*7919+i*104729+retry*31337)>>>0;
  const t=i/(N-1),w=[7,8,8,9,9,10][Math.min(5,Math.floor(t*6))],h=[5,5,6,6,6,6][Math.min(5,Math.floor(t*6))];
  const o={wall:.15+t*.13,empty:.25,tunnels:2,nb:2+Math.round(t*3),lava:0,gems:3+Math.round(t*3),thin:.6+t*.4};
  const target=6+t*34,cands=[],t0=Date.now();let tries=0;
  while(cands.length<40&&Date.now()-t0<45000){
    tries++;o.lava=i<3?0:ri(0,1+Math.round(t*1.5));
    const rows=gen(w,h,o);if(!rows)continue;
    const r=explore(RG.parse(rows),120000);if(!r||!r.ok||r.len<6)continue;
    if(i>2&&r.pushes+r.falls+r.lava<1)continue;
    if(r.traps<Math.floor(t*3)||r.badRatio<t*.25)continue;
    cands.push({rows,par:r.len,...r});
  }
  if(!cands.length){process.stderr.write('aucun candidat, on recommence\n');retry++;i--;continue}
  cands.sort((a,b)=>Math.abs(a.score-target)-Math.abs(b.score-target));
  const c=cands[0];levels.push(c);
  process.stderr.write(`niveau ${i+TUTO.length+1} ${w}x${h} essais=${tries} cands=${cands.length} cible=${target.toFixed(0)} score=${c.score.toFixed(1)} coups=${c.par} pièges=${c.traps} perdants=${(c.badRatio*100).toFixed(0)}% poussées=${c.pushes} chutes=${c.falls} lave=${c.lava} états=${c.n}\n`);
}
console.log(JSON.stringify(levels.map(l=>({rows:l.rows,par:l.par}))));
