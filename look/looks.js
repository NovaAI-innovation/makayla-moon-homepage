const house=document.body.dataset.look
const slimArrow=`<svg width="36" height="14" viewBox="0 0 36 14" fill="none" stroke="currentColor" aria-hidden="true"><path d="M1 7H34M27 1Q30 6 35 7Q30 8 27 13"/></svg>`
const insignia='<img class="insignia" width="72" height="72" alt="" src="@@MARK@@">'
function homeMark(){
 return '<a class="emblem" href="#home" aria-label="Makayla Moon home">'+insignia+'</a>'
}
$('#entry .crescent').outerHTML='<div class="stamp">'+insignia+'</div>'
function masthead(){
 const menu=`<button class="opener" data-menu aria-label="Open site menu" aria-haspopup="dialog" aria-controls="overview"><span></span><b>Menu</b></button>`
 const home=homeMark()
 const pages=`<div class="chapters"><a href="#gallery">Gallery</a><a href="#platforms">Online</a><a href="#services">Services</a><a href="#etiquette">Etiquette</a></div>`
 const silk=house==='Lyra'?`<img class="mastSilk mastSilkLeft" width="1020" height="164" src="@@SILK_LEFT@@" alt="" aria-hidden="true"><img class="mastSilk mastSilkRight" width="932" height="164" src="@@SILK_RIGHT@@" alt="" aria-hidden="true">`:''
 return `<header class="mast"><nav aria-label="Primary">${silk}${house==='Maison'?home+pages+menu:menu+home}</nav></header>`
}
function identity(){
 const city=`<p class="address smallType">${esc(content.copy.location)}</p>`
 const bio=`<p class="descriptor">${esc(content.copy.bio)}</p>`
 const title=`<h1>Makayla <em>Moon</em></h1>`
 let hero
 if(house==='Prive'){
  hero=`${city}${title}${bio}`
 }else if(house==='Maison'){
  hero=`${city}<h1>Makayla <em>Moon</em></h1>${bio}`
 }else{
  hero=`${city}${title}${bio}`
 }
 const socials=`<div class="social">${external('Instagram',icon('ig',17))}${external('Twitch',icon('twitch',16))}${external('X',icon('x',16))}</div>`
 const scroll=`<a href="#platforms" class="onward smallType" aria-label="Scroll to online platforms"><span></span>Scroll</a>`
 return `<div class="heroText compositions">${hero}</div><div class="baseline">${scroll}${socials}</div>`
}
