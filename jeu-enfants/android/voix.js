/* Remplace speechSynthesis, absent de WebView, par la voix d'Android (objet Natif). */
{
let cur=null,n=0;const ev=new EventTarget();
class U{constructor(t){this.text=t}}
const s={
 getVoices:()=>{const c={};return JSON.parse(Natif.voix()).map(([u,l])=>({voiceURI:u,lang:l,name:`Voix ${c[l]=(c[l]||0)+1} (${l})`}))},
 speak(u){u.id='f'+ ++n;cur=u;Natif.parler(u.id,u.text,u.voice?.voiceURI||'')},
 cancel(){cur=null;Natif.taire()},
 addEventListener:(...a)=>ev.addEventListener(...a)};
Object.defineProperty(window,'speechSynthesis',{value:s,configurable:true});
Object.defineProperty(window,'SpeechSynthesisUtterance',{value:U,configurable:true});
window.voixNatives=()=>ev.dispatchEvent(new Event('voiceschanged'));
window.voixEvenement=(id,t)=>{if(cur?.id===id)cur['on'+t]?.({error:t==='error'?'synthesis-failed':undefined})};
}
