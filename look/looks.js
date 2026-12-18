const insignia=document.querySelector('#entry .insignia').outerHTML
function homeMark(){
 return '<a class="emblem" href="#home" aria-label="Makayla Moon home">'+insignia+'</a>'
}
function masthead(){
 const menu=`<button class="opener" data-menu aria-label="Open site menu" aria-haspopup="dialog" aria-controls="overview"><span></span><b>Menu</b></button>`
 const silk=`<img class="mastSilk mastSilkLeft" width="1020" height="164" src="@@SILK_LEFT@@" alt="" aria-hidden="true"><img class="mastSilk mastSilkRight" width="932" height="164" src="@@SILK_RIGHT@@" alt="" aria-hidden="true">`
 return `<header class="mast"><nav aria-label="Primary">${silk}${menu}${homeMark()}</nav></header>`
}
function identity(){
 const city=`<p class="address smallType">${esc(content.copy.location)}</p>`
 const bio=`<p class="descriptor">${esc(content.copy.bio)}</p>`
 const title=`<h1>Makayla <em>Moon</em></h1>`
 const socials=`<div class="social">${external('Instagram',icon('ig',17))}${external('Twitch',icon('twitch',16))}${external('X',icon('x',16))}</div>`
 const scroll=`<a href="#platforms" class="onward smallType" aria-label="Scroll to online platforms"><span></span>Scroll</a>`
 // Opt-in comparison only. No tracking or assignment on the default page.
 const routes=new URLSearchParams(location.search).get('rates')==='1'
   ?'<div class="routes"><a href="#platforms">Online platforms</a><a href="#services">Services &amp; rates</a></div>'
   :scroll
 return `<div class="heroText compositions">${city}${title}${bio}</div><div class="baseline">${routes}${socials}</div>`
}
