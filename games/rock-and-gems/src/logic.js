// Règles de Rock & Gems (casse-tête). Partagées par le jeu et par le générateur de niveaux.
// Cases : '#' bloc incassable, '.' terre, ' ' vide, 'O' rocher, '*' gemme, '~' lave, 'P' mineur.
const RG=(()=>{
  function parse(rows){
    const h=rows.length,w=Math.max(...rows.map(r=>r.length)),g=[];let p=-1,gems=0;
    for(let y=0;y<h;y++)for(let x=0;x<w;x++){let c=rows[y][x]||'#';if(c==='P'){p=y*w+x;c=' '}if(c==='*')gems++;g.push(c)}
    const s={w,h,g,p,gems,dead:false,ev:null,falls:[]};s.dead=settle(s);return s;
  }
  // Fait tomber les rochers sans appui. Un rocher qui a déjà chuté d'au moins une case et arrive sur le mineur l'écrase.
  function settle(s){
    const {w,h,g}=s;let moved=true,dead=false;
    while(moved){
      moved=false;
      for(let y=h-2;y>=0;y--)for(let x=0;x<w;x++){
        const i=y*w+x;if(g[i]!=='O')continue;
        let j=i,n=0;
        for(;;){
          const b=j+w;if(b>=w*h)break;
          if(b===s.p){if(n>0)dead=true;break}
          if(g[b]===' '){g[j]=' ';g[b]='O';j=b;n++;moved=true;continue}
          if(g[b]==='~'){g[j]=' ';g[b]=' ';n++;moved=true;s.falls.push([i,b,1]);j=-1;break}
          break;
        }
        if(n>0&&j>=0)s.falls.push([i,j,0]);
      }
    }
    return dead;
  }
  function move(s,dx,dy){
    const {w,h}=s,x=s.p%w,y=(s.p/w)|0,nx=x+dx,ny=y+dy;
    if(nx<0||ny<0||nx>=w||ny>=h)return null;
    const i=ny*w+nx,c=s.g[i];
    if(c==='#'||c==='~')return null;
    const g=s.g.slice();let gems=s.gems,ev='walk',push=null;
    if(c==='O'){
      if(dy!==0)return null;const bx=nx+dx;if(bx<0||bx>=w)return null;const b=ny*w+bx;
      if(g[b]===' ')g[b]='O';else if(g[b]==='~'){g[b]=' ';ev='lava'}else return null;
      g[i]=' ';if(ev!=='lava')ev='push';push=[i,b];
    }else if(c==='*'){gems--;g[i]=' ';ev='gem'}
    else if(c==='.'){g[i]=' ';ev='dig'}
    const n={w,h,g,p:i,gems,dead:false,ev,push,falls:[]};
    n.dead=settle(n);return n;
  }
  // Empreinte d'un état. Les rochers ne remontent jamais : la terre située au-dessus du plus haut rocher
  // ne pourra jamais les retenir ni les bloquer, elle équivaut donc à du vide.
  const key=s=>{const f=s.g.indexOf('O'),lim=f<0?s.g.length:f-f%s.w;let k='';for(let i=0;i<s.g.length;i++){const c=s.g[i];k+=i<lim&&c==='.'?' ':c}return s.p+'|'+k};
  return {parse,settle,move,key};
})();
if(typeof module!=='undefined')module.exports=RG;
