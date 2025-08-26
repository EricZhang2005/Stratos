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
  drawIndustryScores();
  drawNews();
}

let equityChart;
function drawEquityCurve(series){
  const ctx = document.getElementById('equityChart');
  if(equityChart) equityChart.destroy();
  equityChart = new Chart(ctx,{
    type:'line',
    data:{ labels: series.map((_,i)=>i), datasets:[{ label:'Equity', data:series, pointRadius:3 }] },
    options:{ responsive:true, plugins:{ legend:{display:true} } }
  });
}

async function drawIndustryScores(){
  const resp = await j('/api/insights/industry-scores');
  const div = document.getElementById('industryScores');
  div.innerHTML = '';
  const rows = resp?.ranks || [];
  if(rows.length === 0){
    div.innerHTML = `<div class="pill">No momentum/news/valuation data yet. Run <code>python scripts/seed_demo.py</code>.</div>`;
    return;
  }
  rows.slice(0,3).forEach(r=>{
    const row = document.createElement('div');
    row.className = 'pill';
    row.innerHTML = `<b>${r.industry}</b> — Score ${r.score.toFixed(2)} (news ${r.news.toFixed(2)}, mom ${r.momentum.toFixed(2)}, val ${r.valuation.toFixed(2)})`;
    div.appendChild(row);
  });
}

async function drawNews(){
  const ind = document.getElementById('industry').value || 'robotics';
  const resp = await j(`/api/insights/news/${ind}`);
  const ul = document.getElementById('newsList');
  ul.innerHTML = '';
  const items = resp?.items || [];
  if(items.length === 0){
    ul.innerHTML = `<li>No recent headlines for ${ind}. After seeding, refresh this tab.</li>`;
    return;
  }
  items.slice(0,30).forEach(h=>{
    const li = document.createElement('li');
    const s = h.sentiment >= 0 ? 'pos' : 'neg';
    li.innerHTML = `<span class="${s}">${h.sentiment.toFixed(2)}</span> <a href="${h.url}" target="_blank">${h.title}</a> <em>(${h.symbol})</em>`;
    ul.appendChild(li);
  });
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
  });
}

(async function(){
  await setupNav();
  await loadIndustries();
  drawEquityCurve([100000,100500,100200,101000]); // placeholder curve
  await refreshAll();
  setupValuation();
})();