// Makes the 1200x630 social cards in media/og/ (run: node scripts/og-images.cjs, needs Playwright).
const {chromium}=require('playwright');const fs=require('fs');
const R=process.cwd()+'/';
const wm=fs.readFileSync(R+'docs/assets/brand/wordmark-white.svg','utf8');
const P={con:['The Shopping Agent on Your Side','foyu.ai','linear-gradient(135deg,#712150 0%,#D9467A 55%,#F0A23A 100%)',''],
mer:['Sell to Shopping Agents, on Your Terms','foyu.ai/business/merchants','linear-gradient(135deg,#004466 0%,#8A67C2 55%,#F2925C 100%)','Agentic Mini-Store'],
par:['Keep Your Customers When Agents Shop','foyu.ai/business/partners','linear-gradient(135deg,#004466 0%,#8A67C2 55%,#F2925C 100%)','Agentic Mini-Program'],
dev:['Build Commerce Agents People Can Trust','foyu.ai/business/developers','linear-gradient(135deg,#004466 0%,#8A67C2 55%,#F2925C 100%)','Agentic Dev Platform']};
(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1200,height:630}});
for(const[k,[h,u,g,t]]of Object.entries(P)){
await p.setContent(`<html><head><link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Instrument+Sans:wdth,wght@75..100,400..700&display=block"><style>
body{margin:0;width:1200px;height:630px;background:${g};font-family:'Instrument Sans';color:#fff;display:flex;flex-direction:column;justify-content:space-between;padding:72px 80px;box-sizing:border-box}
.wm svg{height:110px;width:auto;margin:-26px 0 -26px -26px;display:block}.tag{font-size:26px;font-weight:550;letter-spacing:.01em;opacity:.92;margin-top:28px}
h1{font-size:78px;line-height:1.02;letter-spacing:-.025em;font-weight:640;font-stretch:92%;margin:0;max-width:980px;text-wrap:balance}
.u{font-size:28px;font-weight:550;opacity:.9}</style></head><body><div><div class="wm">${wm}</div><div class="tag">${t}</div></div><h1>${h}</h1><div class="u">${u}</div></body></html>`,{waitUntil:'networkidle'});
await p.evaluate(()=>document.fonts.ready);
await p.screenshot({path:R+`media/og/${k}.jpg`,type:"jpeg",quality:88});}
await b.close()})();
