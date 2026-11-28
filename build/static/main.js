(function(){
'use strict';
var $=function(s,r){return (r||document).querySelector(s)},$$=function(s,r){return Array.prototype.slice.call((r||document).querySelectorAll(s))};

/* мобільне меню */
var b=$('#b'),d=$('#d');
if(b&&d){
 var close=function(){b.classList.remove('on');d.classList.remove('on');b.setAttribute('aria-expanded','false')};
 b.addEventListener('click',function(){var on=b.classList.toggle('on');d.classList.toggle('on',on);b.setAttribute('aria-expanded',on?'true':'false')});
 $$('a',d).forEach(function(a){a.addEventListener('click',close)});
 document.addEventListener('keydown',function(e){if(e.key==='Escape')close()});
}

/* слайдшоу (не крутиться, якщо користувач вимкнув анімації) */
var S=$$('#sl .s'),D=$$('#sl .sd i');
if(S.length>1&&!(window.matchMedia&&matchMedia('(prefers-reduced-motion: reduce)').matches)){
 var n=0;
 setInterval(function(){
  if(document.hidden)return;
  S[n].classList.remove('on');D[n].classList.remove('on');
  n=(n+1)%S.length;
  S[n].classList.add('on');D[n].classList.add('on');
 },3500);
}

/* перемикач мов: закриття по кліку поза меню / Esc, збереження якоря (#prices тощо) */
var lg=$('#lang');
if(lg){
 document.addEventListener('click',function(e){if(!lg.contains(e.target))lg.removeAttribute('open')});
 document.addEventListener('keydown',function(e){if(e.key==='Escape')lg.removeAttribute('open')});
 $$('a',lg).forEach(function(a){a.addEventListener('click',function(){if(location.hash){a.href=a.getAttribute('href').split('#')[0]+location.hash}})});
}

/* вікно запису: без JS кнопки ведуть у Telegram */
var mod=$('#mod');
if(mod){
 var last=null;
 var open=function(e){e.preventDefault();last=document.activeElement;mod.classList.add('on');var f=$('a,button',mod.querySelector('.mbox'));var c=$('#mx');(c||f).focus()};
 var hide=function(){mod.classList.remove('on');if(last)last.focus()};
 $$('.book').forEach(function(a){a.addEventListener('click',open)});
 $('#mx').addEventListener('click',hide);
 mod.addEventListener('click',function(e){if(e.target===mod)hide()});
 document.addEventListener('keydown',function(e){if(e.key==='Escape'&&mod.classList.contains('on'))hide()});
}
})();
