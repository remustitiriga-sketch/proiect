(() => {
'use strict';
const {el,inline,blocks,repoUrl,preview,loadMarkdown,setupLinks}=window.CDA;
const $=id=>document.getElementById(id);
const sourceFile=document.body.dataset.source||'slide-uri.md';
const demo=document.body.dataset.deck==='seminar';
const brandImage=(name,cls,alt)=>{const img=el('img',cls);img.src=window.CDA_BRAND?.[name]||'../assets/brand/'+name;img.alt=alt;img.decoding='sync';return img;};
let rawSlides=[], originals=[], index=0, dirty=new Set(), notesWindow=null;
const dialog=$('drawer'), stage=$('stage');
function splitDeck(text){
  const chunks=[];let cur=[],fenced=false,inNotes=false;
  for(const line of text.replace(/\r\n?/g,'\n').split('\n')){
    if(/^<!-- notes\s*$/.test(line.trim()))inNotes=true;
    if(!inNotes&&/^\s*```/.test(line))fenced=!fenced;
    if(!fenced&&!inNotes&&line.trim()==='---'){if(cur.join('\n').trim())chunks.push(cur.join('\n').trim());cur=[];continue;}
    cur.push(line);if(inNotes&&line.trim()==='-->')inNotes=false;
  }if(cur.join('\n').trim())chunks.push(cur.join('\n').trim());return chunks;
}
function parse(raw){
  const meta=raw.match(/^\s*<!--\s*section:\s*(.*?)\s*;\s*layout:\s*([\w-]+)\s*-->/);
  const notesMatch=raw.match(/<!--\s*notes\s*\n([\s\S]*?)-->/);
  let body=raw.replace(/<!--\s*notes\s*\n[\s\S]*?-->/g,'').replace(/<!--[^]*?-->/g,'').trim();
  const title=body.match(/^#\s+([^\n]+)/);if(!title)throw new Error('Fiecare slide trebuie să înceapă cu un titlu #.');
  body=body.slice(title[0].length).trim();let lead='';
  if(body&&!/^(##\s|```|\||>|[-*+]\s|\d+\.\s)/.test(body)){
    const end=body.indexOf('\n\n'); lead=end<0?body:body.slice(0,end);body=end<0?'':body.slice(end+2).trim();
  }
  const layouts=['cover','quote','cards','steps','files','compare','numbers','table','code','activity'];
  return {section:meta?meta[1]:'Atelier',layout:meta&&layouts.includes(meta[2])?meta[2]:'cards',title:title[1],lead,body,notes:notesMatch?notesMatch[1].trim():''};
}
function toSlide(data,n,total){
  const s=el('article','slide layout-'+data.layout);
  const kick=el('div','slide-kicker');const ident=el('div','slide-identity');ident.append(brandImage('cda-logo.webp','slide-cda-logo','CDA – UVT'));const section=el('div','slide-section');section.append(el('span','event-label','CDA 2026 · UVT'),el('span','section-label',data.section==='CDA 2026 · UVT'?'Atelier practic':data.section));if(dirty.has(n))section.append(el('span','preview-badge','Previzualizare locală'));ident.append(section);kick.append(ident,el('span','chapter-number',String(n+1).padStart(2,'0')+' / '+String(total).padStart(2,'0')));s.append(kick);
  if(data.layout==='cover')s.append(brandImage('etamade-sculpture.svg','cover-sculpture',''));
  const head=el('header','slide-header');head.append(inline(data.title,el('h1')));if(data.lead)head.append(inline(data.lead,el('p','lead')));s.append(head);
  const content=el('div','slide-body'); const parsed=blocks(data.body);const nodes=Array.from(parsed.children);
  const callouts=nodes.filter(n=>n.tagName==='BLOCKQUOTE');
  const before=[];const cards=[];let card=null;
  nodes.forEach(node=>{if(node.tagName==='BLOCKQUOTE')return;if(node.tagName==='H2'){card=el('section','slide-card');card.append(node);cards.push(card);}else if(card){card.append(node);}else{before.push(node);}});
  // A standalone QR link on a cover belongs beside the heading, not in the body.
  if(data.layout==='cover'){
    const qrIndex=before.findIndex(node=>{
      const link=node.firstElementChild;
      return node.tagName==='P' && node.children.length===1 && link?.matches('a.qr-link') && node.textContent.trim()===link.textContent.trim();
    });
    if(qrIndex!==-1){
      const [qr]=before.splice(qrIndex,1);
      qr.classList.add('cover-qr');
      head.classList.add('cover-header-with-qr');
      head.append(qr);
    }
  }
  if(data.layout==='steps')cards.forEach((c,j)=>c.prepend(el('span','step-number',String(j+1).padStart(2,'0'))));
  if(data.layout==='code'&&before.length===1&&before[0].tagName==='PRE'&&cards.length===1){const mix=el('div','mixed-grid');mix.append(before[0],cards[0]);content.append(mix);}
  else{before.forEach(n=>content.append(n));if(cards.length){const grid=el('div','card-grid');let cols=cards.length<=3?cards.length:cards.length===4?2:cards.length===5&&data.layout==='steps'?5:3;grid.style.setProperty('--cols',cols);cards.forEach(c=>grid.append(c));content.append(grid);}}
  callouts.forEach(q=>{q.classList.add('callout');content.append(q)});s.append(content);
  const foot=el('footer','slide-footer');foot.append(el('span','footer-conference','Universitatea de Vest din Timișoara · CDA 2026'));const right=el('div','footer-author');right.append(el('span','','Adrian Marinescu'),brandImage('etamade-logo.svg','slide-etamade-logo','ETAMADE'));foot.append(right);s.append(foot);return s;
}
function updateSpeaker(){
  if(!notesWindow||notesWindow.closed||!rawSlides.length)return;
  try{const d=notesWindow.document,data=parse(rawSlides[index]);d.getElementById('speaker-position').textContent=`Slide ${index+1} / ${rawSlides.length} · ${data.section}`;d.getElementById('speaker-title').textContent=data.title;const body=d.getElementById('speaker-notes');body.replaceChildren(d.importNode(blocks(data.notes||'Nu există note pentru acest slide.'),true));d.getElementById('speaker-next').textContent=index+1<rawSlides.length?parse(rawSlides[index+1]).title:'Finalul prezentării';d.getElementById('speaker-prev-btn').disabled=index===0;d.getElementById('speaker-next-btn').disabled=index===rawSlides.length-1;}catch(_){notesWindow=null;}
}
function openSpeaker(){
  if(notesWindow&&!notesWindow.closed){notesWindow.focus();updateSpeaker();return;}
  notesWindow=window.open('','CDA-speaker-'+(demo?'seminar':'atelier'),'popup,width=980,height=760');
  if(!notesWindow){return false;}
  const d=notesWindow.document;d.open();d.write('<!doctype html><html lang="ro"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>Note pentru prezentator · CDA 2026</title><style>body{font-family:system-ui,-apple-system,sans-serif;background:#f5f5f7;color:#1d1d1f;line-height:1.6;margin:0;padding:24px}main{max-width:900px;margin:auto}h1{font-size:clamp(1.45rem,3vw,2.1rem);line-height:1.2;color:#163f72}h2{font-size:1.1rem}#speaker-notes{padding:18px 22px;background:white;border-radius:14px;font-size:1.1rem}button{background:#0066cc;color:white;border:0;border-radius:20px;padding:10px 18px;font:inherit;cursor:pointer;margin-right:8px}button:disabled{opacity:.4}a{color:#0066cc}code{overflow-wrap:anywhere}pre{white-space:pre-wrap}#speaker-position{color:#65656b;font-weight:650}#speaker-next{color:#163f72}</style></head><body><main><p id="speaker-position"></p><h1 id="speaker-title"></h1><p><button id="speaker-prev-btn">← Anterior</button><button id="speaker-next-btn">Următor →</button></p><section id="speaker-notes"></section><h2>Urmează</h2><p id="speaker-next"></p><p><small>Fereastra poate fi mutată pe monitorul prezentatorului. Folosiți săgețile sau butoanele pentru a controla prezentarea.</small></p></main></body></html>');d.close();
  d.getElementById('speaker-prev-btn').onclick=()=>go(index-1);d.getElementById('speaker-next-btn').onclick=()=>go(index+1);d.addEventListener('keydown',e=>{if(e.key==='ArrowRight'||e.key==='PageDown'){e.preventDefault();go(index+1);}else if(e.key==='ArrowLeft'||e.key==='PageUp'){e.preventDefault();go(index-1);}});updateSpeaker();return true;
}
function fit(){
  if(!stage.firstElementChild||matchMedia('(max-width:720px),(max-aspect-ratio:1/1)').matches)return;
  const s=stage.firstElementChild; s.classList.remove('compact');
  const footer=s.querySelector('.slide-footer');const content=s.querySelector('.slide-body');if(!footer||!content)return;
  const overflow=()=>s.scrollHeight>s.clientHeight+1||footer.getBoundingClientRect().bottom>s.getBoundingClientRect().bottom+1||content.scrollHeight>content.clientHeight+2;
  if(overflow())s.classList.add('compact');
}
function go(n,hash=true){
  if(!rawSlides.length)return;index=Math.max(0,Math.min(rawSlides.length-1,Number.isFinite(n)?Math.trunc(n):index));
  try{const data=parse(rawSlides[index]);const s=toSlide(data,index,rawSlides.length);stage.replaceChildren(s);s.id='slide';
    $('current-section').textContent=data.section;$('slide-number').value=index+1;$('slide-number').max=rawSlides.length;$('total').textContent='/ '+rawSlides.length;
    $('prev').disabled=index===0;$('next').disabled=index===rawSlides.length-1;
    const progress=Math.round((index+1)/rawSlides.length*100);$('progress').setAttribute('aria-valuenow',progress);$('progress').firstElementChild.style.width=progress+'%';
    document.title=`${index+1} · ${data.title} | CDA 2026`;
    if(hash&&location.hash!==`#slide-${index+1}`){try{history.replaceState(null,'',`#slide-${index+1}`);}catch(_){location.hash=`#slide-${index+1}`;}}
    if(matchMedia('(max-width:720px),(max-aspect-ratio:1/1)').matches)window.scrollTo(0,0);
    requestAnimationFrame(fit);updateSpeaker();
  }catch(err){showError(err.message);}
}
function showError(message){stage.replaceChildren(el('div','error',message));}
function fromHash(){const m=location.hash.match(/^#slide-(\d+)$/);return m?Number(m[1])-1:0;}
function downloadSource(){const blob=new Blob([rawSlides.join('\n\n---\n\n')+'\n'],{type:'text/markdown;charset=utf-8'});const url=URL.createObjectURL(blob);const a=el('a');a.href=url;a.download=sourceFile;document.body.append(a);a.click();a.remove();setTimeout(()=>URL.revokeObjectURL(url),2000);}
function openDrawer(mode){
  if(!rawSlides.length)return;dialog.dataset.mode=mode;const c=$('drawer-content');c.replaceChildren();const data=parse(rawSlides[index]);
  if(mode==='overview'){
    $('drawer-title').textContent='Cuprins · '+rawSlides.length+' slide-uri';const grid=el('div','overview-grid');rawSlides.forEach((raw,i)=>{const d=parse(raw);const b=el('button','overview-item'+(i===index?' active':''));if(i===index)b.setAttribute('aria-current','true');b.append(el('b','',String(i+1).padStart(2,'0')),el('span','',d.title));b.addEventListener('click',()=>{dialog.close();go(i)});grid.append(b)});c.append(grid);
  }else if(mode==='notes'){
    $('drawer-title').textContent=`Note pentru slide-ul ${index+1}`;c.append(el('p','muted',data.title));c.append(blocks(data.notes||'Nu există note pentru acest slide.'));c.append(el('p','notice','Notele sunt incluse în sursa publică Markdown. Nu introduceți informații confidențiale.'));const separate=el('button','primary small','Deschide notele într-o fereastră separată');separate.addEventListener('click',()=>{if(openSpeaker()!==false){dialog.close();}else{c.append(el('p','notice','Browserul a blocat fereastra. Permiteți ferestrele pop-up sau utilizați acest panou.'));}});c.prepend(separate);
  }else{
    $('drawer-title').textContent=`Sursa Markdown · slide ${index+1}`;
    c.append(el('p','notice','Puteți modifica temporar acest slide și vedea rezultatul. Previzualizarea nu creează un commit și nu modifică site-ul publicat. Pentru modificări permanente, salvați în GitHub.'));
    const input=el('textarea','source-editor');input.value=rawSlides[index];input.setAttribute('aria-label','Markdown pentru slide-ul curent');input.spellcheck=false;c.append(input);
    const status=el('p','notice','');status.setAttribute('role','status');const actions=el('div','drawer-actions');
    const preview=el('button','primary small','Previzualizează');preview.addEventListener('click',()=>{try{const p=splitDeck(input.value);if(p.length!==1)throw new Error('Aici puteți edita un singur slide. Pentru a adăuga slide-uri, folosiți fișierul-sursă complet.');parse(p[0]);rawSlides[index]=p[0];if(rawSlides[index]!==originals[index])dirty.add(index);else dirty.delete(index);dialog.close();go(index)}catch(err){status.textContent=err.message}});
    const reset=el('button','small','Revino la original');reset.addEventListener('click',()=>{rawSlides[index]=originals[index];dirty.delete(index);input.value=originals[index];status.textContent='Versiunea inițială a fost restaurată.';go(index)});
    const dl=el('button','small','Descarcă toate slide-urile (.md)');dl.addEventListener('click',()=>{try{const p=splitDeck(input.value);if(p.length!==1)throw new Error('Sursa trebuie să conțină un singur slide.');parse(p[0]);rawSlides[index]=p[0];if(rawSlides[index]!==originals[index])dirty.add(index);else dirty.delete(index);downloadSource();go(index);status.textContent='Fișierul descărcat include și modificarea din editor.';}catch(err){status.textContent=err.message;}});
    const link=el('a','button small',preview?'Consultă versiunea PR pe GitHub':'Editează pe GitHub');link.href=repoUrl('/edit/main/docs/prezentare/'+sourceFile);link.target='_blank';link.rel='noopener noreferrer';actions.append(preview,reset,dl,link);c.append(actions,status);
    c.append(el('p','notice','Un titlu marcat cu # începe slide-ul; ## delimitează o secțiune, iar --- separă slide-urile. Comentariul notes conține notele prezentatorului.'));
  }
  if(!dialog.open)dialog.showModal();
  dialog.scrollTop=0;
  c.scrollTop=0;
  if(mode==='overview'){
    const active=c.querySelector('.overview-item.active');
    if(active){
      active.focus({preventScroll:true});
      const area=c.getBoundingClientRect(), item=active.getBoundingClientRect();
      if(item.bottom>area.bottom-12)c.scrollTop+=item.bottom-area.bottom+24;
    }
  }
}
async function fullscreen(){try{if(document.fullscreenElement)await document.exitFullscreen();else if(document.documentElement.requestFullscreen)await document.documentElement.requestFullscreen();else $('fullscreen-button').title='Folosiți modul ecran complet al browserului';}catch(_){} }
$('prev').addEventListener('click',()=>go(index-1));$('next').addEventListener('click',()=>go(index+1));$('overview-button').addEventListener('click',()=>openDrawer('overview'));$('notes-button').addEventListener('click',()=>openDrawer('notes'));$('source-button').addEventListener('click',()=>openDrawer('source'));$('fullscreen-button').addEventListener('click',fullscreen);$('close-drawer').addEventListener('click',()=>dialog.close());$('slide-number').addEventListener('change',()=>go(Number($('slide-number').value)-1));$('slide-number').addEventListener('keydown',e=>{if(e.key==='Enter'){go(Number(e.target.value)-1);e.target.blur()}});
document.addEventListener('keydown',e=>{if(dialog.open||e.altKey||e.ctrlKey||e.metaKey||['INPUT','TEXTAREA','SELECT'].includes(e.target.tagName)||(e.key===' '&&['BUTTON','A'].includes(e.target.tagName))||e.target.isContentEditable)return;switch(e.key.toLowerCase()){case 'arrowright':case 'arrowdown':case 'pagedown':case ' ':e.preventDefault();go(index+1);break;case 'arrowleft':case 'arrowup':case 'pageup':e.preventDefault();go(index-1);break;case 'home':e.preventDefault();go(0);break;case 'end':e.preventDefault();go(rawSlides.length-1);break;case 'f':fullscreen();break;case 'o':openDrawer('overview');break;case 'n':openDrawer('notes');break;case 's':openDrawer('source');break;}});
window.addEventListener('hashchange',()=>go(fromHash(),false));window.addEventListener('resize',()=>requestAnimationFrame(fit));document.addEventListener('fullscreenchange',()=>requestAnimationFrame(fit));
let swipeStart=null;stage.addEventListener('touchstart',e=>{swipeStart=e.touches[0].clientX},{passive:true});stage.addEventListener('touchend',e=>{if(swipeStart===null)return;const d=e.changedTouches[0].clientX-swipeStart;if(Math.abs(d)>70)go(index+(d<0?1:-1));swipeStart=null;},{passive:true});
window.addEventListener('beforeprint',()=>{document.querySelector('.print-all')?.remove();const all=el('div','print-all');rawSlides.forEach((raw,i)=>{const p=el('div','print-stage');p.append(toSlide(parse(raw),i,rawSlides.length));all.append(p)});document.body.append(all)});window.addEventListener('afterprint',()=>document.querySelector('.print-all')?.remove());
(async()=>{setupLinks();try{let text=window.CDA_EMBEDDED_MARKDOWN;if(!text){text=await loadMarkdown(sourceFile);}rawSlides=splitDeck(text);if(!rawSlides.length)throw new Error('Nu am găsit niciun slide.');rawSlides.forEach(parse);originals=rawSlides.slice();go(fromHash(),false);}catch(err){showError(err.message+' Pentru afișare locală, consultați documentația tehnică din organizare/intretinere.md sau utilizați exportul HTML offline.');}})();
})();
