// node projects/characters/sani/render.js <out.png> [query]   -> renders sheet.html at 1920x1080
const http=require('http'),fs=require('fs'),path=require('path'),{chromium}=require('playwright');
const root=path.resolve(__dirname,'../../..'),T={'.js':'text/javascript','.html':'text/html','.ttf':'font/ttf'};
(async()=>{const s=http.createServer((q,r)=>{const f=path.join(root,decodeURIComponent(q.url.split('?')[0]));if(!f.startsWith(root)||!fs.existsSync(f)){r.writeHead(404);return r.end();}r.writeHead(200,{'content-type':T[path.extname(f)]||'application/octet-stream'});fs.createReadStream(f).pipe(r);}).listen(0);
const b=await chromium.launch({args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']}),p=await b.newPage({viewport:{width:1920,height:1080}});p.on('console',m=>console.log(m.text()));p.on('pageerror',e=>console.log('ERR',e.message));
await p.goto(`http://127.0.0.1:${s.address().port}/projects/characters/sani/sheet.html?${process.argv[3]||''}`);await p.waitForFunction('window.ready',null,{timeout:150000});await p.screenshot({path:process.argv[2]});await b.close();s.close();})().catch(e=>{console.error(e.message);process.exit(1)});
