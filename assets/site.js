
(function () {
  var links = document.getElementById('navLinks');
  var burger = document.getElementById('burger');
  var closeMenu = function () {};
  if (burger && links) {
    var en = document.documentElement.lang === 'en';
    var syncBurger = function () {
      var open = links.classList.contains('open');
      burger.textContent = open ? (en ? 'Close' : '关闭') : (en ? 'Menu' : '菜单');
      burger.setAttribute('aria-expanded', open ? 'true' : 'false');
    };
    closeMenu = function () {
      if (!links.classList.contains('open')) return;
      links.classList.remove('open');
      links.querySelectorAll('.drop.open').forEach(function (d) { d.classList.remove('open'); });
      syncBurger();
    };
    syncBurger();
    burger.addEventListener('click', function () {
      links.classList.toggle('open');
      if (!links.classList.contains('open')) {
        links.querySelectorAll('.drop.open').forEach(function (d) { d.classList.remove('open'); });
      }
      syncBurger();
    });
    // 手机端：点菜单和按钮以外的地方，菜单缩回
    document.addEventListener('click', function (e) {
      if (!links.classList.contains('open')) return;
      if (links.contains(e.target) || burger.contains(e.target)) return;
      closeMenu();
    });
    document.addEventListener('keydown', function (e) {
      if (e.key === 'Escape') closeMenu();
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
    a.addEventListener('click', function (e) {
      // 移动端首点展开子菜单（已 preventDefault）时不关；点具体链接后关菜单
      if (e.defaultPrevented) return;
      closeMenu();
    });
  });
  // 转到桌面宽度时复位，避免菜单状态残留
  var onNarrowChange = function (e) { if (!e.matches) closeMenu(); };
  if (narrow.addEventListener) narrow.addEventListener('change', onNarrowChange);
  else if (narrow.addListener) narrow.addListener(onNarrowChange);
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
    quickAnswers:[
      'Revenue is recognised when earned; cash follows actual receipts and payments, so the two can move in opposite directions. Check, in order: receivables rising or customer payment terms lengthening; inventory and prepayments tying up cash; suppliers being paid sooner; tax payments made or export refunds not yet received; and capital spending or loan principal repayments. To pin it down, compare the income statement, balance sheet and cash-flow statement for the same period, especially movements in receivables, inventory and payables. Our monthly brief lists receivables, inventory and refund progress. Send the last three months of figures on WeChat, noting your company name, and we can go through them item by item.',
      'Not just two salaries. Monthly cost per hire = gross salary + employer social insurance + employer housing fund + the monthly average of bonuses and allowances + one-off recruitment, training and equipment costs spread over the period. Individual income tax is withheld from gross salary, so it is not added on top unless the company bears it. Social insurance and housing fund depend on the city of enrolment, the contribution base and the rates in force, so there is no single percentage that fits every case. Annual cost = monthly cost × months actually employed, plus year-end bonus and similar items. Send the city, gross salary, bonus arrangement and start month for each role on WeChat and we will calculate monthly and annual figures.',
      'Without your figures we cannot name the items. The method: for each expense line, growth = (current period − prior period) ÷ prior period, then compare it with revenue growth over the same period. Also check each line as a share of revenue and the absolute increase, so a small base does not mislead. Lines to check first: sales promotion, platform commissions, payroll and social insurance, rent, logistics, and purchase cost through gross margin. One-off expenses are listed separately, not mixed into operating expenses. Our monthly brief compares expense lines with revenue on this basis. Send two comparable periods of expense detail on WeChat and we can identify which lines outgrew revenue.'
    ],
    ph:'Ask a question',note:'Automated replies. For complex questions, scan the WeChat QR or call +86 176 2530 9818.',
    contact:'Phone / WeChat: +86 176 2530 9818. Email: service@ziwugroup.com.',
    qrPrompt:'Scan to add us on WeChat. Please note your company name and enquiry. On mobile, long-press the QR code to recognise it.',
    qrAlt:'Meridian Corporate Services WeChat QR code',
    rules:[
      [['revenue','cash flow','cash'], 'Revenue is recognised when earned; cash follows actual receipts and payments. Check receivables and payment terms, inventory and prepayments, supplier payment timing, tax paid or refunds not yet received, and capital spending or loan repayments. Compare the income statement, balance sheet and cash-flow statement for the same period. Our monthly brief lists receivables, inventory and refund progress.'],
      [['hire','hiring','staff','employee','headcount'], 'Monthly cost per hire = gross salary + employer social insurance + employer housing fund + monthly average bonuses and allowances + one-off costs spread over the period. Individual income tax is withheld from gross salary unless the company bears it. Social insurance and housing fund depend on city, contribution base and current rates. Send city, gross salary, bonus arrangement and start month on WeChat for a monthly and annual calculation.'],
      [['expense','expenses','grow','faster'], 'For each expense line, growth = (current period − prior period) ÷ prior period, compared with revenue growth over the same period, together with its share of revenue and absolute increase. Check promotion, platform commissions, payroll, rent, logistics and purchase cost first; one-off expenses are listed separately.'],
      [['bookkeeping','books','accounting'], 'Bookkeeping: monthly closing, subject classification and statements (income statement, balance sheet, cash flow). Documents list at the start of each month; filing within the statutory period.'],
      [['refund','export tax'], 'Export tax refunds: documents checked against customs declarations and input invoices, filed once complete and before the April deadline of the following year; enquiry letters handled with you.'],
      [['annual','reconciliation','settlement'], 'Annual corporate income tax reconciliation is due by 31 May; the business annual report by 30 June. We prepare the working papers and file within the period.'],
      [['fee','fees','price','pricing','cost','charge'], 'Bookkeeping: small-scale taxpayers ¥368/month or ¥3,600/year; general taxpayers ¥500/month or ¥5,000/year. With invoicing: ¥406/month (invoicing adds ¥38/month) or ¥4,056/year including up to 20 invoices a month for small-scale, and ¥600/month or ¥6,000/year including up to 50 a month for general taxpayers; invoices beyond the allowance are ¥5 each, with red reversals and voids counted and no carry-over between months. Export trade services and manufacturing cost accounting are charged separately and are not included in the bookkeeping fee. See the Pricing page for other services.'],
      [['tax filing','vat','filing deadline','deadline'], 'Tax filing: general VAT taxpayers file monthly by the 15th; small-scale taxpayers file quarterly by the 15th after the quarter. Corporate income tax prepayment and individual income tax withholding are filed on schedule, with missing documents flagged before the filing period.'],
      [['company','register','registration','set up','incorporat'], 'Company formation: name check, registration, seals, bank account, tax registration, customs and foreign-exchange filings.'],
      [['legal','contract','trademark','patent'], 'Legal and IP: contract review, receivables, employment compliance, trademarks and patents, handled with partner law and patent firms.'],
      [['contact','phone','wechat','email','address','where'], 'Suzhou Industrial Park, 11 Yangfu Rd, W02 Building 9F Rm 901-133. Phone / WeChat +86 176 2530 9818, email service@ziwugroup.com.']
    ],
    fallback:'Noted. This is an automated reply and cannot cover every case. Please scan the WeChat QR or call us and we will answer directly.'
  }:{
    btn:'在线咨询',title:'ZIWU 财务分析AI',sub:'代理记账 · 纳税申报 · 出口退税',
    hello:'您好，这里是ZIWU 财务分析AI。代理记账、纳税申报、出口退税、收费方式，都可以直接问。',
    quick:['为什么销售额上升，现金流却下降？','再招两个人，成本多少？','哪些支出增长快于收入？'],
    quickAnswers:[
      '销售额按权责发生制确认，现金看实际收付，两者可以反向变动。逐项查：应收账款增加或客户账期拉长；存货和预付款占用资金；对供应商付款提前；税款已缴、出口退税未到账；购置固定资产或偿还借款本金。判断原因要把同期间利润表、资产负债表、现金流量表对照，重点看应收、存货、应付的变动。月度简报会列明应收、存货与退税进度。把近三个月数据发微信，注明公司名称，可逐项核对。',
      '不能只算两份工资。每人月成本＝税前工资＋单位社保＋单位公积金＋奖金、津贴的月均金额＋招聘、培训、设备等一次性支出摊销。个人所得税从税前工资中扣缴，公司不承担税款时不另行叠加。社保、公积金按参保地、缴费基数和当期比例计算，没有适用于所有情况的统一比例。年度成本＝月成本×实际在职月数，再加年终奖等项目。把两人的参保城市、税前工资、奖金安排和入职月份发微信，即可分别测算月度和年度金额。',
      '没有企业数据，不能直接点名。算法是：每项支出增长率＝（本期－上期）÷上期，再与同期间收入增长率比较；同时看该项支出占收入的比例变化和增量金额，避免小基数造成误判。优先查销售推广、平台佣金、工资社保、房租、物流，以及采购成本对毛利的影响。一次性支出单独列明，不与经营费用混列。月度简报按这一口径把费用与收入对照。把两个可比期间的费用明细发微信，可列明哪些支出增长快于收入。'
    ],
    ph:'请输入咨询问题',note:'自动答复，复杂问题请扫码咨询。电话 / 微信 +86 176 2530 9818',
    contact:'电话 / 微信：+86 176 2530 9818。邮箱：service@ziwugroup.com。',
    qrPrompt:'扫码加微信，注明公司名称与咨询事项。手机端长按二维码识别。',
    qrAlt:'子午企业服务微信二维码',
    rules:[
      [['销售额','现金流','现金'], '销售额按权责发生制确认，现金看实际收付。逐项查应收账款与客户账期、存货和预付款、供应商付款时点、税款已缴或退税未到账、固定资产购置与借款本金偿还，并对照同期间利润表、资产负债表、现金流量表。月度简报会列明应收、存货与退税进度。'],
      [['招人','招两','员工','人员','社保'], '每人月成本＝税前工资＋单位社保＋单位公积金＋奖金、津贴月均金额＋一次性支出摊销。个人所得税从税前工资中扣缴，公司不承担税款时不另行叠加。社保、公积金按参保地、缴费基数和当期比例计算。把参保城市、税前工资、奖金安排和入职月份发微信，即可测算月度和年度金额。'],
      [['支出','费用','增长'], '每项支出增长率＝（本期－上期）÷上期，与同期间收入增长率比较，同时看占收入比例变化和增量金额。优先查销售推广、平台佣金、工资社保、房租、物流和采购成本；一次性支出单独列明。'],
      [['代理记账','记账','账目','报表'], '代理记账：月结、科目分类、月度报表（利润表、资产负债表、现金流量表）。每月初发送资料清单，按申报期提交申报。'],
      [['出口退税','退税'], '出口退税：报关单、进项发票、收汇凭证核对，单证齐备后申报，次年4月申报期截止前完成；函调事项配合应对。'],
      [['汇算清缴','年报','年度'], '企业所得税汇算清缴次年5月31日前，工商年报6月30日前。底稿准备与申报在期限内完成。'],
      [['收费','费用多少','价格','多少钱'], '代理记账：小规模纳税人368元/月、3,600元/年；一般纳税人500元/月、5,000元/年。含开票：小规模406元/月（加开票每月加38元）、4,056元/年，含每月开票20张以内；一般纳税人600元/月、6,000元/年，含每月开票50张以内；超出部分5元/张，红冲、作废计入张数，张数按月计算、不结转。外贸出口服务、制造业成本核算另行收费，不包含在代理记账费内。其他服务见收费方式页。'],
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
  var qrBox=null;
  function addQr(){
    if(!qrBox){
      qrBox=document.createElement('div');
      qrBox.className='zwai-msg a zwai-qr';
      qrBox.style.textAlign='center';
      var src=document.querySelector('#wxqr img');
      if(src&&src.getAttribute('src')){
        var img=document.createElement('img');
        img.src=src.getAttribute('src');img.alt=T.qrAlt;
        img.width=160;img.height=160;
        img.style.cssText='display:block;width:160px;height:160px;max-width:100%;margin:2px auto 8px;border-radius:8px';
        qrBox.appendChild(img);
      }
      var cap=document.createElement('div');
      cap.textContent=T.qrPrompt;
      cap.style.cssText='font-size:13px;line-height:1.6';
      qrBox.appendChild(cap);
    }
    msgs.appendChild(qrBox);msgs.scrollTop=msgs.scrollHeight;
  }
  function answer(q){
    var s=q.toLowerCase(),hit=null,qi=T.quick.indexOf(q.trim());
    if(qi>=0&&T.quickAnswers&&T.quickAnswers[qi])hit=T.quickAnswers[qi];
    if(!hit)for(var i=0;i<T.rules.length;i++){var keys=T.rules[i][0];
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

/* pr3 invoice toggle: base prices small 368/3600, general 500/5000, invoicing add-on */
(function(){
  var btns=document.querySelectorAll('[data-invoice-btn]');
  if(!btns.length)return;
  var en=document.documentElement.lang.indexOf('en')===0;
  var base={
    small:{m:368,y:3600,invM:38,invY:456},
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
