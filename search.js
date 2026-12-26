// Search: type-ahead, forgiving matching (typos, accents, Arabic letter forms), in the app's current language.
// SEARCH.box({...})    a box with a results list: the app-wide search, or a panel's own search.
// SEARCH.filter({...}) a box that filters a panel's list in place.
// SEARCH.match(q, s)   {score, at, len} or null: at and len index the original text s.
// The same file serves every GIS for Equity app; keep the copies identical.
(function(){
'use strict';

// Text folded for matching, with each folded character's index in the original kept in map.
function fold(s){
  s = String(s == null ? '' : s);
  var t = '', map = [];
  for(var i = 0; i < s.length; i++){
    var c = s[i].normalize('NFD').replace(/[\u0300-\u036f]/g, '')
      .replace(/[\u064B-\u065F\u0670\u0640]/g, '')   // Arabic vowel marks and the stretching stroke
      .replace(/[أإآٱ]/g, 'ا').replace(/ى/g, 'ي').replace(/ة/g, 'ه')
      .replace(/[đĐ]/g, 'dj').replace(/ß/g, 'ss').toLowerCase();
    for(var j = 0; j < c.length; j++){ t += c[j]; map.push(i); }
  }
  map.push(s.length);
  return {t:t, map:map};
}

// Edit distance with swapped neighbors counted once, stopping early past max.
function dist(a, b, max){
  if(Math.abs(a.length - b.length) > max){ return max + 1; }
  var d = [], i, j;
  for(i = 0; i <= a.length; i++){ d[i] = [i]; }
  for(j = 0; j <= b.length; j++){ d[0][j] = j; }
  for(i = 1; i <= a.length; i++){
    var low = max + 1;
    for(j = 1; j <= b.length; j++){
      var c = a[i - 1] === b[j - 1] ? 0 : 1;
      d[i][j] = Math.min(d[i - 1][j] + 1, d[i][j - 1] + 1, d[i - 1][j - 1] + c);
      if(i > 1 && j > 1 && a[i - 1] === b[j - 2] && a[i - 2] === b[j - 1]){ d[i][j] = Math.min(d[i][j], d[i - 2][j - 2] + 1); }
      low = Math.min(low, d[i][j]);
    }
    if(low > max){ return max + 1; }
  }
  return d[a.length][b.length];
}

var WORD = /[\p{L}\p{N}]+/gu;
var cache = new Map();
function folded(s){
  var f = cache.get(s);
  if(!f){
    f = fold(s); f.words = [];
    var m; WORD.lastIndex = 0;
    while((m = WORD.exec(f.t))){ f.words.push([m.index, m[0]]); }
    if(cache.size > 5000){ cache.clear(); }
    cache.set(s, f);
  }
  return f;
}

// Every word of the query must be found: exactly (best at a word's start), else within one or two typos of a
// word's start. Score: higher is better.
function match(q, s){
  var qt = fold(q).t.match(WORD);
  if(!qt || !s){ return null; }
  var f = folded(s), score = 0, first = -1, firstLen = 0;
  for(var n = 0; n < qt.length; n++){
    var w = qt[n], at = f.t.indexOf(w), got = -1, len = w.length, sc = 0;
    if(at >= 0){
      got = at; sc = 2.5;
      for(var k = 0; k < f.words.length; k++){ if(f.words[k][1].indexOf(w) === 0){ got = f.words[k][0]; sc = 4; break; } }   // a word's start beats its middle
    } else {
      var max = w.length >= 7 ? 2 : w.length >= 4 ? 1 : 0, best = max + 1;
      if(max){
        for(var m = 0; m < f.words.length; m++){
          var word = f.words[m][1];
          var d = Math.min(dist(w, word.slice(0, w.length), max), dist(w, word, max));
          if(d < best){ best = d; got = f.words[m][0]; len = Math.min(word.length, Math.max(w.length, word.length)); if(!d){ break; } }
        }
      }
      if(best > max){ return null; }
      sc = 2 - best * 0.6;
    }
    score += sc;
    if(n === 0){ first = got; firstLen = len; }
  }
  var a = f.map[first], b = f.map[Math.min(f.map.length - 1, first + firstLen)];
  return {score:score - Math.min(1, first / 400), at:a, len:Math.max(1, b - a)};
}

function esc(s){ return String(s == null ? '' : s).replace(/[&<>"]/g, function(c){ return {'&':'&amp;', '<':'&lt;', '>':'&gt;', '"':'&quot;'}[c]; }); }
// A stretch of text around a match, the match marked.
function snippet(s, m, room){
  room = room || 60;
  var a = Math.max(0, m.at - room), b = Math.min(s.length, m.at + m.len + room);
  if(a > 0){ var sp = s.lastIndexOf(' ', m.at - room / 2); if(sp > a){ a = sp + 1; } }
  if(b < s.length){ var sp2 = s.indexOf(' ', m.at + m.len + room / 2); if(sp2 > 0 && sp2 < b){ b = sp2; } }
  return (a > 0 ? '… ' : '') + esc(s.slice(a, m.at)) + '<mark>' + esc(s.slice(m.at, m.at + m.len)) + '</mark>' + esc(s.slice(m.at + m.len, b)) + (b < s.length ? ' …' : '');
}

var css = document.createElement('style');
css.textContent = '.srch{position:relative;margin:0 0 8px}'
  + '.srch input{box-sizing:border-box;width:100%;font-size:16px;line-height:1.3;font-family:inherit;padding:7px 30px 7px 10px;border-radius:6px;border:1px solid rgba(255,255,255,.28);background:rgba(0,0,0,.35);color:inherit}'
  + '.srch input:focus{outline:2px solid #8fc1ff;outline-offset:0}'   // 16 px: iOS zooms the page on a smaller field
  + '.srch input::-webkit-search-cancel-button{filter:invert(1)}'
  + '.srch .srchn{position:absolute;inset-inline-end:10px;top:9px;font:12px sans-serif;opacity:.6;pointer-events:none}'
  + '.srchres{list-style:none;margin:4px 0 0;padding:0;max-height:min(55vh,460px);overflow:auto;border-radius:6px;background:rgba(14,16,20,.97);border:1px solid rgba(255,255,255,.18)}'
  + '.srchres:empty{display:none}'
  + '.srchres li{padding:7px 10px;cursor:pointer;border-bottom:1px solid rgba(255,255,255,.08);font-size:14px;line-height:1.35}'
  + '.srchres li:last-child{border-bottom:0}'
  + '.srchres li.on,.srchres li:hover{background:rgba(143,193,255,.18)}'
  + '.srchres .sk{display:inline-block;font:700 11px sans-serif;letter-spacing:.04em;text-transform:uppercase;color:#ffb000;margin-inline-end:6px}'
  + '.srchres .st{font-weight:600}'
  + '.srchres .ss{display:block;opacity:.8;font-size:13px;margin-top:2px}'
  + '.srchres mark,.srch-hit mark{background:#ffd400;color:#111;border-radius:2px;padding:0 1px}'
  + '.srchres .none{cursor:default;opacity:.7}';
document.head.appendChild(css);

// items(): [{kind, title, text, snippetOf: 'title'|'text', pick()}]. Titles count double.
function box(o){
  var wrap = document.createElement('div'), inp = document.createElement('input'), cnt = document.createElement('span'), ol = document.createElement('ol');
  wrap.className = 'srch' + (o.className ? ' ' + o.className : '');
  inp.type = 'search'; inp.placeholder = o.placeholder; inp.setAttribute('aria-label', o.placeholder); inp.autocomplete = 'off'; inp.spellcheck = false;
  inp.setAttribute('role', 'combobox'); inp.setAttribute('aria-expanded', 'false');
  cnt.className = 'srchn'; ol.className = 'srchres'; ol.setAttribute('role', 'listbox');
  wrap.appendChild(inp); wrap.appendChild(cnt); wrap.appendChild(ol);
  o.mount.appendChild(wrap);
  var hits = [], on = -1, t = null;
  function run(){
    var q = inp.value.trim();
    hits = [];
    if(q){
      o.items().forEach(function(it){
        var mt = match(q, it.title), mx = it.text ? match(q, it.text) : null;
        var sc = Math.max(mt ? mt.score * 2 : -1e9, mx ? mx.score : -1e9);
        if(sc > -1e9){ hits.push({it:it, mt:mt, mx:mx, sc:sc + (it.boost || 0)}); }
      });
      hits.sort(function(a, b){ return b.sc - a.sc; });
    }
    var all = hits.length; hits = hits.slice(0, o.max || 30); on = -1;
    ol.innerHTML = !q ? '' : !hits.length ? '<li class="none">' + esc(o.none) + '</li>' : hits.map(function(h, n){
      var it = h.it, title = h.mt ? snippet(it.title, h.mt, 200) : esc(it.title);
      var sub = h.mx && (!h.mt || it.snippetOf === 'text') ? snippet(it.text, h.mx) : it.sub ? esc(it.sub) : '';
      return '<li role="option" data-n="' + n + '"><span class="sk">' + esc(it.kind) + '</span><span class="st">' + title + '</span>' + (sub ? '<span class="ss">' + sub + '</span>' : '') + '</li>';
    }).join('');
    cnt.textContent = q && all ? String(all) : '';
    inp.setAttribute('aria-expanded', q ? 'true' : 'false');
  }
  function pick(n){ var h = hits[n]; if(!h){ return; } if(o.clearOnPick !== false){ inp.value = ''; run(); } inp.blur(); h.it.pick(h); }
  function mark(n){ var lis = ol.querySelectorAll('li[data-n]'); if(!lis.length){ return; } on = (n + lis.length) % lis.length; lis.forEach(function(li, k){ li.classList.toggle('on', k === on); }); lis[on].scrollIntoView({block:'nearest'}); }
  inp.addEventListener('input', function(){ clearTimeout(t); t = setTimeout(run, 60); });
  inp.addEventListener('keydown', function(ev){
    ev.stopPropagation();   // the app's own keys (arrows, space) stay out of the box
    if(ev.key === 'ArrowDown'){ ev.preventDefault(); mark(on + 1); }
    else if(ev.key === 'ArrowUp'){ ev.preventDefault(); mark(on - 1); }
    else if(ev.key === 'Enter'){ ev.preventDefault(); pick(on >= 0 ? on : 0); }
    else if(ev.key === 'Escape'){ inp.value = ''; run(); inp.blur(); }
  });
  inp.addEventListener('keyup', function(ev){ ev.stopPropagation(); });
  ol.addEventListener('click', function(ev){ var li = ev.target.closest('li[data-n]'); if(li){ pick(+li.dataset.n); } });
  return {input:inp, run:run, el:wrap};
}

// Filters the rows of a list as the reader types; section headings with no row left hide too.
function filter(o){
  var wrap = document.createElement('div'), inp = document.createElement('input'), cnt = document.createElement('span');
  wrap.className = 'srch'; inp.type = 'search'; inp.placeholder = o.placeholder; inp.setAttribute('aria-label', o.placeholder); inp.autocomplete = 'off'; inp.spellcheck = false;
  cnt.className = 'srchn';
  wrap.appendChild(inp); wrap.appendChild(cnt);
  o.list.parentNode.insertBefore(wrap, o.list);
  function apply(){
    var q = inp.value.trim(), shown = 0, rows = Array.prototype.slice.call(o.list.querySelectorAll(o.rows));
    rows.forEach(function(r){
      var tx = o.text(r), ok = !q || !!match(q, tx);
      r.hidden = !ok; if(ok){ shown++; }
    });
    if(o.heads){
      o.list.querySelectorAll(o.heads).forEach(function(h){
        var n = h.nextElementSibling, any = false;
        while(n && !n.matches(o.heads)){ if(!n.hidden){ any = true; break; } n = n.nextElementSibling; }
        h.hidden = !!q && !any;
      });
    }
    cnt.textContent = q ? String(shown) : '';
  }
  inp.addEventListener('input', apply);
  inp.addEventListener('keydown', function(ev){ ev.stopPropagation(); if(ev.key === 'Escape'){ inp.value = ''; apply(); inp.blur(); } });
  inp.addEventListener('keyup', function(ev){ ev.stopPropagation(); });
  return {input:inp, apply:apply, el:wrap};
}

window.SEARCH = {match:match, snippet:snippet, box:box, filter:filter, fold:fold};
})();
