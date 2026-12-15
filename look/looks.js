const house=document.body.dataset.look
const slimArrow=`<svg width="36" height="14" viewBox="0 0 36 14" fill="none" stroke="currentColor" aria-hidden="true"><path d="M1 7H34M27 1Q30 6 35 7Q30 8 27 13"/></svg>`
const envelope=`<svg width="21" height="16" viewBox="0 0 22 16" fill="none" stroke="currentColor" aria-hidden="true"><path d="M1 1H21V15H1ZM1 1L11 9L21 1"/></svg>`
const insignia='<img class="insignia" width="72" height="72" alt="" src="@@MARK@@">'
function homeMark(){
 return '<a class="emblem" href="#home" aria-label="Makayla Moon home">'+insignia+'</a>'
}
$('#entry .crescent').outerHTML='<div class="stamp">'+insignia+'</div>'
function masthead(){
 const menu=`<button class="opener" data-menu aria-label="Open site menu"><span></span><b>Menu</b></button>`
 const home=homeMark()
 const booking=`<a class="request" href="#booking" aria-label="${house==='Signature'?'Write to me':house==='Maison'?'Inquiries':'Private inquiry'}">${house==='Signature'?envelope+' <span>Write to me</span>':house==='Maison'?'Inquiries '+icon('up',15):'Private inquiry'}</a>`
 const pages=`<div class="chapters"><a href="#gallery">Gallery</a><a href="#platforms">Online</a><a href="#services">Services</a><a href="#etiquette">Etiquette</a></div>`
 return `<header class="mast"><nav aria-label="Primary">${house==='Maison'?home+pages+menu+booking:menu+home+booking}</nav></header>`
}
function identity(){
 const city=`<p class="address smallType">${esc(content.copy.location)}</p>`
 const gallery=`<a class="browse" href="#gallery">View gallery ${icon('up',14)}</a>`
 const tour=`<button class="invitation" data-menu>Explore my world ${slimArrow}</button>`
 const bio=`<p class="descriptor">${esc(content.copy.bio)}</p>`
 const title=`<h1>Makayla <em>Moon</em></h1>`
 let hero
 if(house==='Prive'){
  hero=`${city}${title}${bio}<div class="choices">${tour}${gallery}</div>`
 }else if(house==='Maison'){
  hero=`${city}<h1>Makayla <em>Moon</em></h1>${bio}<div class="choices">${tour}</div>`
 }else{
  hero=`${city}${title}${bio}<div class="choices"><a href="#gallery" class="invitation">View my gallery ${slimArrow}</a><button data-menu class="browse">Explore ${icon('up',14)}</button></div>`
 }
 const socials=`<div class="social">${external('Instagram',icon('ig',17))}${external('Twitch',icon('twitch',16))}${external('X',icon('x',16))}</div>`
 const scroll=`<a href="#platforms" class="onward smallType" aria-label="Scroll to online platforms"><span></span>Scroll</a>`
 const detail=house==='Prive'?`<a class="directoryLink smallType" href="#platforms">Online ${icon('up',14)}</a>`:house==='Maison'?`<button class="directoryLink smallType" data-menu>${icon('menu',20)} Menu</button>`:`<a class="directoryLink" href="#services">Services ${icon('up',14)}</a>`
 return `<div class="heroText compositions">${hero}</div><div class="baseline">${detail}${scroll}${socials}</div>`
}
