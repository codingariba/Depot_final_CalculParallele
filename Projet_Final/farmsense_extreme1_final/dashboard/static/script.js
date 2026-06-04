/* ═══════════════════════════════════════════════
   FarmSense – script.js  v3
   Graphiques live + FarmBot chatbot avancé
═══════════════════════════════════════════════ */

/* ── Date & session timer ───────────────────── */
document.getElementById('dateDisplay').textContent =
  new Date().toLocaleDateString('fr-FR',{weekday:'long',day:'numeric',month:'long',year:'numeric'});
document.getElementById('welcomeTime').textContent =
  new Date().toLocaleTimeString('fr-FR',{hour:'2-digit',minute:'2-digit'});

const sessionStart = Date.now();
let msgCount = 0;
setInterval(() => {
  const s = Math.floor((Date.now()-sessionStart)/1000);
  const m = Math.floor(s/60), sec = s%60;
  document.getElementById('statSession').textContent =
    String(m).padStart(2,'0')+':'+String(sec).padStart(2,'0');
}, 1000);

/* ── GRAPHIQUES ─────────────────────────────── */
const MAX = 20;
let prevVals = { temp: null, hum: null, soil: null };

function makeChart(id, color) {
  const ctx  = document.getElementById(id).getContext('2d');
  const grad = ctx.createLinearGradient(0,0,0,140);
  grad.addColorStop(0, color+'50');
  grad.addColorStop(1, color+'00');
  return new Chart(ctx, {
    type: 'line',
    data: { labels:[], datasets:[{
      data:[], borderColor:color, backgroundColor:grad,
      borderWidth:2.5, pointRadius:3, tension:0.4,
      pointBackgroundColor:color, pointBorderColor:'#fff', pointBorderWidth:1.5,
      fill:true
    }]},
    options:{
      animation:{duration:350},
      plugins:{legend:{display:false},
        tooltip:{backgroundColor:'rgba(59,42,26,.9)',titleColor:'#f5ead8',
          bodyColor:'#d4a96a',padding:10,cornerRadius:8,
          callbacks:{label:c=>` ${c.parsed.y.toFixed(1)}`}}},
      scales:{
        x:{grid:{display:false},ticks:{color:'#a0522d',font:{size:8},maxRotation:0,maxTicksLimit:6}},
        y:{grid:{color:'rgba(92,61,46,.07)'},ticks:{color:'#a0522d',font:{size:8},padding:4}}
      }
    }
  });
}

const charts = {
  temp: makeChart('tempChart','#e8a838'),
  hum:  makeChart('humChart', '#5b8db8'),
  soil: makeChart('soilChart','#4a7c59')
};

function pushChart(key, val) {
  const chart = charts[key];
  const t = new Date().toLocaleTimeString('fr-FR',{hour:'2-digit',minute:'2-digit',second:'2-digit'});
  chart.data.labels.push(t);
  chart.data.datasets[0].data.push(val);
  if (chart.data.labels.length > MAX) { chart.data.labels.shift(); chart.data.datasets[0].data.shift(); }
  chart.update('none');
}

/* ── CONSEILS & TENDANCES ───────────────────── */
const tempTip  = v => v>36?'🔥 Stress thermique critique':v>30?'☀️ Chaud — surveiller':v<12?'❄️ Risque de gel':v<18?'🌤️ Frais — attention':' ✅ Température idéale';
const humTip   = v => v>80?'🍄 Humidité très élevée — risque fongique':v>65?'💦 Humidité bonne':v<30?'🌵 Air très sec — arroser':v<45?'🌬️ Humidité faible':'✅ Humidité optimale';
const soilTip  = v => v<15?'💦 Sol critique — irriguer immédiatement':v<28?'🏜️ Sol sec — irriguer bientôt':v>70?'🌊 Sol saturé — drainage nécessaire':v>55?'💧 Sol bien humide':'✅ Humidité sol parfaite';

function trendArrow(current, prev) {
  if (prev === null) return '—';
  const diff = current - prev;
  if (Math.abs(diff) < 0.5) return '→ Stable';
  return diff > 0 ? `↑ +${diff.toFixed(1)}` : `↓ ${diff.toFixed(1)}`;
}

/* ── FETCH DONNÉES ──────────────────────────── */
async function updateData() {
  try {
    const res = await fetch('/data');
    const d   = await res.json();

    /* KPI valeurs */
    document.getElementById('tempVal').innerHTML  = d.temperature   + '<span class="kpi-unit">°C</span>';
    document.getElementById('humVal').innerHTML   = d.humidity      + '<span class="kpi-unit">%</span>';
    document.getElementById('soilVal').innerHTML  = d.soil_moisture + '<span class="kpi-unit">%</span>';

    /* Conseils */
    document.getElementById('tempSub').textContent  = tempTip(d.temperature);
    document.getElementById('humSub').textContent   = humTip(d.humidity);
    document.getElementById('soilSub').textContent  = soilTip(d.soil_moisture);

    /* Tendances */
    document.getElementById('tempTrend').textContent  = trendArrow(d.temperature,  prevVals.temp);
    document.getElementById('humTrend').textContent   = trendArrow(d.humidity,     prevVals.hum);
    document.getElementById('soilTrend').textContent  = trendArrow(d.soil_moisture,prevVals.soil);

    /* Barres */
    document.getElementById('tempBar').style.width  = Math.min(100,Math.max(0,(d.temperature -20)/20*100)).toFixed(1)+'%';
    document.getElementById('humBar').style.width   = Math.min(100,Math.max(0,(d.humidity    -30)/50*100)).toFixed(1)+'%';
    document.getElementById('soilBar').style.width  = Math.min(100,Math.max(0,(d.soil_moisture-10)/60*100)).toFixed(1)+'%';

    /* Irrigation KPI */
    const isOn = d.irrigation && d.irrigation.includes('ON');
    const iv = document.getElementById('irrigVal');
    iv.textContent = isOn ? '💧 IRRIGATION ON' : '❌ IRRIGATION OFF';
    iv.className   = 'irrig-badge ' + (isOn ? 'irrig-on' : 'irrig-off');
    document.getElementById('irrigSub').textContent  = isOn ? 'Pompe active en ce moment' : 'Pompe éteinte';
    document.getElementById('irrigBar').style.width  = isOn ? '100%' : '8%';
    const statusBadge = document.getElementById('irrigStatusBadge');
    if (statusBadge) { statusBadge.textContent = isOn ? 'ON' : 'OFF'; }

    /* Rapport irrigation */
    if (d.irrigation_report) {
      document.getElementById('irrigReport').innerHTML =
        d.irrigation_report.map(r=>`<li>${r}</li>`).join('');
    }

    /* Graphiques */
    pushChart('temp', d.temperature);
    pushChart('hum',  d.humidity);
    pushChart('soil', d.soil_moisture);

    /* Sidebar live context */
    document.getElementById('ctxTemp').textContent  = d.temperature   + ' °C';
    document.getElementById('ctxHum').textContent   = d.humidity      + ' %';
    document.getElementById('ctxSoil').textContent  = d.soil_moisture + ' %';
    document.getElementById('ctxIrrig').textContent = isOn ? 'ON 💧' : 'OFF';
    document.getElementById('ctxTime').textContent  = new Date().toLocaleTimeString('fr-FR',{hour:'2-digit',minute:'2-digit',second:'2-digit'});

    /* Mémoriser valeurs précédentes */
    prevVals = { temp: d.temperature, hum: d.humidity, soil: d.soil_moisture };

    /* Alertes */
    const alerts = [];
    if (d.temperature   > 36) alerts.push('Température critique : '+d.temperature+'°C');
    if (d.soil_moisture < 15) alerts.push('Sol critique : '+d.soil_moisture+'%');
    if (d.humidity      > 80) alerts.push('Humidité élevée : '+d.humidity+'% — risque fongique');
    const bar = document.getElementById('alertBar');
    if (alerts.length) { bar.classList.add('on'); document.getElementById('alertText').textContent = alerts.join(' · '); }
    else bar.classList.remove('on');

    document.getElementById('lastUpdate').textContent =
      'Mis à jour : '+new Date().toLocaleTimeString('fr-FR');

  } catch(e) {
    document.getElementById('lastUpdate').textContent = '⚠️ Connexion perdue — nouvelle tentative…';
  }
}
updateData();
setInterval(updateData, 2000);


/* ═══════════════════════════════════════════════
   FARMBOT CHATBOT
═══════════════════════════════════════════════ */
let history = [];

const msgsEl  = document.getElementById('chatMessages');
const inputEl = document.getElementById('chatInput');
const sendEl  = document.getElementById('sendBtn');
const typingEl= document.getElementById('typing');

/* Auto-resize textarea */
inputEl.addEventListener('input', () => {
  inputEl.style.height = 'auto';
  inputEl.style.height = Math.min(inputEl.scrollHeight, 120) + 'px';
});
inputEl.addEventListener('keydown', e => {
  if (e.key === 'Enter' && !e.shiftKey) { e.preventDefault(); sendMessage(); }
});

/* Formater markdown simple → HTML */
function fmt(text) {
  return text
    .replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;')
    .replace(/\*\*(.*?)\*\*/g,'<strong>$1</strong>')
    .replace(/\*(.*?)\*/g,'<em>$1</em>')
    .replace(/^#{1,3}\s(.+)/gm,'<strong>$1</strong>')
    .replace(/^[•\-\*]\s(.+)/gm,'<li>$1</li>')
    .replace(/(<li>[\s\S]*?<\/li>)/g,'<ul>$1</ul>')
    .replace(/\n\n/g,'<br><br>')
    .replace(/\n/g,'<br>');
}

function addMsg(role, text) {
  const wrap = document.createElement('div');
  wrap.className = 'msg ' + role;
  const av = document.createElement('div');
  av.className = 'msg-av';
  av.textContent = role === 'bot' ? '🤖' : '👨‍🌾';
  const right = document.createElement('div');
  const bub = document.createElement('div');
  bub.className = 'bubble';
  bub.innerHTML = fmt(text);
  const timeEl = document.createElement('div');
  timeEl.className = 'msg-time';
  timeEl.textContent = new Date().toLocaleTimeString('fr-FR',{hour:'2-digit',minute:'2-digit'});
  right.appendChild(bub);
  right.appendChild(timeEl);
  wrap.appendChild(av);
  wrap.appendChild(right);
  msgsEl.appendChild(wrap);
  msgsEl.scrollTop = msgsEl.scrollHeight;

  /* Mise à jour compteur */
  if (role === 'user') {
    msgCount++;
    document.getElementById('statMsgs').textContent = msgCount;
  }
}

function setBusy(on) {
  sendEl.disabled = on;
  typingEl.classList.toggle('on', on);
  if (on) msgsEl.scrollTop = msgsEl.scrollHeight;
}

async function sendMessage() {
  const text = inputEl.value.trim();
  if (!text || sendEl.disabled) return;
  inputEl.value = '';
  inputEl.style.height = 'auto';
  addMsg('user', text);
  history.push({ role:'user', content:text });
  setBusy(true);
  try {
    const res  = await fetch('/chat', {
      method:'POST', headers:{'Content-Type':'application/json'},
      body: JSON.stringify({ message:text, history:history.slice(-12) })
    });
    const data = await res.json();
    const reply = data.reply || '⚠️ Aucune réponse reçue.';
    addMsg('bot', reply);
    history.push({ role:'assistant', content:reply });
  } catch(err) {
    addMsg('bot','⚠️ Impossible de joindre FarmBot. Vérifiez votre connexion ou que le serveur tourne.');
  } finally {
    setBusy(false);
  }
}

function sendQuick(text) {
  inputEl.value = text;
  sendMessage();
}
