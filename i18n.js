(() => {
  const fallback = 'en';
  const version = '20260712-4';
  let original = new Map();
  const selectors = [];
  let currentLang = fallback;
  async function load(){
    const res=await fetch(`translations.json?v=${version}`); const dict=await res.json();
    Object.keys(dict.ru).filter(k=>!k.startsWith('doc.')&&!k.startsWith('meta.')).forEach(sel=>{
      const el=document.querySelector(sel); if(el){ original.set(sel,el.innerHTML); selectors.push(sel); }
    });
    document.querySelectorAll('.lang-button').forEach(b=>b.addEventListener('click',()=>apply(b.dataset.lang,dict)));
    const frame=document.querySelector('.map-panel iframe');
    if(frame) frame.addEventListener('load',()=>syncMapLanguage(currentLang));
    const saved=localStorage.getItem('ensa-language');
    const browser=(navigator.language||'en').toLowerCase();
    const initial=saved || (browser.startsWith('ka')?'ka':browser.startsWith('ru')?'ru':'en');
    apply(initial,dict);
  }
  function sendMapLanguage(lang){
    const frame=document.querySelector('.map-panel iframe');
    if(frame?.contentWindow) frame.contentWindow.postMessage({type:'ensa-language',lang},window.location.origin);
  }
  function syncMapLanguage(lang){
    sendMapLanguage(lang);
    window.setTimeout(()=>sendMapLanguage(currentLang),250);
    window.setTimeout(()=>sendMapLanguage(currentLang),1000);
  }
  function apply(lang,dict){
    if(!['en','ka','ru'].includes(lang)) lang=fallback;
    currentLang=lang;
    document.documentElement.lang=lang;
    document.title=lang==='en'?'ENSA Neoenergy | Waste Heat-to-Power in the South Caucasus':dict[lang]['doc.title'];
    const md=document.querySelector('meta[name="description"]'); if(md) md.content=lang==='en'?'ENSA Neoenergy helps industrial operators in Georgia and Armenia recover waste heat with proven ORC technology and turn it into on-site power.':dict[lang]['meta.description'];
    selectors.forEach(sel=>{ const el=document.querySelector(sel); if(el) el.innerHTML=lang==='en'?original.get(sel):(dict[lang][sel]??original.get(sel)); });
    document.querySelectorAll('.lang-button').forEach(b=>{ const active=b.dataset.lang===lang; b.classList.toggle('is-active',active); b.setAttribute('aria-pressed',active); });
    localStorage.setItem('ensa-language',lang);
    syncMapLanguage(lang);
  }
  window.addEventListener('DOMContentLoaded',load);
})();
