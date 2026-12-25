/* Province-city-district cascade + official-site cards.
   Region data: assets/regions-cn.json (MIT, mumuy/data_location), self-hosted, lazy-loaded.
   Official cards: after a province is chosen, e-tax / digital-invoice cards point to that
   province's e-tax bureau (etax.<province>.chinatax.gov.cn); social-insurance & housing-fund
   card points to the provincial government-service portal; customs single window and
   natural-person IIT are national portals. Bank statements have no government portal and
   keep linking to the bookkeeping page; WeChat keeps linking to talk-to-expert. */
(function(){
var ETAX={"北京市":"beijing","天津市":"tianjin","河北省":"hebei","山西省":"shanxi","内蒙古自治区":"neimenggu","辽宁省":"liaoning","吉林省":"jilin","黑龙江省":"heilongjiang","上海市":"shanghai","江苏省":"jiangsu","浙江省":"zhejiang","安徽省":"anhui","福建省":"fujian","江西省":"jiangxi","山东省":"shandong","河南省":"henan","湖北省":"hubei","湖南省":"hunan","广东省":"guangdong","广西壮族自治区":"guangxi","海南省":"hainan","重庆市":"chongqing","四川省":"sichuan","贵州省":"guizhou","云南省":"yunnan","西藏自治区":"xizang","陕西省":"shaanxi","甘肃省":"gansu","青海省":"qinghai","宁夏回族自治区":"ningxia","新疆维吾尔自治区":"xinjiang"};
var ZWFW={"北京市":"https://banshi.beijing.gov.cn/","天津市":"https://zwfw.tj.gov.cn/","河北省":"https://www.hbzwfw.gov.cn/","山西省":"https://www.sxzwfw.gov.cn/","内蒙古自治区":"https://zwfw.nmg.gov.cn/","辽宁省":"https://www.lnzwfw.gov.cn/","吉林省":"https://zwfw.jl.gov.cn/","黑龙江省":"https://www.zwfw.hlj.gov.cn/","上海市":"https://zwdt.sh.gov.cn/","江苏省":"https://www.jszwfw.gov.cn/","浙江省":"https://www.zjzwfw.gov.cn/","安徽省":"https://www.ahzwfw.gov.cn/","福建省":"https://zwfw.fujian.gov.cn/","江西省":"https://www.jxzwfww.gov.cn/","山东省":"https://www.sdzwfw.gov.cn/","河南省":"https://www.hnzwfw.gov.cn/","湖北省":"https://zwfw.hubei.gov.cn/","湖南省":"https://zwfw-new.hunan.gov.cn/","广东省":"https://www.gdzwfw.gov.cn/","广西壮族自治区":"https://zwfw.gxzf.gov.cn/","海南省":"https://wssp.hainan.gov.cn/","重庆市":"https://zwfw.cq.gov.cn/","四川省":"https://www.sczwfw.gov.cn/","贵州省":"https://zwfw.guizhou.gov.cn/","云南省":"https://zwfw.yn.gov.cn/","西藏自治区":"https://www.xzzwfw.gov.cn/","陕西省":"https://zwfw.shaanxi.gov.cn/","甘肃省":"https://zwfw.gansu.gov.cn/","青海省":"https://www.qhzwfw.gov.cn/","宁夏回族自治区":"https://zwfw.nx.gov.cn/","新疆维吾尔自治区":"https://zwfw.xinjiang.gov.cn/"};
document.querySelectorAll('[data-region-picker]').forEach(function(root){
var prov=root.querySelector('[name=province]'),city=root.querySelector('[name=city]'),dist=root.querySelector('[name=district]');
if(!prov||!city||!dist)return;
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
/* official cards in the same section */
var sec=root.closest('section')||document;
var cards=sec.querySelectorAll('[data-official]');
if(!cards.length)return;
var status=sec.querySelector('[data-official-status]');
function update(){
 var p=prov.value,slug=ETAX[p];
 cards.forEach(function(a){
  var kind=a.getAttribute('data-official'),url=null;
  if(!p){a.removeAttribute('target');a.removeAttribute('rel');return;}
  if(kind==='etax'||kind==='invoice')url='https://etax.'+slug+'.chinatax.gov.cn/';
  else if(kind==='social')url=ZWFW[p]||'https://gjzwfw.www.gov.cn/';
  else if(kind==='customs')url='https://www.singlewindow.cn/';
  else if(kind==='iit')url='https://etax.chinatax.gov.cn/';
  if(url){a.href=url;a.target='_blank';a.rel='noopener';}
 });
 if(status){
  var place=[p,city.value,dist.value].filter(Boolean).join(' ');
  status.textContent=p?(lang==='en'?('Official links set for '+place+'. E-tax and digital invoices go to the provincial e-tax bureau; social insurance & housing fund to the provincial government-service portal; customs single window and IIT withholding are national portals. Bank statements have no government portal.')
    :('已按'+place+'设置官方链接：电子税务局、数电票为当地电子税务局，社保公积金为当地政务服务网，海关单一窗口、个税扣缴为全国统一入口。银行流水无政府官网。'))
   :(lang==='en'?'Select a region first; the cards will then link to the local official sites.':'先选择地区，卡片将链接当地官网。');
 }
}
[prov,city,dist].forEach(function(s){s.addEventListener('change',update);});
cards.forEach(function(a){a.addEventListener('click',function(e){
 if(a.getAttribute('data-official')==='bank'||a.getAttribute('data-official')==='wechat')return;
 if(!prov.value){e.preventDefault();load();prov.focus();if(status)status.textContent=(lang==='en'?'Please select a province first.':'请先选择省份。');}
});});
update();
});
})();
