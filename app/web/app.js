async function j(url){ const r = await fetch(url); if(!r.ok) return null; return r.json(); }

function setActive(tab){
  document.querySelectorAll('.tab').forEach(el=>el.classList.remove('active'));
  document.querySelectorAll('.navbtn').forEach(el=>el.classList.remove('active'));
  document.getElementById('tab-'+tab).classList.add('active');
  document.querySelector(`[data-tab="${tab}"]`).classList.add('active');
}

async function loadIndustries(){
  const inds = await j('/api/industries');
  const select = document.getElementById('industry');
  select.innerHTML = '';
  (inds?.industries || []).forEach(i=>{ const o=document.createElement('option'); o.value=i;o.textContent=i; select.appendChild(o); });
  select.addEventListener('change', ()=>refreshAll());
}

async function refreshAll(){
  await drawIndustryScores();
  await refreshEquity();
  drawNews();
  await drawIndustryMetrics();
}

let equityChart;
function drawEquityCurve(series){
  const ctx = document.getElementById('equityChart');
  if(equityChart) equityChart.destroy();
  equityChart = new Chart(ctx,{
    type:'line',
    data:{ labels: series.map((_,i)=>i), datasets:[{ label:'Equity', data:series, borderColor:'#22d3ee', backgroundColor:'rgba(34,211,238,.15)', tension:.35, pointRadius:0, fill:true }] },
    options:{
      responsive:true,
      plugins:{ legend:{display:false} },
      scales:{ x:{ grid:{ color:'rgba(255,255,255,.05)'} }, y:{ grid:{ color:'rgba(255,255,255,.05)'} } }
    }
  });
}

let industryBarChart, allocPieChart;
async function drawIndustryScores(){
  const resp = await j('/api/insights/industry-scores');
  const div = document.getElementById('industryScores');
  div.innerHTML = '';
  const rows = resp?.ranks || [];
  if(rows.length === 0){
    div.innerHTML = `<div class="pill">No momentum/news/valuation data yet. Run <code>python scripts/seed_demo.py</code>.</div>`;
    const ctxBar = document.getElementById('industryBar');
    const ctxPie = document.getElementById('allocPie');
    if(industryBarChart){ industryBarChart.destroy(); industryBarChart = null; }
    if(allocPieChart){ allocPieChart.destroy(); allocPieChart = null; }
    if(ctxBar){ ctxBar.replaceChildren?.(); }
    if(ctxPie){ ctxPie.replaceChildren?.(); }
    return;
  }

  // Top industries bar
  const top = rows.slice(0, 5);
  const labels = top.map(r=>r.industry);
  const scores = top.map(r=>r.score);
  const ctxBar = document.getElementById('industryBar');
  if(industryBarChart) industryBarChart.destroy();
  industryBarChart = new Chart(ctxBar, {
    type: 'bar',
    data: { labels, datasets: [{ label: 'Score', data: scores, backgroundColor: '#3b82f6' }] },
    options: { responsive: true, plugins: { legend: { display: false } } }
  });

  // Allocation pie from normalized positive scores
  const minScore = Math.min(...scores);
  const shifted = scores.map(s => Math.max(0, s - Math.min(0, minScore))); // keep non-negative
  const total = shifted.reduce((a,b)=>a+b,0) || 1;
  const weights = shifted.map(s => s / total);
  const ctxPie = document.getElementById('allocPie');
  if(allocPieChart) allocPieChart.destroy();
  allocPieChart = new Chart(ctxPie, {
    type: 'pie',
    data: {
      labels,
      datasets: [{
        data: weights.map(w=>+(w*100).toFixed(1)),
        backgroundColor: ['#60a5fa','#22d3ee','#34d399','#fbbf24','#f87171']
      }]
    },
    options: { plugins: { legend: { position: 'bottom' } } }
  });

  // Also render concise list of top 3 with sub-scores
  top.slice(0,3).forEach(r=>{
    const row = document.createElement('div');
    row.className = 'pill';
    row.innerHTML = `<b>${r.industry}</b> — Score ${r.score.toFixed(2)} (news ${r.news.toFixed(2)}, mom ${r.momentum.toFixed(2)}, val ${r.valuation.toFixed(2)})`;
    div.appendChild(row);
  });
}

let retChart, volChart, rvChart;
async function drawIndustryMetrics(){
  try{
    const ind = document.getElementById('industry').value || 'robotics';
    const d = await j(`/api/insights/industry-metrics/${encodeURIComponent(ind)}`);
    const xs = (d.ret||[]).map((_,i)=>i);
    const mk = (el, inst, cfg)=>{ if(inst) inst.destroy(); return new Chart(el,cfg); };
    const rc = document.getElementById('retChart');
    const vc = document.getElementById('volChart');
    const rvc = document.getElementById('rvChart');
    if(rc) retChart = mk(rc, retChart, { type:'line', data:{ labels:xs, datasets:[{ label:'Mean Return', data:d.ret||[], borderColor:'#34d399', tension:.3, pointRadius:0 }] }, options:{ plugins:{ legend:{display:false} } } });
    if(vc) volChart = mk(vc, volChart, { type:'bar', data:{ labels:xs, datasets:[{ label:'Mean Volume', data:d.vol||[], backgroundColor:'#60a5fa' }] }, options:{ plugins:{ legend:{display:false} }, scales:{ y:{ ticks:{ callback:v=> (v/1000).toFixed(0)+'k' } } } } });
    if(rvc) rvChart = mk(rvc, rvChart, { type:'line', data:{ labels:xs, datasets:[{ label:'Realized Vol (30)', data:d.rv||[], borderColor:'#fbbf24', tension:.3, pointRadius:0 }] }, options:{ plugins:{ legend:{display:false} } } });
  }catch(e){ /* ignore */ }
}

async function refreshEquity(){
  try{
    const ind = document.getElementById('industry').value || 'robotics';
    const resp = await j(`/api/insights/equity?industry=${encodeURIComponent(ind)}`);
    const series = resp?.series || [];
    if(series.length){
      drawEquityCurve(series);
      // compute KPIs
      const last = series[series.length-1] || 0;
      const ret = series.map((v,i)=> i===0? 0 : (v/series[i-1]-1));
      const mean = ret.reduce((a,b)=>a+b,0)/Math.max(1,ret.length);
      const sd = Math.sqrt(ret.reduce((a,b)=>a + Math.pow(b-mean,2),0)/Math.max(1,ret.length));
      const sharpe = (mean/(sd||1e-9)) * Math.sqrt(252);
      let maxDD = 0, peak = series[0]||1;
      for(const v of series){ peak = Math.max(peak, v); maxDD = Math.min(maxDD, v/peak - 1); }
      document.getElementById('kpiEquity').textContent = `$${last.toLocaleString(undefined,{maximumFractionDigits:0})}`;
      document.getElementById('kpiSharpe').textContent = `${sharpe.toFixed(2)}`;
      document.getElementById('kpiDD').textContent = `${(maxDD*100).toFixed(2)}%`;
    }
  }catch(e){ /* ignore */ }
}

async function drawNews(){
  const ind = document.getElementById('industry').value || 'robotics';
  const resp = await j(`/api/insights/news/${ind}`);
  const ul = document.getElementById('newsList');
  ul.innerHTML = '';
  const items = resp?.items || [];
  if(items.length === 0){
    ul.innerHTML = `<li>No recent headlines for ${ind}. After seeding, refresh this tab.</li>`;
    const ns = document.getElementById('newsStats'); if(ns) ns.innerHTML = '';
    const ctx = document.getElementById('newsSentChart'); if(ctx && ctx.getContext) { const c = ctx.getContext('2d'); c.clearRect(0,0,ctx.width,ctx.height); }
    return;
  }
  items.slice(0,30).forEach(h=>{
    const li = document.createElement('li');
    const s = h.sentiment >= 0 ? 'pos' : 'neg';
    li.innerHTML = `<span class="${s}">${h.sentiment.toFixed(2)}</span> <a href="${h.url}" target="_blank">${h.title}</a> <em>(${h.symbol})</em>`;
    ul.appendChild(li);
  });

  // Sentiment chart + stats
  const byBucket = { pos:0, neg:0, neu:0 };
  items.forEach(h=>{ if(h.sentiment > .05) byBucket.pos++; else if(h.sentiment < -.05) byBucket.neg++; else byBucket.neu++; });
  const ctx = document.getElementById('newsSentChart');
  if(window.__newsChart) window.__newsChart.destroy();
  window.__newsChart = new Chart(ctx,{
    type:'doughnut',
    data:{ labels:['Positive','Neutral','Negative'], datasets:[{ data:[byBucket.pos, byBucket.neu, byBucket.neg], backgroundColor:['#10b981','#64748b','#f43f5e'] }] },
    options:{ plugins:{ legend:{position:'bottom'} } }
  });
  const ns = document.getElementById('newsStats');
  if(ns){
    ns.innerHTML = '';
    const mean = items.reduce((a,b)=>a+(b.sentiment||0),0)/items.length;
    const last5 = items.slice(0,5).reduce((a,b)=>a+(b.sentiment||0),0)/Math.max(1,Math.min(5,items.length));
    ns.appendChild(Object.assign(document.createElement('div'),{className:'metric', innerHTML:`<span>Count</span><b>${items.length}</b>`}));
    ns.appendChild(Object.assign(document.createElement('div'),{className:'metric', innerHTML:`<span>Avg Sentiment</span><b>${mean.toFixed(2)}</b>`}));
    ns.appendChild(Object.assign(document.createElement('div'),{className:'metric', innerHTML:`<span>Last 5 Avg</span><b>${last5.toFixed(2)}</b>`}));
  }
}

async function setupNav(){
  document.querySelectorAll('.navbtn').forEach(btn=>{
    btn.addEventListener('click', ()=>setActive(btn.dataset.tab));
  });
}

async function setupValuation(){
  document.getElementById('valFetch').addEventListener('click', async()=>{
    const sym = document.getElementById('valSymbol').value.trim().toUpperCase();
    if(!sym) return;
    const d = await j(`/api/insights/valuation/${sym}`);
    const box = document.getElementById('valuation');
    if(!d){
      box.innerHTML = `<div class="pill">No fundamentals for ${sym}. Add <code>_fundamentals/${sym}.csv</code> and retry.</div>`;
      return;
    }
    box.innerHTML = `<div class="grid small">
      <div class="metric"><span>P/E</span><b>${d.pe ?? '—'}</b></div>
      <div class="metric"><span>EV/EBITDA</span><b>${d.ev_ebitda ?? '—'}</b></div>
      <div class="metric"><span>FCF Yield</span><b>${(d.fcf_yield ?? 0).toFixed(2)}%</b></div>
      <div class="metric"><span>Debt/Equity</span><b>${d.debt_to_equity ?? '—'}</b></div>
      <div class="metric flag ${d.undervalued ? 'good':'bad'}"><span>Undervalued</span><b>${d.undervalued? 'Yes':'No'}</b></div>
    </div>`;

    // Draw ratios chart
    const ctx = document.getElementById('valChart');
    if(window.__valChart) window.__valChart.destroy();
    const labels = ['P/E','EV/EBITDA','Debt/Equity'];
    const data = [d.pe ?? 0, d.ev_ebitda ?? 0, d.debt_to_equity ?? 0];
    window.__valChart = new Chart(ctx,{ type:'bar', data:{ labels, datasets:[{ label:sym, data, backgroundColor:'#60a5fa' }] }, options:{ plugins:{ legend:{display:false} } } });
  });
}

(async function(){
  await setupNav();
  await loadIndustries();
  await refreshAll();
  setupValuation();
})();