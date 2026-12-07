// Regenerate the report figures from the committed aggregate results.
// Usage: node scripts/render_report.mjs
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
function renderFigures(metrics,dailyCSV,topicsCSV){
  const W=1040, bg="#F7F9FC", ink="#16253A", muted="#52647A", grid="#DCE4EF", paper="#FFFFFF", navy="#183654", teal="#007D88", orange="#B65B27", blue="#4267AC", gray="#91A2B6";
  const games=["Apex Legends","Counter-Strike 2","PUBG"], color={"Apex Legends":blue,"Counter-Strike 2":orange,"PUBG":teal};
  const e=s=>String(s).replace(/&/g,"&amp;").replace(/</g,"&lt;").replace(/>/g,"&gt;").replace(/"/g,"&quot;");
  const tx=(x,y,s,o={})=>`<text x="${x}" y="${y}" font-family="Arial, Helvetica, sans-serif" font-size="${o.size||16}" font-weight="${o.weight||400}" fill="${o.fill||ink}" text-anchor="${o.anchor||"start"}">${e(s)}</text>`;
  const rect=(x,y,w,h,fill=paper,stroke="none",r=8)=>`<rect x="${x}" y="${y}" width="${w}" height="${h}" rx="${r}" fill="${fill}" stroke="${stroke}"/>`;
  const ln=(x1,y1,x2,y2,stroke=grid,sw=1,dash="")=>`<line x1="${x1}" y1="${y1}" x2="${x2}" y2="${y2}" stroke="${stroke}" stroke-width="${sw}"${dash?` stroke-dasharray="${dash}"`:""}/>`;
  const path=(d,c,sw=2.5)=>`<path d="${d}" fill="none" stroke="${c}" stroke-width="${sw}" stroke-linecap="round" stroke-linejoin="round"/>`;
  const dot=(x,y,c,r=3.5)=>`<circle cx="${x}" cy="${y}" r="${r}" fill="${c}"/>`;
  const header=(n,t,sub)=>tx(36,35,`GAMEPULSE  /  ${n}`,{size:13,weight:700,fill:teal})+tx(36,70,t,{size:27,weight:700})+tx(36,96,sub,{size:15,fill:muted});
  const footer=(y,s)=>ln(36,y-20,W-36,y-20)+tx(36,y,s,{size:13,fill:muted});
  const wrap=(h,title,desc,body)=>`<svg xmlns="http://www.w3.org/2000/svg" width="${W}" height="${h}" viewBox="0 0 ${W} ${h}" role="img"><title>${e(title)}</title><desc>${e(desc)}</desc>${rect(0,0,W,h,bg,"none",16)}${body}</svg>\n`;
  const legend=(x,y,items)=>items.map(([name,c],i)=>ln(x+i*198,y-5,x+i*198+22,y-5,c,4)+tx(x+i*198+30,y,name,{size:14,fill:muted})).join("");
  const arrow=(x1,y1,x2,y2)=>ln(x1,y1,x2,y2,gray,2)+`<path d="M${x2-7} ${y2-4} L${x2} ${y2} L${x2-7} ${y2+4}" fill="none" stroke="${gray}" stroke-width="2"/>`;
  const arrD=(x,y1,y2)=>ln(x,y1,x,y2,gray,2)+`<path d="M${x-4} ${y2-7} L${x} ${y2} L${x+4} ${y2-7}" fill="none" stroke="${gray}" stroke-width="2"/>`;
  const card=(x,y,w,h,head,lines,c=navy)=>rect(x,y,w,h,paper,grid,10)+rect(x,y,5,h,c,"none",2)+tx(x+15,y+25,head,{size:17,weight:700})+lines.map((s,i)=>tx(x+15,y+49+i*21,s,{size:14,fill:muted})).join("");
  let a=header("01 / SYSTEM DESIGN","From public reviews to product decisions","A reproducible Python and SQL workflow with explicit evaluation boundaries.");
  a+=tx(36,130,"01  DATA SOURCES",{size:12,weight:700,fill:teal})+tx(276,130,"02  INGESTION & STORAGE",{size:12,weight:700,fill:teal})+tx(544,130,"03  ANALYTICS",{size:12,weight:700,fill:teal})+tx(810,130,"04  DELIVERY",{size:12,weight:700,fill:teal});
  a+=card(36,146,205,94,"Historical archive",["Pinned revision","20,553 reviews"],teal)+card(36,256,205,94,"Steam API",["Optional live ingestion","Retries / throttling"],gray);
  a+=card(276,146,232,94,"Validate & normalize",["Schema / timestamps","Deduplicate review IDs"])+card(276,256,232,94,"DuckDB warehouse",["SQL aggregation","Daily product metrics"],teal);
  a+=arrow(241,193,276,193)+path("M241 303 H258 V217 H276",gray,2)+`<path d="M269 213 L276 217 L269 221" fill="none" stroke="${gray}" stroke-width="2"/>`+arrD(392,240,256);
  a+=card(544,146,230,83,"Product analytics",["Recommendation rate","Keyword themes"],blue)+card(544,241,230,83,"Predictive models",["TF-IDF + logistic regression","Ridge vs persistence"],teal)+card(544,336,230,83,"Experiment design",["Release comparison","Power / sample size"],orange);
  a+=path("M508 303 H526 V187 H544 M526 282 H544 M526 377 H544",gray,2);
  for (const y of [187,282,377])a+=`<path d="M537 ${y-4} L544 ${y} L537 ${y+4}" fill="none" stroke="${gray}" stroke-width="2"/>`;
  a+=card(810,194,194,105,"Decision support",["Figures / findings","Machine-readable metrics","Read-only FastAPI"],teal);
  a+=path("M774 187 H792 V246 H810 M774 282 H792 V246 M774 377 H792 V246",gray,2)+`<path d="M803 242 L810 246 L803 250" fill="none" stroke="${gray}" stroke-width="2"/>`;
  a+=rect(36,449,968,43,"#E7EFF7","none",8)+tx(51,476,"QUALITY GATES",{size:13,weight:700,fill:navy})+tx(191,476,"Source provenance  /  Unit tests  /  Chronological splits  /  Baseline comparison",{size:15,fill:navy});
  const out={"pipeline.svg":wrap(514,"GamePulse pipeline","Two data sources feed validation, DuckDB, analytics, predictive models, experiment design and decision support.",a)};
  const csv=s=>{const [h,...r]=s.trim().split(/\r?\n/);const names=h.split(",");return r.map(l=>Object.fromEntries(l.split(",").map((v,i)=>[names[i],v])));};
  const ds=csv(dailyCSV), ts=csv(topicsCSV);
  const day=86400000, start=Date.parse("2023-07-03T00:00:00Z"), end=Date.parse("2024-06-24T00:00:00Z"), count=Math.round((end-start)/(7*day));
  const weeks=Object.fromEntries(games.map(g=>[g,Array.from({length:count},()=>({n:0,k:0}))]));
  for(const d of ds){const i=Math.floor((Date.parse(d.day+"T00:00:00Z")-start)/(7*day));if(i>=0&&i<count&&weeks[d.game]){weeks[d.game][i].n+=Number(d.reviews);weeks[d.game][i].k+=Number(d.positive_reviews);}}
  const x0=102,x1=990,pw=x1-x0, X=i=>x0+(i+.5)*pw/count;
  let b=header("02 / MARKET SIGNALS","Weekly player recommendation trends","Common observation window: 3 Jul 2023 to 23 Jun 2024 (complete calendar weeks).");
  b+=legend(102,128,games.map(g=>[g,color[g]]));
  const y0=171,y1=353,Y=v=>y1-v*(y1-y0)/100;
  b+=rect(36,146,968,237,paper,grid,10)+tx(52,164,"POSITIVE REVIEWS (%)",{size:12,weight:700,fill:muted});
  for(const t of [0,25,50,75,100]){b+=ln(x0,Y(t),x1,Y(t))+tx(x0-10,Y(t)+5,t+"%",{size:13,fill:muted,anchor:"end"});}
  const launch=(Date.parse("2023-09-27T00:00:00Z")-start)/(7*day);const lx=x0+launch*pw/count;
  b+=ln(lx,y0,lx,y1,orange,1.4,"5 5")+tx(lx+8,y0+14,"CS2 launch",{size:12,weight:700,fill:orange});
  for(const g of games){let p="",last=false;for(let i=0;i<count;i++){const w=weeks[g][i];if(w.n<10){last=false;continue;}p+=`${last?"L":"M"}${X(i).toFixed(2)} ${Y(w.k/w.n*100).toFixed(2)} `;last=true;}b+=path(p,color[g]);for(let i=0;i<count;i++){const w=weeks[g][i];if(w.n>=10)b+=dot(X(i),Y(w.k/w.n*100),color[g],2);}}
  const by0=435,by1=590, maxN=Math.max(...games.flatMap(g=>weeks[g].map(w=>w.n))), top=Math.max(100,10**Math.ceil(Math.log10(maxN)));
  const YN=v=>by1-Math.log10(1+v)/Math.log10(1+top)*(by1-by0);
  b+=rect(36,404,968,232,paper,grid,10)+tx(52,424,"OBSERVED REVIEWS / WEEK (LOG SCALE, LOG10(1 + N))",{size:12,weight:700,fill:muted});
  const ticks=[0,10,100,1000,10000].filter(t=>t<=top);
  for(const t of ticks)b+=ln(x0,YN(t),x1,YN(t))+tx(x0-10,YN(t)+5,String(t),{size:13,fill:muted,anchor:"end"});
  b+=ln(lx,by0,lx,by1,orange,1.4,"5 5");
  for(const g of games){b+=path(weeks[g].map((w,i)=>`${i?"L":"M"}${X(i).toFixed(2)} ${YN(w.n).toFixed(2)}`).join(" "),color[g],2);}
  for(let i=0;i<count;i+=8){const date=new Date(start+i*7*day);const label=date.toISOString().slice(5,10);b+=tx(X(i),615,label,{size:13,anchor:"middle",fill:muted});}
  b+=footer(675,"Rates are review-weighted; gaps denote weeks with fewer than 10 reviews. Counts are not active-player counts.");
  out["weekly-trends.svg"]=wrap(694,"Weekly review trends and volumes","Weekly positive review share and log-scaled review counts across the common observation period.",b);
  let c=header("03 / PLAYER INTELLIGENCE","Which issues dominate negative feedback?","Share of negative reviews matching each of four English keyword categories.");
  c+=legend(185,132,games.map(g=>[g,color[g]]));
  const left=192,right=963,bw=right-left,max=40;
  c+=rect(36,150,968,390,paper,grid,10);
  for(let t=0;t<=40;t+=10){const x=left+bw*t/max;c+=ln(x,170,x,504)+tx(x,524,t+"%",{size:13,anchor:"middle",fill:muted});}
  for(const [i,t] of ["cheating","performance","matchmaking","balance"].entries()){const base=180+82*i;c+=tx(56,base+30,t[0].toUpperCase()+t.slice(1),{size:17,weight:700});for(const [j,g] of games.entries()){const row=ts.find(r=>r.game===g&&r.topic===t);if(!row)continue;const v=100*Number(row.rate);const y=base+j*20;c+=rect(left,y,bw*v/max,13,color[g],"none",3)+tx(left+bw*v/max+8,y+12,v.toFixed(1)+"%",{size:13,weight:700,fill:color[g]});}}
  c+=footer(581,"Keyword categories overlap; language is not recorded. Matches are signals for further investigation, not verified labels.");
  out["feedback-topics.svg"]=wrap(600,"Negative feedback themes","Cheating, performance, matchmaking and balance keyword rates grouped by game.",c);
  let m=header("04 / MODEL EVALUATION","Benchmark predictive models against simple baselines","Chronological holdouts, with no future features in one-step forecasting.");
  m+=rect(36,124,449,302,paper,grid,10)+rect(505,124,499,302,paper,grid,10);
  m+=tx(54,154,"Recommendation classification",{size:19,weight:700})+tx(54,177,"Macro F1  /  higher is better",{size:14,fill:muted});
  const model=metrics.text_classifier, Xf=v=>54+392*v;
  for(const [j,[name,v,co]] of [["TF-IDF + logistic regression",model.macro_f1,teal],["Majority baseline",model.majority_macro_f1,gray]].entries()){const y=204+j*71;m+=tx(54,y,name,{size:15,weight:700})+rect(54,y+9,392,20,"#E9EEF4","none",4)+rect(54,y+9,392*v,20,co,"none",4)+tx(446,y,v.toFixed(3),{size:16,weight:700,anchor:"end",fill:co===gray?muted:co});}
  m+=tx(54,375,`${model.train.toLocaleString("en-US")} training / ${model.test.toLocaleString("en-US")} test reviews`,{size:14,fill:muted})+tx(54,398,`Balanced accuracy: ${(model.balanced_accuracy*100).toFixed(1)}%`,{size:14,fill:muted});
  m+=tx(523,154,"Next-day recommendation forecast",{size:19,weight:700})+tx(523,177,"MAE in percentage points  /  lower is better",{size:14,fill:muted});
  m+=rect(523,193,14,10,teal,"none",2)+tx(543,203,"Ridge",{size:13,fill:muted})+rect(624,193,14,10,gray,"none",2)+tx(644,203,"Persistence",{size:13,fill:muted});
  const mf=metrics.forecast, fw=280, fl=650, cap=30;
  for(const [i,g] of games.entries()){const r=mf.find(q=>q.game===g);if(!r)continue;const y=226+56*i;const name=g==="Counter-Strike 2"?"CS2":g;m+=tx(523,y+18,name,{size:14,weight:700});for(const [j,[value,co]] of [[r.ridge_mae*100,teal],[r.naive_mae*100,gray]].entries()){const z=y+j*19;m+=rect(fl,z,fw*value/cap,13,co,"none",3)+tx(fl+fw*value/cap+6,z+12,value.toFixed(2),{size:12,fill:muted});}}
  m+=tx(523,408,"Ridge wins for PUBG only.",{size:14,weight:700,fill:teal});
  m+=footer(469,"Forecasts use observed lags; NLP removes test texts appearing verbatim in training. No random split.");
  out["model-benchmarks.svg"]=wrap(489,"Model benchmark results","Macro F1 for TF-IDF and logistic regression compared to majority baseline; Ridge forecasting MAE compared to persistence by game.",m);
  const ev=metrics.event_study;
  let v=header("05 / RELEASE ANALYSIS","Counter-Strike 2 launch: a feedback discontinuity","14-day windows around 27 September 2023; observed association, not a causal estimate.");
  v+=rect(36,124,604,278,paper,grid,10)+rect(660,124,344,278,paper,grid,10);
  const xl=107,xr=607,yb=347,yt=176, scale=p=>yb-p*(yb-yt);
  for(const t of [0,.25,.5,.75,1])v+=ln(xl,scale(t),xr,scale(t))+tx(xl-10,scale(t)+4,Math.round(t*100)+"%",{size:12,anchor:"end",fill:muted});
  for(const [i,[lab,p,n,co]] of [["Before",ev.before_rate,ev.before_n,blue],["After",ev.after_rate,ev.after_n,orange]].entries()){const x=190+237*i;v+=rect(x,scale(p),94,yb-scale(p),co,"none",5)+tx(x+47,scale(p)-12,(p*100).toFixed(1)+"%",{size:21,weight:700,fill:co,anchor:"middle"})+tx(x+47,370,lab,{size:16,weight:700,anchor:"middle"})+tx(x+47,389,`${n.toLocaleString("en-US")} reviews`,{size:13,fill:muted,anchor:"middle"});}
  v+=tx(681,157,"OBSERVED CHANGE",{size:13,weight:700,fill:muted})+tx(681,214,(ev.difference*100).toFixed(2)+" pp",{size:43,weight:700,fill:orange})+tx(681,255,"Interpretation",{size:17,weight:700})+tx(681,281,"Review volume changed sharply.",{size:15,fill:muted})+tx(681,305,"Selection effects and external",{size:15,fill:muted})+tx(681,326,"events can confound the contrast.",{size:15,fill:muted})+tx(681,364,"Next: validate with telemetry.",{size:15,weight:700,fill:teal});
  v+=footer(444,"Pre/post rates are based on different self-selected review samples; random assignment is unavailable.");
  out["release-analysis.svg"]=wrap(464,"Counter-Strike 2 release analysis","Positive recommendations before and after the CS2 launch, including sample sizes and a non-causal warning.",v);
  return out;
}
const root=path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const read=name=>fs.readFileSync(path.join(root,'docs/results',name),'utf8');
const files=renderFigures(JSON.parse(read('metrics.json')),read('daily.csv'),read('topics.csv'));
const dir=path.join(root,'docs/figures');
fs.mkdirSync(dir,{recursive:true});
for(const [name,svg] of Object.entries(files)) fs.writeFileSync(path.join(dir,name),svg);
console.log('Generated '+Object.keys(files).length+' report figures.');
