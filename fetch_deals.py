<!DOCTYPE html><html lang="mr"><head><meta charset="UTF-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Bulk / Block Deals</title><style>
body{font-family:Arial;background:#F4F6F9;margin:0;padding:8px}
h1{text-align:center;color:#0F2A44;font-size:21px}
.tabs{display:flex;gap:5px}.tabs button{flex:1;padding:12px 2px;border:0;border-radius:9px;background:#DCE6F2;font-weight:bold;font-size:13px}
.tabs button.active{background:#0F2A44;color:#fff}
table{width:100%;border-collapse:collapse;background:#fff;font-size:13px;margin-top:10px}
th{background:#0F2A44;color:#fff;padding:10px 2px}td{padding:9px 2px;border-bottom:1px solid #ddd;text-align:center}
.buyrow{background:#E6F7E6}.sellrow{background:#FDECEC}.buy{color:green;font-weight:bold}.sell{color:red;font-weight:bold}
.card{background:#fff;border-radius:12px;padding:14px;margin:10px 0;border-left:8px solid green}
.card.sellcard{border-left-color:red}.line{display:flex;justify-content:space-between;padding:7px 0;border-bottom:1px solid #eee}
input{padding:11px;border-radius:8px;border:1px solid #999;width:93%;margin:10px 0}
</style></head><body>
<h1>Bulk / Block Deals</h1>
<div class="tabs">
<button id="b1" class="active" onclick="tab(1)">Manual</button>
<button id="b2" onclick="tab(2)">FPI Net</button>
<button id="b3" onclick="tab(3)">Open Market</button>
</div>
<input id="q" placeholder="Stock shodha" oninput="show()">
<div id="out">Loading...</div>
<script>
let DATA=[],TAB=1;
fetch("data/deals.json").then(r=>r.json()).then(d=>{DATA=d;show()});
function tab(n){TAB=n;[1,2,3].forEach(i=>document.getElementById("b"+i).className=i==n?"active":"");show()}
function pct(s,t){return t?Math.abs(s/t*100).toFixed(2)+"%":"--%"}
function show(){
 let q=document.getElementById("q").value.toLowerCase();
 let list=DATA.filter(x=>x.symbol.toLowerCase().includes(q));
 if(TAB==1){
  document.getElementById("out").innerHTML=`<table><tr><th>Date</th><th>Stock</th><th>Buy/Sell</th><th>Shares</th><th>%</th></tr>`+
  list.map(x=>`<tr class="${x.side=="BUY"?"buyrow":"sellrow"}"><td>${x.date}</td><td><b>${x.symbol}</b></td><td>${x.side=="BUY"?"🟢 Buy":"🔴 Sell"}</td><td>${x.qty.toLocaleString("en-IN")}</td><td>${pct(x.qty,x.total_shares)}</td></tr>`).join("")+"</table>";
 }
 if(TAB==2){
  let fpi=list.filter(x=>x.is_fpi),m={};
  fpi.forEach(x=>{
   if(!m[x.symbol])m[x.symbol]={date:x.date,s:x.symbol,f:x.fpi_name,bq:0,sq:0,total:x.total_shares||0};
   if(x.side=="BUY")m[x.symbol].bq+=x.qty;else m[x.symbol].sq+=x.qty;
  });
  let arr=Object.values(m);
  document.getElementById("out").innerHTML=arr.length?arr.map(x=>{
   let net=x.bq-x.sq,buy=net>=0;
   return `<div class="card ${buy?"":"sellcard"}"><b style="font-size:18px">${x.s}</b><br><small>${x.date} | FPI: ${x.f}</small>
   <div class="line"><span>🟢 Ghetale</span><b class="buy">${x.bq.toLocaleString("en-IN")} (${pct(x.bq,x.total)})</b></div>
   <div class="line"><span>🔴 Vikale</span><b class="sell">${x.sq.toLocaleString("en-IN")} (${pct(x.sq,x.total)})</b></div>
   <div style="padding-top:10px" class="${buy?"buy":"sell"}">${buy?"✅ NET BUYING":"❌ NET SELLING"} : ${buy?"+":""}${net.toLocaleString("en-IN")} shares (${pct(net,x.total)})</div></div>`
  }).join(""):"<div class='card'>FPI deal nahi</div>";
 }
 if(TAB==3)document.getElementById("out").innerHTML="<div class='card'><b>Open Market</b><p>He pudhe add karu.</p></div>";
}
</script></body></html>
