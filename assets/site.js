
(function () {
  var links = document.getElementById('navLinks');
  var burger = document.getElementById('burger');
  if (burger && links) {
    burger.addEventListener('click', function () {
      links.classList.toggle('open');
      var en = document.documentElement.lang === 'en';
      burger.textContent = links.classList.contains('open') ? (en ? 'Close' : '关闭') : (en ? 'Menu' : '菜单');
    });
  }
  // 移动端：先展开「服务」子菜单再进页面
  var narrow = window.matchMedia('(max-width:960px)');
  document.querySelectorAll('.navlinks .drop > a').forEach(function (a) {
    a.addEventListener('click', function (e) {
      var drop = a.parentElement;
      if (narrow.matches && !drop.classList.contains('open')) {
        e.preventDefault();
        drop.classList.add('open');
      }
    });
  });
  document.querySelectorAll('#navLinks a').forEach(function (a) {
    a.addEventListener('click', function () {
      if (links && !narrow.matches) links.classList.remove('open');
    });
  });
  // FAQ 手风琴
  document.addEventListener('click', function (e) {
    var q = e.target.closest && e.target.closest('.faq-q');
    if (!q) return;
    var item = q.parentElement, wasOpen = item.classList.contains('open');
    document.querySelectorAll('.faq-item').forEach(function (i) { i.classList.remove('open'); });
    if (!wasOpen) item.classList.add('open');
  });
  // 服务页左侧阶段导航跟随
  var idx = document.getElementById('svIndex');
  if (idx) {
    var stages = [].slice.call(document.querySelectorAll('#svList .stage'));
    var marks = [].slice.call(idx.querySelectorAll('a'));
    var tick = function () {
      var cur = stages.length ? stages[0].id : '';
      stages.forEach(function (st) { if (st.getBoundingClientRect().top <= 160) cur = st.id; });
      marks.forEach(function (a) { a.classList.toggle('on', a.getAttribute('href') === '#' + cur); });
    };
    window.addEventListener('scroll', tick, { passive: true });
    tick();
  }
})();

// pilot mega menu tabs
document.querySelectorAll('.mega-panel').forEach(function(panel){
  var tabs=panel.querySelectorAll('.mega-tab'), panes=panel.querySelectorAll('.mega-pane');
  tabs.forEach(function(tab){
    var act=function(){
      tabs.forEach(function(t){t.classList.toggle('on',t===tab)});
      panes.forEach(function(p){p.classList.toggle('on',p.dataset.pane===tab.dataset.mega)});
    };
    tab.addEventListener('mouseenter',act);
    tab.addEventListener('click',act);
    tab.addEventListener('focus',act);
  });
});

// pilot pricing tabs
document.querySelectorAll('.price-tabs').forEach(function(bar){
  var tabs=bar.querySelectorAll('.price-tab');
  tabs.forEach(function(tab){
    tab.addEventListener('click',function(){
      tabs.forEach(function(t){t.classList.toggle('on',t===tab)});
      document.querySelectorAll('.price-pane').forEach(function(p){
        p.classList.toggle('on',p.dataset.ppane===tab.dataset.ptab)});
    });
  });
});

/* pr2 pricing toggle + slider */
document.querySelectorAll('.pr2-switch').forEach(function(sw){
  sw.addEventListener('click',function(){
    var year=sw.classList.toggle('year');
    var box=sw.closest('.pr2-toggle');
    box.querySelectorAll('[data-cycle]').forEach(function(s){
      s.classList.toggle('on',(s.dataset.cycle==='y')===year)});
    var note=document.querySelector('.pr2-cycle-note');
    if(note){var en=document.documentElement.lang.indexOf('en')===0;
      note.textContent=year?(en?'Yearly engagement, monthly brief, annual reconciliation included.':'按年签约，按月交付简报，含汇算清缴。')
        :(en?'Monthly engagement, monthly brief.':'按月签约，按月交付简报。');}
  });
});
document.querySelectorAll('.pr2-range').forEach(function(r){
  r.addEventListener('input',function(){
    var out=r.closest('.pr2-slider').querySelector('.pr2-slider-out');
    if(out)out.textContent=r.value+' '+r.dataset.unit;
  });
});

/* ===== ZIWU 财务分析AI 浮窗（本地规则答复，无后端） ===== */
(function(){
  var en=document.documentElement.lang.indexOf('en')===0;
  var T=en?{
    btn:'Online chat',title:'ZIWU 财务分析AI',sub:'Bookkeeping · Tax · Refunds',
    hello:'Hello, this is ZIWU 财务分析AI. Ask about bookkeeping, tax filing, export refunds or fees.',
    quick:['Why is revenue up but cash flow down?','What would two more hires cost?','Which expenses grow faster than revenue?'],
    ph:'Ask a question',note:'Automated replies. For complex questions, scan the WeChat QR or call +86 176 2530 9818.',
    contact:'Phone / WeChat: +86 176 2530 9818. Email: service@ziwugroup.com.',
    qrPrompt:'Scan to add us on WeChat. Please note your company name and enquiry. On mobile, long-press the QR code to recognise it.',
    qrAlt:'Meridian Corporate Services WeChat QR code',
    rules:[
      [['revenue','cash flow','cash'], 'Revenue up with cash down usually means receivables or inventory grew faster than collections. Our monthly brief lists receivables, inventory and refund progress. Send your figures on WeChat for a closer look.'],
      [['hire','hiring','staff','employee','headcount'], 'Two more hires: salary plus social insurance, housing fund and individual income tax withholding, itemised monthly and yearly. Share the salary levels on WeChat and we will work it out.'],
      [['expense','expenses','grow','faster'], 'We compare each expense line with revenue growth in the monthly brief, and flag lines growing faster than revenue.'],
      [['bookkeeping','books','accounting'], 'Bookkeeping: monthly closing, subject classification and statements (income statement, balance sheet, cash flow). Documents list at the start of each month; filing within the statutory period.'],
      [['refund','export tax'], 'Export tax refunds: documents checked against customs declarations and input invoices, filed once complete and before the April deadline of the following year; enquiry letters handled with you.'],
      [['annual','reconciliation','settlement'], 'Annual corporate income tax reconciliation is due by 31 May; the business annual report by 30 June. We prepare the working papers and file within the period.'],
      [['fee','fees','price','pricing','cost','charge'], 'Fees depend on taxpayer type, document volume, customs declarations and number of entities. See the Pricing page, or call us for a quote.'],
      [['company','register','registration','set up','incorporat'], 'Company formation: name check, registration, seals, bank account, tax registration, customs and foreign-exchange filings.'],
      [['legal','contract','trademark','patent'], 'Legal and IP: contract review, receivables, employment compliance, trademarks and patents, handled with partner law and patent firms.'],
      [['contact','phone','wechat','email','address','where'], 'Suzhou Industrial Park, 11 Yangfu Rd, W02 Building 9F Rm 901-133. Phone / WeChat +86 176 2530 9818, email service@ziwugroup.com.']
    ],
    fallback:'Noted. This is an automated reply and cannot cover every case. Please scan the WeChat QR or call us and we will answer directly.'
  }:{
    btn:'在线咨询',title:'ZIWU 财务分析AI',sub:'代理记账 · 纳税申报 · 出口退税',
    hello:'您好，这里是ZIWU 财务分析AI。代理记账、纳税申报、出口退税、收费方式，都可以直接问。',
    quick:['为什么销售额上升，现金流却下降？','再招两个人，成本多少？','哪些支出增长快于收入？'],
    ph:'请输入咨询问题',note:'自动答复，复杂问题请扫码咨询。电话 / 微信 +86 176 2530 9818',
    contact:'电话 / 微信：+86 176 2530 9818。邮箱：service@ziwugroup.com。',
    qrPrompt:'扫码加微信，注明公司名称与咨询事项。手机端长按二维码识别。',
    qrAlt:'子午企业服务微信二维码',
    rules:[
      [['销售额','现金流','现金'], '销售额上升、现金减少，常见原因是应收账款和存货增长快于回款。月度简报会列明应收、存货与退税进度。把近三个月数据发微信，可逐项核对。'],
      [['招人','招两','员工','人员','社保'], '新增人员成本包括工资、社保、公积金与个税扣缴，月度和年度金额分别列明。把拟定工资发微信，即可测算。'],
      [['支出','费用','增长'], '月度简报把每项费用与收入增速对照，增长快于收入的项目单独列明。'],
      [['代理记账','记账','账目','报表'], '代理记账：月结、科目分类、月度报表（利润表、资产负债表、现金流量表）。每月初发送资料清单，按申报期提交申报。'],
      [['出口退税','退税'], '出口退税：报关单、进项发票、收汇凭证核对，单证齐备后申报，次年4月申报期截止前完成；函调事项配合应对。'],
      [['汇算清缴','年报','年度'], '企业所得税汇算清缴次年5月31日前，工商年报6月30日前。底稿准备与申报在期限内完成。'],
      [['收费','费用多少','价格','多少钱'], '收费按纳税人类型、票据量、报关单量和主体数量核定。收费方式页列明计价依据，具体金额电话或微信确认。'],
      [['注册公司','公司设立','开户','营业执照'], '公司设立：核名、工商注册与印章、银行开户、税务信息确认、海关与外汇备案。'],
      [['法律','合同','商标','专利','知识产权'], '法律与知识产权：合同审查、应收账款、用工合规、商标与专利，由合作律所、专利代理机构办理。'],
      [['联系','电话','微信','邮箱','地址','在哪'], '地址：苏州工业园区扬富路11号W02幢9楼901-133室。电话 / 微信 +86 176 2530 9818，邮箱 service@ziwugroup.com。'],
      [['申报','纳税','增值税','个税'], '纳税申报：增值税一般纳税人每月15日前、小规模纳税人按季季后15日前；企业所得税季预缴、个税扣缴按期申报，申报期前提醒缺件。']
    ],
    fallback:'已收到。自动答复覆盖有限，复杂问题请扫码加微信或直接来电，我们当面答复。'
  };
  var btn=document.createElement('button');
  btn.className='zwai-btn';btn.type='button';
  btn.setAttribute('aria-label',T.btn);
  btn.innerHTML='<span class="zwai-spark" aria-hidden="true">✦</span>'+T.btn;
  var panel=document.createElement('div');
  panel.className='zwai-panel';panel.setAttribute('role','dialog');panel.setAttribute('aria-label',T.title);
  panel.innerHTML='<div class="zwai-head"><span class="zwai-spark" aria-hidden="true">✦</span><b>'+T.title+'</b><small>'+T.sub+'</small>'
    +'<button class="zwai-close" type="button" aria-label="Close">×</button></div>'
    +'<div class="zwai-msgs"></div><div class="zwai-quick"></div>'
    +'<form class="zwai-form"><input type="text" autocomplete="off" placeholder="'+T.ph+'"><button type="submit" aria-label="Send">↑</button></form>'
    +'<div class="zwai-note">'+T.note+'</div>';
  document.body.appendChild(btn);document.body.appendChild(panel);
  var msgs=panel.querySelector('.zwai-msgs'),quick=panel.querySelector('.zwai-quick'),
      form=panel.querySelector('.zwai-form'),input=panel.querySelector('input');
  function add(text,cls){var d=document.createElement('div');d.className='zwai-msg '+cls;d.textContent=text;msgs.appendChild(d);msgs.scrollTop=msgs.scrollHeight;}
  var qrShown=false;
  function addQr(){
    if(qrShown)return;
    var src=document.querySelector('#wxqr img');
    if(!src||!src.getAttribute('src'))return;
    qrShown=true;
    var d=document.createElement('div');
    d.className='zwai-msg a zwai-qr';
    d.style.textAlign='center';
    var img=document.createElement('img');
    img.src=src.getAttribute('src');img.alt=T.qrAlt;
    img.width=160;img.height=160;
    img.style.cssText='display:block;width:160px;height:160px;max-width:100%;margin:2px auto 8px;border-radius:8px';
    var cap=document.createElement('div');
    cap.textContent=T.qrPrompt;
    cap.style.cssText='font-size:13px;line-height:1.6';
    d.appendChild(img);d.appendChild(cap);
    msgs.appendChild(d);msgs.scrollTop=msgs.scrollHeight;
  }
  function answer(q){
    var s=q.toLowerCase(),hit=null;
    for(var i=0;i<T.rules.length;i++){var keys=T.rules[i][0];
      for(var j=0;j<keys.length;j++){if(s.indexOf(keys[j])>=0){hit=T.rules[i][1];break;}}
      if(hit)break;}
    add((hit||T.fallback)+'\n'+T.contact,'a');
    addQr();
  }
  function ask(q){if(!q)return;add(q,'q');quick.style.display='none';setTimeout(function(){answer(q);},350);}
  add(T.hello,'a');
  T.quick.forEach(function(q){var b=document.createElement('button');b.type='button';b.textContent=q;
    b.addEventListener('click',function(){ask(q);});quick.appendChild(b);});
  btn.addEventListener('click',function(){panel.classList.toggle('open');if(panel.classList.contains('open'))input.focus();});
  panel.querySelector('.zwai-close').addEventListener('click',function(){panel.classList.remove('open');});
  form.addEventListener('submit',function(e){e.preventDefault();var q=input.value.trim();input.value='';ask(q);});
})();

// 电话号码点击：手机直接拨号；电脑、iPad/平板弹微信二维码（居中弹窗，请扫码咨询，可关闭）
function zwIsPhone() {
  var ua = navigator.userAgent || '';
  // iPad（含 iPadOS 桌面 UA）与安卓平板：扫码，不按触摸判断
  if (/iPad/i.test(ua)) return false;
  if (/Macintosh/i.test(ua) && navigator.maxTouchPoints > 1) return false;
  if (/Android/i.test(ua) && !/Mobile/i.test(ua)) return false;
  if (/Tablet|PlayBook|Silk/i.test(ua)) return false;
  // 手机：iPhone/iPod、安卓手机及其他移动系统
  if (/iPhone|iPod|Windows Phone|BlackBerry|BB10|webOS|Opera Mini|IEMobile/i.test(ua)) return true;
  if (/Android/i.test(ua) && /Mobile/i.test(ua)) return true;
  if (navigator.userAgentData && typeof navigator.userAgentData.mobile === 'boolean') {
    return navigator.userAgentData.mobile;
  }
  // 未知 UA 兜底：触摸设备且屏幕短边为手机尺寸（横屏短边不变，仍拨号）
  var shortSide = Math.min(window.screen.width || 9999, window.screen.height || 9999);
  return navigator.maxTouchPoints > 0 && shortSide < 600;
}
document.addEventListener('click', function (e) {
  var a = e.target.closest && e.target.closest('a[href^="tel:"]');
  if (!a) return;
  if (zwIsPhone()) return; // 手机端走 tel: 直接拨号
  var d = document.getElementById('wxqr');
  if (d && d.showModal) { e.preventDefault(); if (!d.open) d.showModal(); }
});

/* pr3 pricing cycle text, advisory seg, slider hints */
document.querySelectorAll('.pr2-switch').forEach(function(sw){
  sw.addEventListener('click',function(){
    var year=sw.classList.contains('year');
    document.querySelectorAll('[data-cycle-m]').forEach(function(e){e.hidden=year});
    document.querySelectorAll('[data-cycle-y]').forEach(function(e){e.hidden=!year});
  });
});
document.querySelectorAll('[data-adv-cycle]').forEach(function(b){
  b.addEventListener('click',function(){
    document.querySelectorAll('[data-adv-cycle]').forEach(function(x){x.classList.toggle('on',x===b)});
    var y=b.dataset.advCycle==='y';
    document.querySelectorAll('[data-adv-q]').forEach(function(e){e.hidden=y});
    document.querySelectorAll('[data-adv-y]').forEach(function(e){e.hidden=!y});
  });
});
document.querySelectorAll('.pr2-range[data-hint-low]').forEach(function(r){
  r.addEventListener('input',function(){
    var hint=r.closest('.pr2-slider').querySelector('.pr3-slider-hint');if(!hint)return;
    var v=+r.value,mn=+r.min,mx=+r.max,t=(v-mn)/(mx-mn);
    hint.textContent=t<0.25?r.dataset.hintLow:(t>0.75?r.dataset.hintHigh:r.dataset.hintMid);
  });
});

/* pr3 invoice toggle: base prices small 168/1800, general 500/5000, invoicing add-on */
(function(){
  var btns=document.querySelectorAll('[data-invoice-btn]');
  if(!btns.length)return;
  var en=document.documentElement.lang.indexOf('en')===0;
  var base={
    small:{m:168,y:1800,invM:50,invY:500},
    general:{m:500,y:5000,invM:100,invY:1000}
  };
  function fmt(n){return n.toLocaleString('en-US');}
  function apply(){
    var yes=document.querySelector('[data-invoice-btn].on');
    var inv=yes?yes.dataset.invoiceBtn:'no';
    var sw=document.querySelector('.pr2-switch');
    var cycle=(sw&&sw.classList.contains('year'))?'y':'m';
    document.querySelectorAll('[data-tier-card]').forEach(function(card){
      var t=base[card.dataset.tierCard];if(!t)return;
      var price=card.querySelector('[data-tier-price]');
      var amt=t[cycle]+(inv==='yes'?(cycle==='y'?t.invY:t.invM):0);
      if(price)price.textContent='¥'+fmt(amt)+(cycle==='y'?(en?'/year':'/年'):(en?'/month':'/月'));
      card.querySelectorAll('[data-invoice-item]').forEach(function(e){e.hidden=inv!=='yes';});
      card.querySelectorAll('[data-invoice-note]').forEach(function(e){
        e.hidden=e.dataset.invoiceNote!==inv;
      });
    });
  }
  function setInvoice(inv){
    btns.forEach(function(x){
      var on=x.dataset.invoiceBtn===inv;
      x.classList.toggle('on',on);
      x.setAttribute('aria-selected',on?'true':'false');
    });
    var isw=document.querySelector('[data-invoice-switch]');
    if(isw){isw.classList.toggle('right',inv==='yes');
      isw.setAttribute('aria-checked',inv==='yes'?'true':'false');}
    apply();
  }
  btns.forEach(function(b){
    b.addEventListener('click',function(){setInvoice(b.dataset.invoiceBtn);});
  });
  var isw2=document.querySelector('[data-invoice-switch]');
  if(isw2)isw2.addEventListener('click',function(){
    setInvoice(isw2.classList.contains('right')?'no':'yes');});
  document.querySelectorAll('.pr2-switch').forEach(function(sw){
    sw.addEventListener('click',apply);
  });
  apply();
})();

/* why service tabs */
(function(){
  var tabs=document.querySelectorAll('[data-why-tab]');
  if(!tabs.length)return;
  tabs.forEach(function(t){
    t.addEventListener('click',function(){
      tabs.forEach(function(x){
        var on=x===t;
        x.classList.toggle('on',on);
        x.setAttribute('aria-selected',on?'true':'false');
      });
      document.querySelectorAll('[data-why-panel]').forEach(function(p){
        p.hidden=p.dataset.whyPanel!==t.dataset.whyTab;
      });
    });
  });
})();

/* monthly filing reminder in the top promo bar */
(function(){
  var bar=document.querySelector('.promo-bar[data-promo-bar]');
  if(!bar)return;
  var en=document.documentElement.lang.indexOf('en')===0;
  var zh=[
    '申报提醒：工商年报已开始（1 月 1 日至 6 月 30 日）· 企业所得税汇算清缴资料准备',
    '申报提醒：一般纳税人月度申报 · 工商年报报送中 · 汇算清缴资料归集',
    '申报提醒：个人所得税综合所得汇算（3 月 1 日至 6 月 30 日）· 经营所得汇算清缴 3 月 31 日前',
    '申报提醒：一季度申报（小规模增值税、企业所得税预缴）· 上年度出口退税单证与收汇核对',
    '申报提醒：企业所得税汇算清缴 5 月 31 日前 · 工商年报 6 月 30 日前',
    '申报提醒：工商年报 6 月 30 日前 · 个人所得税综合所得汇算 6 月 30 日前',
    '申报提醒：二季度申报（小规模增值税、企业所得税预缴）· 社保公积金基数调整按属地通知',
    '申报提醒：一般纳税人月度申报 · 残疾人就业保障金等属地事项按窗口核对',
    '申报提醒：三季度申报准备 · 科技型中小企业与高新技术企业申报窗口按当年通知核对',
    '申报提醒：三季度申报（小规模增值税、企业所得税预缴）· 研发费用辅助账归集',
    '申报提醒：一般纳税人月度申报 · 年末账务、发票与往来清点准备',
    '申报提醒：年末结账，往来对账、存货盘点、合同与证照到期核对 · 次年工商年报准备'
  ];
  var enT=[
    'Filing reminders: business annual report open (Jan 1–Jun 30) · annual tax reconciliation documents',
    'Filing reminders: monthly filing for general taxpayers · annual report open · reconciliation documents',
    'Filing reminders: individual income tax annual settlement (Mar 1–Jun 30) · business income settlement by Mar 31',
    'Filing reminders: Q1 filing (small-scale VAT, corporate income tax prepayment) · prior-year export refund documents',
    'Filing reminders: corporate income tax reconciliation by May 31 · business annual report by Jun 30',
    'Filing reminders: business annual report by Jun 30 · individual income tax settlement by Jun 30',
    'Filing reminders: Q2 filing (small-scale VAT, corporate income tax prepayment) · social insurance base adjustments per local notice',
    'Filing reminders: monthly filing for general taxpayers · local items such as the disability employment levy per local window',
    'Filing reminders: Q3 filing preparation · tech SME and high-tech enterprise windows per annual notice',
    'Filing reminders: Q3 filing (small-scale VAT, corporate income tax prepayment) · R&D auxiliary ledger',
    'Filing reminders: monthly filing for general taxpayers · year-end accounts, invoices and balances',
    'Filing reminders: year-end closing, balance confirmations, stock count, contract and licence expiry checks'
  ];
  var text=bar.querySelector('.promo-text');
  if(text)text.textContent=(en?enT:zh)[new Date().getMonth()];
})();
