// Language switcher behaviour, and on the English home page only, a one-time
// suggestion of the visitor's own language. Loaded (not deferred) from the
// head block tools/i18n/build.py writes, so a remembered choice redirects
// before the English page paints.
(function(){
  var KEY = 'ps-lang';
  var HOMES = { it: '/it/', fr: '/fr/', de: '/de/', es: '/es/', 'pt-BR': '/pt-br/', 'zh-Hant': '/zh-hant/', vi: '/vi/' };
  var SUGGEST = {
    it: { text: 'Questa pagina è disponibile anche in italiano.', go: 'Leggi in italiano', close: 'Chiudi' },
    fr: { text: 'Cette page existe aussi en français.', go: 'Lire en français', close: 'Fermer' },
    de: { text: 'Diese Seite gibt es auch auf Deutsch.', go: 'Auf Deutsch lesen', close: 'Schließen' },
    es: { text: 'Esta página también está en español.', go: 'Leer en español', close: 'Cerrar' },
    'pt-BR': { text: 'Esta página também está em português.', go: 'Ler em português', close: 'Fechar' },
    'zh-Hant': { text: '本頁也有繁體中文版。', go: '以繁體中文閱讀', close: '關閉' },
    vi: { text: 'Trang này cũng có bản tiếng Việt.', go: 'Đọc bằng tiếng Việt', close: 'Đóng' }
  };
  function get(){ try { return localStorage.getItem(KEY); } catch(e){ return null; } }
  function set(v){ try { localStorage.setItem(KEY, v); } catch(e){} }

  // Only the English home decides anything; every other page just remembers clicks.
  var path = location.pathname;
  var onEnglishHome = (path === '/' || path === '/index.html') && document.documentElement.lang === 'en';
  var suggest = null;
  if(onEnglishHome && !/[?&]lang=en(&|$)/.test(location.search)){
    var chosen = get();
    if(chosen && HOMES[chosen]){
      // The visitor picked this language in the switcher before; picking
      // English there stores 'en' and lands here without a redirect.
      location.replace(HOMES[chosen] + location.hash);
      return;
    }
    if(!chosen){
      var prefs = navigator.languages && navigator.languages.length ? navigator.languages : [navigator.language || 'en'];
      for(var i = 0; i < prefs.length; i++){
        var l = String(prefs[i] || '').toLowerCase();
        if(l.slice(0, 2) === 'en') break;              // English preferred: nothing to suggest
        // Any Portuguese gets pt-BR; any Chinese gets Traditional, the only Chinese there is.
        var code = l.slice(0, 2) === 'pt' ? 'pt-BR' : l.slice(0, 2) === 'zh' ? 'zh-Hant' : l.slice(0, 2);
        if(HOMES[code]){ suggest = code; break; }
      }
    }
  }

  function ready(fn){
    if(document.readyState === 'loading') document.addEventListener('DOMContentLoaded', fn);
    else fn();
  }

  ready(function(){
    // An explicit pick in the switcher is remembered.
    document.addEventListener('click', function(e){
      var a = e.target.closest && e.target.closest('a[data-lang]');
      if(a) set(a.getAttribute('data-lang'));
    });
    // The menu closes on Escape (focus back on its button) and on a click outside.
    document.addEventListener('keydown', function(e){
      if(e.key !== 'Escape') return;
      var open = document.querySelector('.lang details[open]');
      if(open){ open.open = false; open.querySelector('summary').focus(); }
    });
    document.addEventListener('click', function(e){
      var open = document.querySelector('.lang details[open]');
      if(open && !open.contains(e.target)) open.open = false;
    });

    if(!suggest) return;
    var s = SUGGEST[suggest];
    var box = document.createElement('div');
    box.className = 'langsuggest';
    box.setAttribute('role', 'region');
    box.setAttribute('aria-label', s.text);
    box.lang = suggest;
    var p = document.createElement('p');
    p.textContent = s.text;
    var go = document.createElement('a');
    go.href = HOMES[suggest] + location.hash;
    go.hreflang = suggest;
    go.setAttribute('data-lang', suggest);
    go.textContent = s.go;
    var x = document.createElement('button');
    x.type = 'button';
    x.setAttribute('aria-label', s.close);
    x.innerHTML = '<svg viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" aria-hidden="true" focusable="false"><path d="M6 6l12 12M18 6L6 18"/></svg>';
    x.addEventListener('click', function(){ set('en'); box.remove(); });
    box.appendChild(p); box.appendChild(go); box.appendChild(x);
    document.body.appendChild(box);
  });
})();
