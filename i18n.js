// Language: English (default) or Serbian in Latin script.
// The choice comes from ?lang=sr or ?lang=en, else the last one picked, and is kept in localStorage.
// L('English text') gives the Serbian from i18n-sr.js when Serbian is on; text not in it stays English.
// {name} in a string is filled from the second argument: L('{n} km away', {n:38}).
// Switching language reloads the page, so the map, labels and chart are all built in the new one.
(function(){
'use strict';
var KEY = 'baric-lang';
var q = new URLSearchParams(location.search).get('lang');
var stored = null;
try { stored = localStorage.getItem(KEY); } catch(e){}
var lang = q === 'sr' || q === 'en' ? q : stored === 'sr' ? 'sr' : 'en';
try { localStorage.setItem(KEY, lang); } catch(e){}
window.LANG = lang;
window.L = function(s, vars){
  var t = lang === 'sr' && window.SR && Object.prototype.hasOwnProperty.call(window.SR, s) ? window.SR[s] : s;
  return vars ? t.replace(/\{(\w+)\}/g, function(m, k){ return vars[k] != null ? vars[k] : m; }) : t;
};
// Numbers and dates the local way: 1,772 / 1.772; 12 December 2026 / 12. decembar 2026.
window.LOCALE = lang === 'sr' ? 'sr-Latn-RS' : 'en-US';
window.setLang = function(to){
  try { localStorage.setItem(KEY, to); } catch(e){}
  var u = new URL(location.href);
  u.searchParams.set('lang', to);
  location.href = u.toString();
};
// The page's fixed text: an element with data-l has its whole inner HTML looked up; any other text,
// and titles, aria-labels and alt text, are looked up as they stand.
window.translatePage = function(root){
  if(lang !== 'sr'){ return; }
  root = root || document.body;
  document.documentElement.lang = 'sr-Latn';
  root.querySelectorAll('[data-l]').forEach(function(el){ el.innerHTML = L(el.innerHTML.trim()); });
  root.querySelectorAll('[title],[aria-label],[alt]').forEach(function(el){
    ['title', 'aria-label', 'alt'].forEach(function(a){ var v = el.getAttribute(a); if(v){ el.setAttribute(a, L(v)); } });
  });
  var w = document.createTreeWalker(root, NodeFilter.SHOW_TEXT), n, todo = [];
  while((n = w.nextNode())){ if(!n.parentElement.closest('[data-l],script,style')){ todo.push(n); } }
  todo.forEach(function(t){
    var s = t.nodeValue.trim();
    if(s && window.SR && Object.prototype.hasOwnProperty.call(window.SR, s)){ t.nodeValue = t.nodeValue.replace(s, window.SR[s]); }
  });
};
})();
