(function(){
"use strict";
var $=function(i){return document.getElementById(i)},caja=$("test"),datos=$("datos");if(!caja||!datos)return;
var D=JSON.parse(datos.textContent),L="ABCD",CP="porarticulos.progreso",CF="porarticulos.fallos",CA="porarticulos.ajustes";
function leer(c){try{return JSON.parse(localStorage.getItem(c))||{}}catch(e){return {}}}
function guardar(c,o){try{localStorage.setItem(c,JSON.stringify(o))}catch(e){}}
function mide(){return !!(window.goatcounter&&window.goatcounter.count)}
function medir(n){try{if(mide())window.goatcounter.count({path:n,event:true})}catch(e){}}
function el(t,c,x){var e=document.createElement(t);if(c)e.className=c;if(x!=null)e.textContent=x;return e}
function boton(c,x,f){var b=el("button",c,x);b.type="button";b.onclick=f;return b}
function mezcla(a){a=a.slice();for(var i=a.length-1;i>0;i--){var j=Math.floor(Math.random()*(i+1)),t=a[i];a[i]=a[j];a[j]=t}return a}
// progreso: 1 acertada la última vez, -1 fallada o en blanco. Recoge los fallos guardados por la versión anterior.
var P=leer(CP);(function(){var f=leer(CF);for(var k in f)if(!P[k])P[k]=-1})();
var lista=[],pos=0,res=[],resta=0,clave=null;
var parte=$("parte"),num=$("num"),rst=$("resta"),panel=$("ajustes");
function filtro(){var v=parte?parte.value:"";if(v==="fallos")return D.p.filter(function(q){return P[q.id]===-1});return v?D.p.filter(function(q){return q.titulo===v}):D.p}
function cuantas(){return num?parseInt(num.value,10):(D.n||10)}
// primero las no vistas, después las falladas y al final las acertadas
function elige(b,n){var g=[[],[],[]];b.forEach(function(q){g[P[q.id]===undefined?0:P[q.id]<0?1:2].push(q)});return mezcla(mezcla(g[0]).concat(mezcla(g[1]),mezcla(g[2])).slice(0,n))}
function resumen(){var r=$("resumen");if(!r)return;var n=Math.min(cuantas(),filtro().length),v=parte?parte.value:"";
 r.textContent=n+(n===1?" pregunta":" preguntas")+(v==="fallos"?" que has fallado":v?" del "+parte.options[parte.selectedIndex].text.split(":")[0]:"")+". "+(rst.value==="0"?"Los errores no restan.":"Cada error resta "+rst.options[rst.selectedIndex].text.replace("Resta ","")+".")}
function empezar(xs){resta=rst?parseFloat(rst.value):0;lista=Array.isArray(xs)?mezcla(xs):elige(filtro(),cuantas());pos=0;res=[];clave=null;resumen();if(Array.isArray(xs)&&$("resumen"))$("resumen").textContent="Repaso de "+xs.length+(xs.length===1?" pregunta.":" preguntas.");
 if(!lista.length){caja.replaceChildren(el("p",null,"No tienes preguntas falladas guardadas en este navegador. Elige otra parte de la ley."));return}
 pinta()}
function arriba(){var y=caja.getBoundingClientRect().top;if(y<0||y>innerHeight*.6)caja.scrollIntoView({block:"start"})}
function tira(){var t=el("div","tira");t.setAttribute("aria-hidden","true");lista.forEach(function(q,i){t.append(el("i",i<res.length?(res[i]>0?"si":res[i]<0?"no":"bl"):i===pos?"ya":""))});return t}
function subraya(nodo,texto,cita){var a=texto.toLowerCase().indexOf(cita.toLowerCase());if(a<0){nodo.append(texto);return}
 nodo.append(texto.slice(0,a),el("mark",null,texto.slice(a,a+cita.length)),texto.slice(a+cita.length))}
var item=/^([a-zñ]\)|\d+\.º)/;
function articulo(q){var a=D.leyes[q.ley].arts[q.art],li=a.t.split("\n"),c=q.cita.toLowerCase(),k=0,d=el("div","articulo"),t=el("div","txt");
 li.forEach(function(x,i){if(!k&&x.toLowerCase().indexOf(c)>=0)k=i+1});k=Math.max(0,k-1);
 d.append(el("h3",null,"Artículo "+q.art+(a.r?". "+a.r:"")));
 if(item.test(li[k])){var j=k;while(j>0&&item.test(li[j]))j--;t.append(el("p",null,li[j]));if(k-j>1)t.append(el("p","corte","[…]"))}
 var p=el("p");subraya(p,li[k],q.cita);t.append(p);d.append(t);
 var pie=el("p","pie");
 if(li.length>t.querySelectorAll("p:not(.corte)").length){var b=boton("enlace","Ver el artículo completo",function(){t.replaceChildren();li.forEach(function(x,i){var p=el("p");if(i===k)subraya(p,x,q.cita);else p.textContent=x;t.append(p)});b.remove()});pie.append(b)}
 var e=el("a",null,"Abrir en el BOE");e.href="https://www.boe.es/buscar/act.php?id="+D.leyes[q.ley].id+"#"+(a.a||"a"+q.art);e.rel="noopener";pie.append(e);
 if(mide())pie.append(boton("enlace","Avisar de un error",function(){medir("error-"+q.id);this.replaceWith(el("span",null,"Aviso enviado. Revisaremos la pregunta."))}));
 d.append(pie);return d}
function pinta(){var q=lista[pos],hecho=false;caja.replaceChildren();
 var m=el("div","meta");m.append(el("span",null,"Pregunta "+(pos+1)+" de "+lista.length));if(Object.keys(D.leyes).length>1)m.append(el("span",null,D.leyes[q.ley].corto));
 var e=el("p","enun",q.q);e.tabIndex=-1;var izq=el("div","pregunta"),bs=[],ops=el("div","ops"),libro=el("div","libro"),hueco=el("p","hueco","Al responder, aquí verás el artículo con la frase que decide.");izq.append(m,e,ops);caja.append(tira(),libro);
 q.o.forEach(function(t,i){var b=boton("op",null,function(){responde(i)});b.append(el("b",null,L[i]),el("span",null,t));bs.push(b);ops.append(b)});
 var ac=el("div","acciones");ac.append(boton("enlace","Dejar en blanco",function(){responde(-1)}),el("span","teclas","Con el teclado: A, B, C o D para responder e Intro para seguir."));libro.append(izq,hueco,ac);
 clave=function(i){if(!hecho&&i<q.o.length)responde(i)};
 if(pos){e.focus({preventScroll:true});arriba()}
 function responde(i){if(hecho)return;hecho=true;clave=null;if(!res.length)medir("test-empezado");res.push(i<0?0:i===q.ok?1:-1);P[q.id]=i===q.ok?1:-1;guardar(CP,P);avance();
  bs.forEach(function(b,k){b.disabled=true;b.classList.add(k===q.ok?"si":k===i?"no":"resto")});caja.replaceChild(tira(),caja.firstChild);
  var x=el("div","solucion"),s=el("p","sentencia "+(i===q.ok?"si":"no"),i===q.ok?"Correcta":(i<0?"En blanco. ":"Incorrecta. ")+"La respuesta es la "+L[q.ok]);s.setAttribute("role","status");
  var ult=pos+1>=lista.length,b2=boton("boton",ult?"Ver resultado":"Siguiente pregunta",function(){pos++;ult?fin():pinta()});ac.replaceChildren(b2);
  x.append(s,articulo(q));hueco.replaceWith(x);b2.focus({preventScroll:true});
  var s0=x.getBoundingClientRect().top,f=Math.max(x.getBoundingClientRect().bottom,ac.getBoundingClientRect().bottom);if(f>innerHeight-16)scrollBy(0,Math.min(f-innerHeight+16,s0-16))}}
function fin(){medir("test-terminado");clave=null;var ok=res.filter(function(x){return x>0}).length,ko=res.filter(function(x){return x<0}).length,bl=res.length-ok-ko;
 var n=Math.max(0,(ok-ko*resta)/res.length*10).toFixed(2).replace(".",","),mal=lista.filter(function(q,i){return res[i]<=0});pos=-1;caja.replaceChildren();
 var h=el("p","nota",n);h.append(el("small",null," sobre 10"));h.tabIndex=-1;
 caja.append(tira(),h,el("p",null,ok+(ok===1?" acierto, ":" aciertos, ")+ko+(ko===1?" error y ":" errores y ")+bl+" en blanco. "+(resta?"Cada error resta "+(resta>0.3?"1/3":"1/4")+" de acierto.":"Los errores no restan.")));
 var ac=el("div","acciones");ac.append(boton("boton","Hacer otro test",function(){empezar()}));
 if(mal.length)ac.append(boton("boton sec",mal.length===1?"Repetir la no acertada":"Repetir las "+mal.length+" no acertadas",function(){empezar(mal)}));
 var c=boton("boton sec","Compartir",function(){var u=location.origin+location.pathname,t="He sacado un "+n+" en este test de normativa andaluza. ¿Cuánto sacas tú?";medir("compartir");
  if(navigator.share)navigator.share({title:document.title,text:t,url:u}).catch(function(){});
  else if(navigator.clipboard)navigator.clipboard.writeText(t+" "+u).then(function(){c.textContent="Copiado. Ya puedes pegarlo"},function(){c.textContent=u});else c.textContent=u});ac.append(c);caja.append(ac);
 if(mal.length){var r=el("div","repaso");r.append(el("h3",null,"Lo que tienes que repasar"));mal.forEach(function(q){var d=el("div","fallo"),p=el("p","ley");d.append(el("p","fq",q.q),el("p",null,q.o[q.ok]));p.append("Art. "+q.ref+": ",el("mark",null,q.cita));d.append(p);r.append(d)});caja.append(r)}
 var p=el("p","aviso","Estamos valorando un pase con la Ley 5/2023 y simulacros de examen. "),a=el("a",null,"Mira qué incluiría");a.href=(caja.dataset.raiz||"")+"pase/";p.append(a);caja.append(p);
 h.focus({preventScroll:true});arriba()}
function avance(){document.querySelectorAll("[data-ley],[data-titulo]").forEach(function(s){var k=s.dataset.ley,t=s.dataset.titulo,ps=D.p.filter(function(q){return k?q.ley===k:q.titulo===t}),n=ps.filter(function(q){return P[q.id]===1}).length;
  if(!ps.length)return;var v=ps.some(function(q){return P[q.id]});s.replaceChildren(el("span",null,v?n+" de "+ps.length+" acertadas":ps.length+" preguntas"));
  if(v){var b=el("span","barra"),i=el("i");i.style.width=100*n/ps.length+"%";b.append(i);s.append(b)}})}
document.addEventListener("keydown",function(ev){if(!clave||ev.ctrlKey||ev.metaKey||ev.altKey||/^(SELECT|INPUT|TEXTAREA)$/.test(ev.target.tagName))return;
 var r=caja.getBoundingClientRect();if(r.bottom<0||r.top>innerHeight)return;var i="abcd".indexOf(ev.key.toLowerCase());if(i<0)i="1234".indexOf(ev.key);if(i>=0&&ev.key.length===1){ev.preventDefault();clave(i)}});
if(num){var A=leer(CA);if(A.num)num.value=A.num;if(A.resta)rst.value=A.resta;if(!num.value)num.value="10";if(!rst.value)rst.value="0";
 [parte,num,rst].forEach(function(s){if(s)s.onchange=resumen});
 $("empezar").onclick=function(){guardar(CA,{num:num.value,resta:rst.value});panel.open=false;empezar();arriba()}}
avance();empezar();
})();
