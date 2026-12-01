let processes = [];
let waitChart = null;
const $ = id => document.getElementById(id);
const palette = ["#76d7c4","#8fb4ff","#ffd27d","#d6a2ff","#ff9eaa","#9ee18d","#f3a76d"];

document.querySelectorAll(".tab").forEach(btn => btn.addEventListener("click", () => {
  document.querySelectorAll(".tab,.panel").forEach(el => el.classList.remove("active"));
  btn.classList.add("active"); $(btn.dataset.tab).classList.add("active");
}));
function showMessage(el, text, error=false){el.textContent=text;el.classList.remove("hidden","error");if(error)el.classList.add("error");}
function renderProcesses(){
  $("processRows").innerHTML = processes.map((p,i)=>`<tr><td><b>${p.pid}</b></td><td>${p.arrival}</td><td>${p.burst}</td><td>${p.priority}</td><td><button data-remove="${i}">Remove</button></td></tr>`).join("");
  $("processRows").querySelectorAll("[data-remove]").forEach(b=>b.onclick=()=>{processes.splice(+b.dataset.remove,1);renderProcesses();});
}
$("addProcess").onclick=()=>{
  const p={pid:$("pid").value.trim(),arrival:+$("arrival").value,burst:+$("burst").value,priority:+$("priority").value};
  if(!p.pid||processes.some(x=>x.pid===p.pid)||p.arrival<0||p.burst<=0||p.priority<1){showMessage($("message"),"Use a unique process ID, arrival ≥ 0, burst > 0 and priority ≥ 1.",true);return;}
  processes.push(p);renderProcesses();$("pid").value="P"+(processes.length+1);$("message").classList.add("hidden");
};
$("clearProcesses").onclick=()=>{processes=[];renderProcesses();$("results").classList.add("hidden");};
$("sampleBtn").onclick=()=>{processes=[{pid:"P1",arrival:0,burst:7,priority:2},{pid:"P2",arrival:2,burst:4,priority:1},{pid:"P3",arrival:4,burst:1,priority:3},{pid:"P4",arrival:5,burst:4,priority:2}];renderProcesses();};
async function post(url,data){const r=await fetch(url,{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify(data)});const d=await r.json();if(!r.ok)throw new Error(d.error||"Request failed");return d;}
$("runSchedule").onclick=async()=>{
  try{const d=await post("/api/schedule",{processes,algorithm:$("algorithm").value,quantum:+$("quantum").value});renderResults(d);}
  catch(e){showMessage($("message"),e.message,true);}
};
$("recommend").onclick=async()=>{
  try{const d=await post("/api/recommend",{processes});$("recommendation").innerHTML=`<b>✦ Suggested: ${d.recommendation}</b><br>${d.reason}<br><span class="hint">${d.note}</span>`;$("recommendation").classList.remove("hidden");}
  catch(e){showMessage($("message"),e.message,true);}
};
function renderResults(d){
  $("results").classList.remove("hidden");$("message").classList.add("hidden");
  $("avgWaiting").textContent=d.averages.waiting;$("avgTurnaround").textContent=d.averages.turnaround;$("cpuUtil").textContent=d.averages.cpu_utilization+"%";
  const total=Math.max(...d.timeline.map(x=>x.end),1);
  $("gantt").innerHTML=d.timeline.map((s,i)=>`<div class="gantt-block" title="${s.pid}: ${s.start}–${s.end}" style="width:${(s.end-s.start)/total*100}%;background:${palette[processes.findIndex(p=>p.pid===s.pid)%palette.length]}">${s.pid}</div>`).join("");
  $("ticks").innerHTML=`<span>0</span><span style="text-align:right">${total} time units</span>`;
  $("resultRows").innerHTML=d.processes.map(p=>`<tr><td><b>${p.pid}</b></td><td>${p.completion}</td><td>${p.turnaround}</td><td>${p.waiting}</td><td>${p.response}</td></tr>`).join("");
  if(waitChart)waitChart.destroy();
  waitChart=new Chart($("waitChart"),{type:"bar",data:{labels:d.processes.map(p=>p.pid),datasets:[{label:"Waiting time",data:d.processes.map(p=>p.waiting),backgroundColor:"#76d7c4",borderRadius:5}]},options:{plugins:{legend:{display:false}},scales:{x:{ticks:{color:"#aab7d0"},grid:{display:false}},y:{beginAtZero:true,ticks:{color:"#aab7d0"},grid:{color:"#293651"}}}}});
  $("results").scrollIntoView({behavior:"smooth",block:"start"});
}
async function refreshMemory(){
  const d=await (await fetch("/api/memory")).json();
  $("memUsed").textContent=d.used+" MB";$("memFree").textContent=d.free+" MB";$("memoryUsedBar").style.width=(d.used/d.total*100)+"%";
  $("allocations").innerHTML=d.allocations.length?d.allocations.map(a=>`<div class="allocation-chip"><b>${a.pid}</b> · ${a.size} MB</div>`).join(""):"<span class='hint'>No active allocations.</span>";
}
$("allocate").onclick=async()=>{try{const d=await post("/api/memory/allocate",{pid:$("memPid").value.trim(),size:+$("memSize").value});showMessage($("memMessage"),d.message);refreshMemory();}catch(e){showMessage($("memMessage"),e.message,true);}};
$("freeMemory").onclick=async()=>{try{const r=await fetch("/api/memory/free",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({pid:$("memPid").value.trim()})});const d=await r.json();if(!r.ok)throw new Error(d.message);showMessage($("memMessage"),d.message);refreshMemory();}catch(e){showMessage($("memMessage"),e.message,true);}};
function parseVector(s){return s.split(",").map(x=>Number(x.trim()));}
function parseMatrix(s){return s.trim().split(";").map(row=>parseVector(row));}
$("checkDeadlock").onclick=async()=>{
  try{const d=await post("/api/deadlock",{available:parseVector($("available").value),allocation:parseMatrix($("allocation").value),maximum:parseMatrix($("maximum").value)});showMessage($("deadlockResult"),d.message+(d.safe?" Safe sequence: "+d.sequence.join(" → "):""));$("deadlockResult").classList.toggle("error",!d.safe);}
  catch(e){showMessage($("deadlockResult"),e.message,true);}
};
renderProcesses();refreshMemory();
