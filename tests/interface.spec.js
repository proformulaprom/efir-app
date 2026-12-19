const {test,expect}=require('@playwright/test');
const glyphs=["<circle cx=\"12\" cy=\"12\" r=\"10\"/><path d=\"M12 16v-4M12 8h.01\"/>","<path d=\"M10 2h4l1 3 3 1 3-1 2 4-2 2v2l2 2-2 4-3-1-3 1-1 3h-4l-1-3-3-1-3 1-2-4 2-2v-2L1 9l2-4 3 1 3-1z\"/><circle cx=\"12\" cy=\"12\" r=\"3\"/>","<rect x=\"3\" y=\"4\" width=\"18\" height=\"18\" rx=\"2\"/><path d=\"M8 2v4M16 2v4M7 22v-3a3 3 0 0 1 3-3h4a3 3 0 0 1 3 3v3\"/><circle cx=\"12\" cy=\"10\" r=\"3\"/>","<path d=\"m12 2 10 5.5v9L12 22 2 16.5v-9L12 2zM2 7.5 12 13l10-5.5M12 13v9\"/>","<path d=\"M3 21h18M5 21V5a2 2 0 0 1 2-2h5a2 2 0 0 1 2 2v16M14 9h4a2 2 0 0 1 2 2v10M9 17v4\"/>","<path d=\"M6 3h12v18l-6-4-6 4z\"/>","<path d=\"M3 12a9 9 0 1 0 3-6.7L3 8M3 3v5h5M12 7v5l4 2\"/>","<path d=\"M12 5v14M5 12h14\"/>"];
test('interface and approved icons',async({page,context},info)=>{
 const errors=[];page.on('pageerror',e=>errors.push(e.message));
 await page.goto('http://127.0.0.1:8080/');
 await expect(page.locator('#orb')).toBeVisible();
 await expect(page.locator('#chat .greeting-line')).toHaveCount(3,{timeout:9000});
 await expect(page.locator('#chat .greeting-line')).toHaveText(['Вітаю!','Я ЕФІР, ваш персональний технолог.','Чим можу вам допомогти?']);
 await expect(page.locator('#chat .greeting')).toHaveCount(1);
 await expect(page.locator('#chat .greeting > .greeting-line')).toHaveCount(3);
 const spacing=await page.locator('.greeting').evaluate(el=>{const a=el.children[0].getBoundingClientRect(),b=el.children[1].getBoundingClientRect();return {gap:b.top-a.bottom,lineHeight:parseFloat(getComputedStyle(el).lineHeight),fontSize:parseFloat(getComputedStyle(el).fontSize)}});expect(Math.abs(spacing.gap)).toBeLessThan(1);expect(spacing.lineHeight/spacing.fontSize).toBeCloseTo(1.4,1);
 await expect(page.locator('.actions')).toHaveCount(0);
 const orb=await page.locator('#orb').boundingBox();expect(Math.abs(orb.width-orb.height)).toBeLessThan(1);
 await page.screenshot({path:info.outputPath('home.png'),animations:'disabled'});
 await page.locator('#plus').click();await expect(page.locator('#popup button')).toHaveCount(4);await expect(page.locator('#popup')).toBeVisible();
 const boxes=await page.locator('#popup button').evaluateAll(es=>es.map(e=>e.getBoundingClientRect().y));expect(boxes.every((y,i)=>!i||y>boxes[i-1])).toBeTruthy();
 await page.locator('#plus').click();await expect(page.locator('#popup')).toBeHidden();
 await page.locator('#input').fill('Тест');await expect(page.locator('#send')).toHaveAttribute('aria-label','Надіслати');await page.locator('#send').click();
 await expect(page.locator('.user')).toHaveText('Тест');await expect(page.locator('.answer')).toBeVisible();await expect(page.locator('#send')).toHaveAttribute('aria-label','Мікрофон');
 await expect(page.locator('.actions button')).toHaveCount(5);
 await expect(page.locator('[aria-label="Поділитися"] path')).toHaveAttribute('d','M12 16V3M7 8l5-5 5 5M5 12H3v9h18v-9h-2');
 await page.getByRole('button',{name:'Подобається',exact:true}).click();await expect(page.getByRole('button',{name:'Подобається',exact:true})).toHaveCSS('background-color','rgb(220, 235, 230)');
 await page.getByRole('button',{name:'Не подобається',exact:true}).click();await expect(page.getByRole('button',{name:'Не подобається',exact:true})).toHaveCSS('background-color','rgb(220, 235, 230)');
 await context.grantPermissions(['clipboard-read','clipboard-write']);await page.getByRole('button',{name:'Копіювати'}).click();await expect(page.locator('#notice')).toHaveText('Скопійовано');
 await page.locator('#menu').click();await expect(page.locator('#drawer')).toBeVisible();await expect(page.locator('#drawer')).toHaveCSS('transform','matrix(1, 0, 0, 1, 0, 0)');
 const actual=await page.locator('#drawer button svg').evaluateAll(es=>es.map(e=>e.innerHTML));const expected=await page.evaluate(items=>items.map(markup=>{const svg=document.createElementNS('http://www.w3.org/2000/svg','svg');svg.innerHTML=markup;return svg.innerHTML;}),glyphs);expect(actual).toEqual(expected);
 await page.screenshot({path:info.outputPath('menu.png'),animations:'disabled'});
 await page.locator('#shade').click({position:{x:page.viewportSize().width-10,y:100}});await expect(page.locator('#drawer')).toBeHidden();
 await page.locator('#menu').click();await page.getByRole('button',{name:'Нова консультація'}).click();await expect(page.locator('.user')).toHaveCount(0);
 expect(errors).toEqual([]);
});
test('touch drawer follows finger',async({page,context},info)=>{
 test.skip(info.project.name==='desktop','touch devices only');
 await page.goto('http://127.0.0.1:8080/');const c=await context.newCDPSession(page);
 const touch=async(type,x)=>c.send('Input.dispatchTouchEvent',{type,touchPoints:type==='touchEnd'?[]:[{x,y:180}]});
 await touch('touchStart',25);await touch('touchMove',100);await touch('touchMove',150);
 await expect(page.locator('#drawer')).toBeVisible();const mid=await page.locator('#shade').evaluate(e=>Number(e.style.opacity));expect(mid).toBeGreaterThan(0);expect(mid).toBeLessThan(1);
 await touch('touchMove',240);await touch('touchEnd',0);await expect(page.locator('#drawer')).toHaveCSS('transform','matrix(1, 0, 0, 1, 0, 0)');
 await touch('touchStart',240);await touch('touchMove',150);await touch('touchMove',35);await touch('touchEnd',0);await expect(page.locator('#drawer')).toBeHidden();
});

test('approved layout and attachment motion',async({page})=>{
 await page.goto('http://127.0.0.1:8080/');
 await expect(page.locator('#chat .greeting-line')).toHaveCount(3,{timeout:9000});
 await expect(page.locator('#orb')).toHaveCSS('opacity','1');
 const v=page.viewportSize(), orb=await page.locator('#orb').boundingBox(), chat=await page.locator('#chat').boundingBox(), composer=await page.locator('.composer').boundingBox();
 expect(Math.abs(orb.width-orb.height)).toBeLessThan(1);
 expect(Math.abs(orb.x+orb.width/2-v.width/2)).toBeLessThan(2);
 expect(Math.abs(orb.y+orb.height/2-v.height*.27)).toBeLessThan(2);
 expect(orb.y+orb.height).toBeLessThan(chat.y);
 expect(chat.y+chat.height).toBeLessThanOrEqual(composer.y);
 expect(composer.width).toBeLessThanOrEqual(600);
 expect(Math.abs(composer.x+composer.width/2-v.width/2)).toBeLessThan(2);
 for(const id of ['plus','send']){const b=await page.locator('#'+id).boundingBox();expect(b.width).toBe(42);expect(b.height).toBe(42);await expect(page.locator('#'+id)).toHaveCSS('border-radius','50%');}
 await page.locator('#plus').click();
 await expect(page.locator('#popup')).toHaveCSS('animation-duration','0.336s');
 await expect(page.locator('#popup')).toHaveCSS('opacity','1');
 const p=await page.locator('#popup').boundingBox();
 expect(p.x).toBeGreaterThanOrEqual(0);expect(p.x+p.width).toBeLessThanOrEqual(v.width);expect(p.y).toBeGreaterThanOrEqual(0);expect(p.y+p.height).toBeLessThanOrEqual(composer.y);
 await page.locator('#plus').click();
 await expect(page.locator('#popup')).toHaveCSS('animation-duration','0.24s');
 await expect(page.locator('#popup')).toBeHidden();
});

test('voice input and playback with simulated browser speech',async({page})=>{
 await page.addInitScript(()=>{
  class Recognition{start(){window.activeRecognition=this}stop(){this.onend?.()}abort(){this.onend?.()}}
  Object.defineProperty(window,'SpeechRecognition',{value:Recognition,configurable:true});
  Object.defineProperty(window,'SpeechSynthesisUtterance',{value:class {constructor(text){this.text=text}},configurable:true});
  Object.defineProperty(window,'speechSynthesis',{value:{getVoices:()=>[{name:'Test Ukrainian',lang:'uk-UA',voiceURI:'test-uk',default:true}],speak:u=>{window.lastUtterance=u},cancel:()=>{}},configurable:true});
 });
 await page.goto('http://127.0.0.1:8080/');
 await page.locator('#send').click();
 await expect(page.locator('#send')).toHaveAttribute('aria-label','Зупинити запис');
 await page.evaluate(()=>window.activeRecognition.onresult({results:[Object.assign([{transcript:'Тест голосу'}],{isFinal:true})]}));
 await expect(page.locator('#input')).toHaveValue('Тест голосу');
 await page.locator('#send').click();
 await expect(page.locator('#send')).toHaveAttribute('aria-label','Надіслати');
 await page.locator('#send').click();
 await expect(page.locator('.user')).toHaveText('Тест голосу');
 await page.getByRole('button',{name:'Озвучити',exact:true}).click();
 await expect(page.getByRole('button',{name:'Зупинити озвучення'})).toBeVisible();
 expect(await page.evaluate(()=>window.lastUtterance.text)).toContain('Повідомлення отримано');
 await page.getByRole('button',{name:'Зупинити озвучення'}).click();
 await expect(page.getByRole('button',{name:'Озвучити',exact:true})).toBeVisible();
});

test('missing Ukrainian voice never plays wrong language',async({page})=>{await page.addInitScript(()=>{Object.defineProperty(window,'speechSynthesis',{value:{getVoices:()=>[{lang:'ru-RU',name:'Russian'}],speak:()=>{window.unexpectedSpeech=true},cancel:()=>{}},configurable:true})});await page.goto('http://127.0.0.1:8080/');await page.locator('#input').fill('Тест');await page.locator('#send').click();await page.getByRole('button',{name:'Озвучити',exact:true}).click();await expect(page.locator('#notice')).toContainText('Голос цієї мови недоступний');expect(await page.evaluate(()=>!!window.unexpectedSpeech)).toBe(false);await expect(page.getByRole('button',{name:'Озвучити',exact:true})).toBeVisible()});

test('voice settings persist and preserve language compatibility',async({page})=>{await page.goto('http://127.0.0.1:8080/');await page.locator('#menu').click();await page.getByRole('button',{name:'Налаштування',exact:true}).click();await expect(page.locator('#voiceSettings')).toBeVisible();await page.locator('#recognitionLang').selectOption('ru-RU');await page.locator('#previewLang').selectOption('en-US');await page.locator('#voiceRate').evaluate(e=>{e.value='1.25';e.dispatchEvent(new Event('input'))});await page.reload();await page.locator('#menu').click();await page.getByRole('button',{name:'Налаштування',exact:true}).click();await expect(page.locator('#recognitionLang')).toHaveValue('ru-RU');await expect(page.locator('#previewLang')).toHaveValue('en-US');await expect(page.locator('#voiceRate')).toHaveValue('1.25');await page.locator('#voiceReset').click();await expect(page.locator('#recognitionLang')).toHaveValue('auto');await expect(page.locator('#voiceRate')).toHaveValue('1');await page.locator('#voiceBack').click();await expect(page.locator('#voiceSettings')).toBeHidden()});
