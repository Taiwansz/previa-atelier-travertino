/* Com Playwright instalado, use node scripts/check_responsive.cjs URL. Somente leitura. */
const assert = require('node:assert/strict');
const widths = [[320,568],[360,800],[375,667],[390,844],[412,915],[430,932],
  [768,1024],[960,640],[1024,768],[1280,720],[1440,900],[1920,1080]];
const frame = () => new Promise(done => requestAnimationFrame(() => requestAnimationFrame(() => done())));

async function check(page, mode = 'normal') {
  await page.evaluate(() => document.fonts.ready);
  const {width, height} = page.viewportSize();
  const small = width <= 960;
  const first = await page.evaluate(() => {
    const rect = s => document.querySelector(s).getBoundingClientRect();
    const header = rect('.site-header__pill');
    const fields = ['.hero__eyebrow','.hero__brand-word','.hero__subtitle','#hero-whatsapp-cta'];
    return {
      visible: fields.every(s => {
        const r = rect(s);
        return r.top >= header.bottom && r.bottom <= innerHeight && r.left >= 0 && r.right <= innerWidth && r.height > 0;
      }),
      body: fields.map(s => document.querySelector(s).innerText.trim()).join(' '),
      bottom: Math.round(rect(fields[3]).bottom),
      overflow: document.documentElement.scrollWidth - innerWidth,
      tag: document.querySelector('meta[name="robots"]').content,
      review: rect('#toggle-revisao').width,
      motion: document.documentElement.classList.contains('motion-ready'),
      links: [...document.querySelectorAll('a[href*="wa.me"]')].every(a => a.href.startsWith('https://wa.me/5519989130930?'))
    };
  });
  assert.equal(first.overflow, 0);
  assert(first.visible && first.links && !first.review, JSON.stringify(first));
  assert.match(first.body,/Indaiatuba.*Gih Alves Estética avançada e laser Agendar pelo WhatsApp/is);
  assert.equal(first.tag,'noindex, nofollow, noarchive, nosnippet');
  if (mode === 'reduce') assert(!first.motion);
  if (small) {
    await page.click('#menu-toggle');
    assert(await page.locator('#mobile-sticky-cta').isVisible());
    assert(await page.locator('#mobile-drawer').isVisible());
    await page.keyboard.press('Escape');
    assert(await page.locator('#mobile-drawer').isHidden());
  }
  // Confirma que o centro da ação é atingível, inclusive na troca entre seções.
  const scan = await page.evaluate(async () => {
    const tick = () => new Promise(resolve => requestAnimationFrame(() => requestAnimationFrame(() => resolve())));
    const targets = [...document.querySelectorAll('a[href^="https://wa.me/"]')].filter(a => /WhatsApp/i.test(a.textContent));
    const sections = [...document.querySelectorAll('section[id],footer')];
    const max = document.documentElement.scrollHeight - innerHeight;
    const points = new Set([0,max]);
    for (let y = 0; y < max; y += 64) points.add(y);
    const header = document.querySelector('.site-header__pill');
    for (const link of targets.filter(link => !link.closest('header') && link.offsetWidth)) {
      const r = link.getBoundingClientRect();
      for (const d of [-2,2]) {
        points.add(Math.round(r.top - header.getBoundingClientRect().bottom - 2 + d));
        points.add(Math.round(r.bottom - innerHeight + 12 + d));
      }
    }
    let gaps = [], count = 0, sectionsSeen = {}, overflow = 0;
    for (const y of [...points].sort((a,b) => a-b)) {
      if (y < 0 || y > max) continue;
      scrollTo(0,y);
      await tick();
      const hit = targets.some(a => {
        const r = a.getBoundingClientRect();
        if (r.width <= 0 || r.left < 0 || r.right > innerWidth || r.bottom > innerHeight ||
            r.top < (a.closest('header') ? 0 : header.getBoundingClientRect().bottom)) return false;
        return a.contains(document.elementFromPoint(r.left+r.width/2,r.top+r.height/2));
      });
      if (!hit) gaps.push(y);
      for (const el of sections) {
        const r = el.getBoundingClientRect();
        if (r.top < innerHeight && r.bottom > header.getBoundingClientRect().bottom)
          sectionsSeen[el.id] = (sectionsSeen[el.id] || 0)+1;
      }
      overflow = Math.max(overflow,document.documentElement.scrollWidth-innerWidth);
      count++;
    }
    return {count, gaps, sectionsSeen, overflow};
  });
  assert.deepEqual(scan.gaps, []);
  assert.equal(Object.keys(scan.sectionsSeen).length,6);
  assert.equal(scan.overflow,0);

  for (let i of [1,2,0]) {
    const step = page.locator('.step-btn').nth(i);
    await step.evaluate(el => el.scrollIntoView({block:'center'}));
    await page.evaluate(frame);
    await step.click();
    assert.equal(await page.locator('#method-stage-label').textContent(), await step.getAttribute('data-step-label'));
    assert(await page.locator('.method-media picture').nth(i).evaluate(el=>el.classList.contains('is-active')));
  }

  let jump = 0;
  const order = small ? [0,1,2,3,4,5,6,6,0,0] : [1,2,3,4,5,6,6,0,0];
  for (const i of order) {
    const button = page.locator('.proc-trigger').nth(i);
    await button.evaluate(el => el.scrollIntoView({block:'center'}));
    await page.evaluate(frame);
    const before = await button.boundingBox();
    const closing = await button.getAttribute('aria-expanded') === 'true';
    if (page.viewportSize().width < 960) await button.tap();
    else await button.click();
    await page.evaluate(frame);
    jump = Math.max(jump, Math.abs(before.y - (await button.boundingBox()).y));
    assert.equal(await page.locator('.proc-panel:visible').count(),closing ? 0 : 1);
    assert.equal(await button.getAttribute('aria-expanded'),String(!closing));
    assert.equal(await page.evaluate(()=>document.documentElement.scrollWidth-innerWidth),0);
    if (!closing && small) {
      await page.locator('#proc-panel-'+i+' img').evaluate(img => img.decode());
      assert(await button.locator('.proc-thumb img').evaluate(img => img.naturalWidth > 0));
    }
  }
  assert(jump <= 1, 'deslocamento: '+jump);
  return {width,height,mode,cta:first.bottom,scan,jump};
}

module.exports = {check,widths};
if (require.main === module) (async () => {
  const {chromium} = require('playwright');
  const url = process.argv[2];
  assert(url,'Informe a URL de teste');
  const browser = await chromium.launch();
  try {
    for (const [width,height,mode='normal'] of [...widths,[320,568,'blocked'],[390,844,'reduce'],[1440,900,'blocked']]) {
      const page = await browser.newPage({viewport:{width,height},isMobile:width<960,hasTouch:width<960,
        reducedMotion:mode==='reduce'?'reduce':'no-preference'});
      const errors = [];
      page.on('pageerror',err=>errors.push(err.message));
      if(mode==='blocked') await page.route('**/*',r => new URL(r.request().url()).origin === new URL(url).origin ? r.continue() : r.abort());
      await page.goto(url);
      console.log(await check(page,mode));
      assert.deepEqual(errors,[]);
      await page.close();
    }
  } finally { await browser.close(); }
})().catch(err=>{console.error(err);process.exitCode=1;});
