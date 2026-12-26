(function(){
"use strict";
var caja=document.getElementById("test");if(!caja)return;
var D=JSON.parse(document.getElementById("datos").textContent),L="ABCD";
var CL="porarticulos.fallos";
function leer(){try{return JSON.parse(localStorage.getItem(CL))||{}}catch(e){return {}}}
function guardar(o){try{localStorage.setItem(CL,JSON.stringify(o))}catch(e){}}
function medir(n){try{if(window.goatcounter&&window.goatcounter.count)window.goatcounter.count({path:n,event:true})}catch(e){}}
function el(t,c,x){var e=document.createElement(t);if(c)e.className=c;if(x!=null)e.textContent=x;return e}
function mezcla(a){a=a.slice();for(var i=a.length-1;i>0;i--){var j=Math.floor(Math.random()*(i+1)),t=a[i];a[i]=a[j];a[j]=t}return a}
var lista=[],pos=0,res=[],resta=0;
function filtro(){var s=document.getElementById("parte"),v=s?s.value:"";if(v==="fallos"){var f=leer();return D.p.filter(function(q){return f[q.id]})}return v?D.p.filter(function(q){return q.titulo===v}):D.p}
function empezar(){var n=document.getElementById("num"),r=document.getElementById("resta"),b=filtro();
 resta=r?parseFloat(r.value):0;lista=mezcla(b).slice(0,n?parseInt(n.value,10):(D.n||10));pos=0;res=[];
 if(!lista.length){caja.replaceChildren(el("p",null,"No tienes preguntas falladas guardadas en este navegador. Elige otra parte de la ley."));return}
 pinta()}
function marcaTexto(nodo,texto,cita){var a=texto.toLowerCase().indexOf(cita.toLowerCase());if(a<0){nodo.textContent=texto;return}
 nodo.append(texto.slice(0,a));var m=el("mark",null,texto.slice(a,a+cita.length));nodo.append(m,texto.slice(a+cita.length));return m}
function pinta(){var q=lista[pos];caja.replaceChildren();
 var m=el("div","meta");m.append(el("span",null,"Pregunta "+(pos+1)+" de "+lista.length),el("span",null,D.leyes[q.ley].corto));
 var e=el("p","enun",q.q);e.tabIndex=-1;caja.append(m,e);var bs=[];
 q.o.forEach(function(t,i){var b=el("button","op");b.type="button";b.append(el("b",null,L[i]),el("span",null,t));b.onclick=function(){responde(i)};bs.push(b);caja.append(b)});
 var ac=el("div","acciones"),bl=el("button","boton sec","Dejar en blanco");bl.type="button";bl.onclick=function(){responde(-1)};ac.append(bl);caja.append(ac);
 if(pos)e.focus();
 function responde(i){if(!res.length)medir("test-empezado");res.push(i<0?0:i===q.ok?1:-1);var f=leer();if(i===q.ok)delete f[q.id];else f[q.id]=1;guardar(f);
  bs.forEach(function(b,k){b.disabled=true;if(k===q.ok)b.classList.add("si");else if(k===i)b.classList.add("no")});ac.remove();
  var s=el("p","sentencia "+(i===q.ok?"si":"no"),i===q.ok?"Correcta.":(i<0?"En blanco. ":"Incorrecta. ")+"La respuesta es la "+L[q.ok]+".");s.setAttribute("role","status");caja.append(s);
  var a=D.leyes[q.ley].arts[q.art],d=el("div","articulo");d.append(el("h3",null,"Artículo "+q.art+(a.r?". "+a.r:"")));var t=el("div","txt");t.tabIndex=0;t.setAttribute("aria-label","Texto del artículo "+q.art);var mk=marcaTexto(t,a.t,q.cita);d.append(t);
  var p=el("p"),k=el("a",null,"Ver el artículo en el BOE");k.href="https://www.boe.es/buscar/act.php?id="+D.leyes[q.ley].id+"#a"+q.art;k.rel="noopener";p.append(k);d.append(p);caja.append(d);
  if(mk)t.scrollTop=Math.max(0,mk.offsetTop-t.offsetTop-40);
  var ac2=el("div","acciones"),b2=el("button","boton",pos+1<lista.length?"Siguiente pregunta":"Ver resultado");b2.type="button";b2.onclick=function(){pos++;pos<lista.length?pinta():fin()};ac2.append(b2);caja.append(ac2);b2.focus({preventScroll:true})}}
function fin(){medir("test-terminado");var ok=res.filter(function(x){return x>0}).length,ko=res.filter(function(x){return x<0}).length,bl=res.length-ok-ko;
 var n=Math.max(0,(ok-ko*resta)/res.length*10);caja.replaceChildren();
 var h=el("p","nota",n.toFixed(2).replace(".",",")+" / 10");h.tabIndex=-1;caja.append(h,el("p",null,ok+" correctas, "+ko+" incorrectas y "+bl+" en blanco."+(resta?" Cada error resta "+(resta>0.3?"1/3":"1/4")+" de acierto.":" Los errores no restan.")));
 var ac=el("div","acciones"),b=el("button","boton","Hacer otro test");b.type="button";b.onclick=empezar;ac.append(b);
 if(document.getElementById("parte")&&ko+bl){var c=el("button","boton sec","Repasar mis fallos");c.type="button";c.onclick=function(){document.getElementById("parte").value="fallos";empezar()};ac.append(c)}
 caja.append(ac);h.focus()}
var b=document.getElementById("empezar");if(b)b.onclick=empezar;
empezar();
})();
