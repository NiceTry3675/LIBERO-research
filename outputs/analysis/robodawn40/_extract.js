const sleep=ms=>new Promise(r=>setTimeout(r,ms));
await sleep(2500);
let t=document.querySelector('main')?.innerText||'';
for(let k=0;k<8&&!(t.includes('Agent trace')&&/\n\d\d\n[a-z_ ]+\n\d+:\d\d\n/.test(t));k++){await sleep(1500);t=document.querySelector('main')?.innerText||'';}
const hs=t.indexOf('Gemini 3.8 Flash · RoboTwin');
const head=t.slice(hs,t.indexOf('Head camera',hs)).trim();
let tr=t.slice(t.indexOf('Agent trace'));
tr=tr.replace(/↳ TOOL INVOCATION\nRECORDED\nexecute\(\{ commands: \[[\s\S]*?\] \}\)\n/g,'')
 .replace(/Inspect the prompt, reply and execution of this turn\n?/g,'')
 .replace(/\n(\d\d)\n([a-z_ ]+)\n\d+:\d\d\n([A-Z ]+)\n/g,(m,n,k,l)=>'\n#T'+n+(k==='execute'&&/RETURNED|DECISION/.test(l)?' ':' ['+k+'/'+l+'] '))
 .replace(/\n{2,}/g,'\n');
const cut=tr.search(/Preparing tool call|Paused · explore the trace|Replay of the benchmark/);
if(cut>0) tr=tr.slice(0,cut);
const d=[...document.querySelectorAll('details')].find(x=>/All turns/.test(x.innerText));
let lastCmd='';
if(d){d.open=true;await sleep(800);const lines=d.innerText.trim().split('\n');lastCmd=lines.slice(-4).join(' | ');}
const turnsRendered=(tr.match(/#T\d\d /g)||[]).length;
`${head}\nTURNS_RENDERED=${turnsRendered}\n${tr}\nLAST_TURN_COMMANDS: ${lastCmd}`
