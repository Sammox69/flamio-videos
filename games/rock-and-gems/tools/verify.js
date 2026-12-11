// Vérifie que chaque niveau de src/levels.json est soluble et que "par" est bien le minimum de coups.
const RG=require('../src/logic.js'),levels=require('../src/levels.json');
const D=[[1,0],[-1,0],[0,1],[0,-1]];let bad=0;
levels.forEach((l,i)=>{
  const s0=RG.parse(l.rows);const seen=new Set([RG.key(s0)]);let q=[s0],d=0,found=-1;
  while(q.length&&found<0){d++;const nq=[];for(const s of q)for(const [dx,dy] of D){const t=RG.move(s,dx,dy);if(!t||t.dead)continue;const k=RG.key(t);if(seen.has(k))continue;seen.add(k);if(t.gems===0){found=d;break}nq.push(t)}q=nq}
  const ok=found===l.par;if(!ok)bad++;console.log(`niveau ${i+1}: ${ok?'ok':'ERREUR'} (meilleure solution ${found}, attendu ${l.par})`);
});
process.exit(bad?1:0);
