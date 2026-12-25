/* Province-city-district cascade. Data: assets/regions-cn.json (MIT, mumuy/data_location), self-hosted, lazy-loaded. */
(function(){
var root=document.querySelector('[data-region-picker]');if(!root)return;
var prov=root.querySelector('[name=province]'),city=root.querySelector('[name=city]'),dist=root.querySelector('[name=district]');
var lang=root.getAttribute('data-lang')||'zh';
var ph={zh:['请选择省份','请选择城市','请选择区县','无下辖区县'],en:['Select province','Select city','Select district','No district']}[lang];
var data=null,loading=false;
function fill(sel,items,placeholder){sel.innerHTML='';var o=document.createElement('option');o.value='';o.textContent=placeholder;sel.appendChild(o);items.forEach(function(n){var op=document.createElement('option');op.value=n;op.textContent=n;sel.appendChild(op);});sel.disabled=items.length===0;}
function resetCity(){fill(city,[],ph[1]);fill(dist,[],ph[2]);}
function load(){if(data||loading)return;loading=true;fetch(root.getAttribute('data-src')).then(function(r){return r.json();}).then(function(j){data=j.data;fill(prov,data.map(function(p){return p[0];}),ph[0]);}).catch(function(){loading=false;});}
prov.addEventListener('change',function(){resetCity();if(!data||!prov.value)return;var p=data.filter(function(x){return x[0]===prov.value;})[0];if(p)fill(city,p[1].map(function(c){return c[0];}),ph[1]);});
city.addEventListener('change',function(){fill(dist,[],ph[2]);if(!data||!prov.value||!city.value)return;var p=data.filter(function(x){return x[0]===prov.value;})[0];if(!p)return;var c=p[1].filter(function(x){return x[0]===city.value;})[0];if(!c)return;if(c[1].length){fill(dist,c[1],ph[2]);}else{fill(dist,[ph[3]],ph[3]);dist.value=ph[3];}});
[prov,city,dist].forEach(function(s){s.addEventListener('focus',load);s.addEventListener('pointerdown',load);});
if('IntersectionObserver' in window){var io=new IntersectionObserver(function(es){es.forEach(function(e){if(e.isIntersecting){load();io.disconnect();}});},{rootMargin:'240px'});io.observe(root);} 
})();
