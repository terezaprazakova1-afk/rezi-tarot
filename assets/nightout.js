/* Rezi Tarot · The Night Out: mobile menu toggle (same behaviour as the homepage) */
(function(){
  var b=document.getElementById('n-burger'),m=document.getElementById('n-menu');
  if(!b||!m)return;
  var openL=b.getAttribute('data-open')||b.getAttribute('aria-label'),closeL=b.getAttribute('data-close')||openL;
  function set(open){m.hidden=!open;b.setAttribute('aria-expanded',open?'true':'false');b.setAttribute('aria-label',open?closeL:openL);}
  b.addEventListener('click',function(){set(m.hidden);});
  m.querySelectorAll('a').forEach(function(a){a.addEventListener('click',function(){set(false);});});
  document.addEventListener('keydown',function(e){if(e.key==='Escape'&&!m.hidden){set(false);b.focus();}});
})();
