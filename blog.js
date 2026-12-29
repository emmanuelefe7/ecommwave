/* Blog: search with suggestions (homepage and blog page), topics, show more */
(()=>{const f=document.querySelector('[data-find]');if(!f)return;
const inp=f.querySelector('input'),box=f.querySelector('ul'),grid=document.querySelector('[data-grid]'),esc=t=>t.replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
let P=null,load=()=>P||(P=new Promise(k=>{const e=document.createElement('script');e.src='blog/data.js';e.onload=()=>k(window.HB||[]);e.onerror=()=>k([]);document.head.append(e)}));
const STOP=new Set('a an the is are am be my me i we our you your it its to of in on for and or with how why what when do does did can cant not no get getting have has from this that at by as so'.split(' '));
const SAME={gmb:'google',gbp:'google',gmc:'merchant',banned:'suspended',blocked:'suspended',disabled:'suspended',removed:'suspended',deleted:'missing',gone:'missing',lost:'missing',disappeared:'missing',stars:'reviews',rating:'reviews',feedback:'reviews',refused:'disapproved',rejected:'disapproved',disapprove:'disapproved',shopping:'merchant',feed:'merchant',ppc:'ads',adwords:'ads',advert:'ads',adverts:'ads',campaign:'ads',spend:'budget',money:'budget',analytics:'ga4',tracking:'ga4',numbers:'ga4',maps:'map',seo:'ranking',position:'ranking',home:'address',move:'address',moved:'address',postcard:'verification',verify:'verification',verified:'verification',video:'verification'};
const words=t=>t.toLowerCase().replace(/[’']/g,'').split(/[^a-z0-9]+/).filter(Boolean);
const near=(a,b)=>{if(Math.abs(a.length-b.length)>1)return false;let i=0,j=0,e=0;while(i<a.length&&j<b.length){if(a[i]===b[j]){i++;j++;continue}if(++e>1)return false;if(a.length>b.length)i++;else if(b.length>a.length)j++;else{i++;j++}}return e+(a.length-i)+(b.length-j)<=1};
const hit=(q,L,w)=>{let s=0;for(const x of L){if(x===q)return w*1.5;if(x.startsWith(q))s=Math.max(s,w);else if(q.length>4&&near(q,x))s=Math.max(s,w*.6)}return s};
function search(q,A){let T=words(q);const K=T.filter(t=>!STOP.has(t));if(K.length)T=K;if(!T.length)return A;
 return A.map(a=>{const t=words(a.t),k=words(a.k+' '+a.c),d=words(a.d);let s=0,m=0;for(const w of T){const v=[w,SAME[w]].filter(Boolean),b=Math.max(...v.map(z=>hit(z,t,6)+hit(z,k,5)+hit(z,d,2)));if(b){s+=b;m++}}return[a,m/T.length>=.5?s*(m/T.length):0]}).filter(r=>r[1]>0).sort((a,b)=>b[1]-a[1]).map(r=>r[0])}
const mark=(t,q)=>{const T=words(q).filter(w=>w.length>1&&!STOP.has(w));return esc(t).replace(/[A-Za-z0-9’']+/g,w=>T.some(x=>w.toLowerCase().startsWith(x))?'<b>'+w+'</b>':w)};
let at=-1,L=[];const close=()=>{box.hidden=true;inp.setAttribute('aria-expanded','false');inp.removeAttribute('aria-activedescendant');at=-1};
const EXT=/\.html$/.test(location.pathname)||location.hostname==='localhost'||!/helentech\.online$|vercel\.app$/.test(location.hostname)?'.html':'';const WA='https://wa.me/2349010843157?text=';
async function suggest(){const q=inp.value.trim();if(!q){close();return}const A=await load();if(q!==inp.value.trim())return;L=search(q,A).slice(0,6);at=-1;
 box.innerHTML=L.length?L.map((a,i)=>`<li role="option" id="bo${i}" aria-selected="false" data-s="${a.s}">${mark(a.t,q)}<small>${esc(a.c)}</small></li>`).join(''):`<li class="none">Nothing on that yet. <a href="${WA+encodeURIComponent('Hi Helen, my question is: '+q)}">Ask Helen on WhatsApp</a></li>`;
 box.hidden=false;inp.setAttribute('aria-expanded','true')}
const go=s=>location.href='blog/'+s+EXT;
inp.addEventListener('input',suggest);inp.addEventListener('focus',()=>{load();if(inp.value.trim())suggest()});
inp.addEventListener('keydown',e=>{const o=[...box.querySelectorAll('[role=option]')];if(e.key==='Escape'){close();return}if((e.key==='ArrowDown'||e.key==='ArrowUp')&&!box.hidden&&o.length){e.preventDefault();at=(at+(e.key==='ArrowDown'?1:-1)+o.length)%o.length;o.forEach((x,i)=>x.setAttribute('aria-selected',i===at));inp.setAttribute('aria-activedescendant','bo'+at);o[at].scrollIntoView({block:'nearest'})}else if(e.key==='Enter'&&at>=0){e.preventDefault();go(L[at].s)}});
box.addEventListener('mousedown',e=>{if(!e.target.closest('a'))e.preventDefault()});box.addEventListener('click',e=>{const l=e.target.closest('[data-s]');if(l)go(l.dataset.s)});
document.addEventListener('click',e=>{if(!f.contains(e.target))close()});
if(!grid)return;
/* the blog page itself */
const chips=[...document.querySelectorAll('.chips button')],st=document.querySelector('.stt'),more=document.querySelector('.mor'),first=grid.innerHTML;let cat='',q=new URLSearchParams(location.search).get('q')||'',n=12;
const card=a=>EXT?a.h:a.h.replace(/href="(blog\/[^"]+)\.html"/g,'href="$1"');
async function draw(){const A=await load();let R=q?search(q,A):A;if(cat)R=R.filter(a=>a.c===cat);const S=R.slice(0,n);
 grid.innerHTML=S.length?S.map(card).join(''):`<li class="nores"><h2>Nothing on that yet</h2><p>Send me your question and I will answer it.</p><a class="btn" href="${WA+encodeURIComponent('Hi Helen, my question is: '+(q||cat))}">Ask Helen on WhatsApp</a></li>`;
 st.textContent=q?`${R.length} ${R.length===1?'article':'articles'} for “${q}”${cat?' in '+cat:''}`:cat?`${R.length} ${R.length===1?'article':'articles'} in ${cat}`:'';more.hidden=R.length<=n}
chips.forEach(b=>b.addEventListener('click',()=>{cat=b.dataset.c;n=12;chips.forEach(x=>x.setAttribute('aria-pressed',x===b));draw()}));
more.querySelector('button').addEventListener('click',()=>{n+=12;draw()});
f.addEventListener('submit',e=>{e.preventDefault();q=inp.value.trim();n=12;close();history.replaceState(0,'',location.pathname+(q?'?q='+encodeURIComponent(q):''));draw()});
if(q){inp.value=q;draw()}
})();
