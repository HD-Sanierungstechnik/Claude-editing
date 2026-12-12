// node capture.js stills t1,t2,...  |  node capture.js video out.mp4 [fps] [dur]
const {chromium}=require('playwright');const {spawn}=require('child_process');const fs=require('fs');
(async()=>{
 const mode=process.argv[2];
 const b=await chromium.launch({args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']});
 const p=await b.newPage({viewport:{width:1080,height:1920},deviceScaleFactor:1});
 p.on('console',m=>{if(m.type()==='error')console.log('ERR',m.text())});p.on('pageerror',e=>console.log('PAGEERR',e.message));
 await p.goto('http://localhost:8765/index.html');await p.waitForFunction(()=>window.ready);await p.evaluate(()=>window.ready);
 if(mode==='stills'){fs.mkdirSync('stills',{recursive:true});
  for(const t of process.argv[3].split(',').map(Number)){await p.evaluate(t=>window.renderFrame(t),t);await p.screenshot({path:`stills/${t.toFixed(2)}.jpg`,type:'jpeg',quality:85});}
 } else {
  const out=process.argv[3],fps=+(process.argv[4]||30),dur=+(process.argv[5]||26);const N=Math.round(fps*dur);
  const ff=spawn('ffmpeg',['-y','-v','error','-f','image2pipe','-framerate',String(fps),'-c:v','mjpeg','-i','-','-c:v','libx264','-preset','medium','-crf','16','-pix_fmt','yuv420p','-r',String(fps),out],{stdio:['pipe','inherit','inherit']});
  const t0=Date.now();
  for(let i=0;i<N;i++){await p.evaluate(t=>window.renderFrame(t),i/fps);const buf=await p.screenshot({type:'jpeg',quality:96});
   if(!ff.stdin.write(buf))await new Promise(r=>ff.stdin.once('drain',r));
   if(i%60==0)console.log(`frame ${i}/${N} ${((Date.now()-t0)/1000).toFixed(0)}s`);}
  ff.stdin.end();await new Promise(r=>ff.on('close',r));
 }
 await b.close();
})();
