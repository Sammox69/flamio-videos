// Simule des parties entre bots pour vérifier règles et équilibrage : node jeu/test_moteur.js
const fs=require('fs'),path=require('path');
const src=fs.readFileSync(path.join(__dirname,'index.html'),'utf8').match(/<script id="moteur">([\s\S]*?)<\/script>/)[1];
const E=new Function(src+';return E')();
function partie(n,rythme){
  const S=E.nouveau(Array.from({length:n},(_,i)=>({nom:'B'+i,bot:true,style:i%3,metier:-1,reve:-1})),rythme);
  // Tous bots : la partie doit pouvoir finir normalement.
  let g=0;while(!S.fin&&g++<3000){
    const j=E.J(S);if(S.phase==='lancer'){E.botAvant(S);E.lancer(S)}
    if(S.dec)E.botChoix(S);
    if(S.phase==='fin'||(j.out&&!S.fin))E.finTour(S);
    for(const x of S.j){for(const k of['cash','pret','pretM','moral','cou'])if(!Number.isFinite(x[k])||x[k]<0)throw Error(`${k}=${x[k]}`);
      if(x.moral>5||x.moral<1)throw Error('moral '+x.moral)}
    const T=JSON.stringify(S);if(T.includes('null,')&&S.quai.includes(null))throw Error('quai vide')}
  return S}
for(const [n,r] of [[1,1],[2,1],[3,1],[6,1],[1,3],[3,3]]){
  const N=1500,t=[],s=[],v={},st=[0,0,0];let bloque=0,out=0,js=0;
  for(let i=0;i<N;i++){const S=partie(n,r);if(!S.fin){bloque++;continue}v[S.fin.pq]=(v[S.fin.pq]||0)+1;t.push(S.tour);
    S.j.forEach(j=>{js++;j.out&&out++;j.sortie&&s.push(j.sortie)});if(S.fin.g>=0)st[S.j[S.fin.g].style]++}
  const q=(a,p)=>a.sort((x,y)=>x-y)[Math.floor(a.length*p)];
  console.log(`${n} joueurs, épargne x${r} : tours ${q(t,.1)}/${q(t,.5)}/${q(t,.9)}, sortie ${q(s,.1)}/${q(s,.5)}/${q(s,.9)}, naufrages ${(out/js*100).toFixed(1)} %, bloquées ${bloque}`,v,'styles',st)}
