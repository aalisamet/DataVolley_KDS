const {chromium}=require('playwright'), assert=require('node:assert');
(async()=>{
const browser=await chromium.launch({executablePath:process.env.CHROME || '/usr/bin/google-chrome',chromiumSandbox:true});
try {
for(const width of [390,1366]){
 const page=await browser.newPage({viewport:{width,height:844}});
 page.setDefaultTimeout(8000);
 page.on('pageerror',e=>console.error(e));
 await page.goto(require('node:url').pathToFileURL(__dirname+'/../../Reports/V2-Prototip.html').href);
 for(const b of await page.locator('button').all()){
   await b.focus();await page.keyboard.press('Enter');
   assert((await page.locator('output').allTextContents()).includes(await b.getAttribute('data-note')));
 }
 assert(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth));
 console.log(width,'prototype PASS');
 await page.goto(process.argv[2] || 'http://127.0.0.1:8090');
 await page.waitForFunction(()=>document.querySelector('#status').textContent.includes('tamamlandı'));
 const click=async selector=>{await page.locator(selector).first().focus();await page.keyboard.press('Enter')};
 const fits=async()=>assert(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth));
 await fits();
 await click('#advice button:text-is("#65")');
 assert((await page.innerText('#moment')).includes('#65 '));
 await click('#alerts button:has-text("#66 ")');
 await click('[data-side=AWAY]');
 assert((await page.innerText('#advice .chance')).includes('#66'));
 await click('#historyNav');
 await click('#settings');
 assert.equal(await page.locator('#pilot option').count(),0);
 await page.selectOption('#archiveFilter','US-98');
 assert.equal(await page.locator('#pilot option').count(),22);
 await click('#browsePlayers');
 assert.equal(await page.locator('#athlete option').count(),16);
 assert.equal(await page.locator('#profileRows tr').count(),22);
 await fits();
 await page.locator('#through').fill('2019-12-14');
 await page.locator('#through').press('Tab');
 assert.equal(await page.locator('#profileRows tr').count(),21);
 await click('#profileRows td:last-child button');
 await page.waitForFunction(()=>document.querySelector('#status').textContent.includes('tamamlandı · Arşiv'));
 assert.equal(await page.inputValue('#club'),'US-98');
 await fits();
 await page.selectOption('#historyRotation','5');
 assert((await page.innerText('#historyMetrics')).includes('22 / 234'));
 await click('[data-zone="5"]');
 assert.equal(await page.locator('#regionRefs button').count(),17);
 assert((await page.innerText('[data-zone="3"]')).includes('Az veri'));
 await fits();
 await click('#regionRefs button');
 await page.waitForFunction(()=>document.querySelector('#status').textContent.includes('tamamlandı · Arşiv'));
 await fits();
 console.log(width,'live PASS');
 await page.close();
}
}finally{await browser.close()}
})()
