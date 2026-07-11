(() => {
  const fallback = 'en';
  let original = new Map();
  const selectors = [];
  async function load(){
    const res=await fetch('translations.json'); const dict=await res.json();
    Object.keys(dict.ru).filter(k=>!k.startsWith('doc.')&&!k.startsWith('meta.')).forEach(sel=>{
      const el=document.querySelector(sel); if(el){ original.set(sel,el.innerHTML); selectors.push(sel); }
    });
    document.querySelectorAll('.lang-button').forEach(b=>b.addEventListener('click',()=>apply(b.dataset.lang,dict)));
    const saved=localStorage.getItem('ensa-language');
    const browser=(navigator.language||'en').toLowerCase();
    const initial=saved || (browser.startsWith('ka')?'ka':browser.startsWith('ru')?'ru':'en');
    apply(initial,dict);
  }
  function apply(lang,dict){
    if(!['en','ka','ru'].includes(lang)) lang=fallback;
    document.documentElement.lang=lang;
    document.title=lang==='en'?'ENSA Neoenergy | Waste Heat to Power in the South Caucasus':dict[lang]['doc.title'];
    const md=document.querySelector('meta[name="description"]'); if(md) md.content=lang==='en'?'ENSA Neoenergy brings proven organic Rankine cycle technology to Georgia and Armenia, helping industrial sites turn waste heat into clean electricity.':dict[lang]['meta.description'];
    selectors.forEach(sel=>{ const el=document.querySelector(sel); if(el) el.innerHTML=lang==='en'?original.get(sel):(dict[lang][sel]??original.get(sel)); });
    document.querySelectorAll('.lang-button').forEach(b=>{ const active=b.dataset.lang===lang; b.classList.toggle('is-active',active); b.setAttribute('aria-pressed',active); });
    localStorage.setItem('ensa-language',lang);
    const frame=document.querySelector('.map-panel iframe'); if(frame) frame.contentWindow?.postMessage({type:'ensa-language',lang},'*');
  }
  window.addEventListener('DOMContentLoaded',load);
})();