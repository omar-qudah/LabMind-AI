'use strict';
(()=>{
 let rows=[],abort=null,epoch=0;
 const el=id=>document.getElementById(id),ar=()=>el('labLanguage').value==='ar',say=(a,b)=>ar()?a:b;
 const empty=()=>({name:'',value:'',unit:'',reference:'',referenceUnit:'',critical:false});
 function progress(text){el('labProgress').textContent=text;}
 function invalidate(confirm=true){
  epoch++;abort?.abort();abort=null;el('labAnalyze').disabled=false;el('labStop').hidden=true;
  el('labOutput').replaceChildren();el('labOutput').hidden=true;progress('');
  if(confirm)el('labConfirmed').checked=false;
 }
 function isolateValues(container){
  let walker=document.createTreeWalker(container,NodeFilter.SHOW_TEXT),texts=[],t;
  while(t=walker.nextNode())if(t.parentElement?.tagName!=='BDI')texts.push(t);
  for(let text of texts){
   let value=text.textContent,pattern=/[A-Za-z0-9<>≤≥][A-Za-z0-9 ./%%<>=≤≥()+:,_-]*/g,m,last=0,fragment=document.createDocumentFragment(),found=false;
   while((m=pattern.exec(value))!==null){
    let run=m[0].trimEnd();if(!run)continue;found=true;
    fragment.append(document.createTextNode(value.slice(last,m.index)));
    let bdi=document.createElement('bdi');bdi.dir='ltr';bdi.textContent=run;fragment.append(bdi);last=m.index+run.length;
   }
   if(found){fragment.append(document.createTextNode(value.slice(last)));text.replaceWith(fragment);}
  }
 }
 function renderRows(){
  el('labRows').replaceChildren();
  rows.forEach((r,i)=>{
   let tr=node('tr');
   for(let key of ['name','value','unit','reference','referenceUnit']){
    let td=node('td'),input=node('input');input.value=r[key]||'';input.dataset.key=key;input.dir=key==='name'?'auto':'ltr';input.setAttribute('aria-label',key+' '+(i+1));input.oninput=()=>{r[key]=input.value;if(key==='reference')r.referenceNotes='';invalidate();};td.append(input);if(key==='reference'&&r.referenceNotes)td.append(node('small','lab-reference-note',r.referenceNotes));tr.append(td);
   }
   let td=node('td'),critical=node('input');critical.type='checkbox';critical.checked=!!r.critical;critical.setAttribute('aria-label','Flagged critical in original report');critical.onchange=()=>{r.critical=critical.checked;invalidate();};td.append(critical);tr.append(td);
   td=node('td');td.append(button('×',()=>{rows.splice(i,1);renderRows();invalidate();},'icon-btn'));tr.append(td);el('labRows').append(tr);
  });
 }
 async function documents(){
  let user=state.user?.id,list=await api('documents');if(user!==state.user?.id)return;
  let selected=el('labDocument').value;el('labDocument').replaceChildren(new Option(say('اختر ملفًا خاصًا جاهزًا','Choose a Ready private report'),''));
  for(let d of list.filter(d=>!d.isKnowledgeBase&&d.status==='Ready'))el('labDocument').add(new Option(d.title,d.id));
  el('labDocument').value=selected;
 }
 function reset(){
  epoch++;abort?.abort();abort=null;rows=[empty()];renderRows();
  for(let id of ['labAge','labPaste'])el(id).value='';
  el('labConfirmed').checked=false;el('labSuggest').checked=false;el('labSex').value='';el('labPregnant').value='';
  el('labOutput').replaceChildren();el('labOutput').hidden=true;el('labParseStatus').textContent='';el('labDocument').replaceChildren();progress('');el('labStop').hidden=true;el('labAnalyze').disabled=false;
 }
 el('labNav').onclick=async()=>{try{view('lab');await documents();}catch(e){toast(e.message);}};
 el('labLanguage').onchange=()=>{epoch++;abort?.abort();abort=null;el('labAnalyze').disabled=false;el('labStop').hidden=true;el('labOutput').replaceChildren();progress('');el('labView').dir=ar()?'rtl':'ltr';documents();};
 el('labAdd').onclick=()=>{if(rows.length>=80){toast('Maximum 80 rows.');return;}rows.push(empty());renderRows();invalidate();};
 el('labClear').onclick=()=>{reset();documents();};
 window.addEventListener('labmind-logout',reset);
 el('labDemo').onclick=()=>{invalidate();
  rows=[{name:'Hb',value:'9.8',unit:'g/dL',reference:'12-16',referenceUnit:'',critical:false},{name:'MCV',value:'72',unit:'fL',reference:'80-100',referenceUnit:'',critical:false}];
  renderRows();el('labAge').value='35';el('labPregnant').value='false';el('labConfirmed').checked=false;
  el('labParseStatus').textContent=say('مثال مصطنع فقط؛ القيم والمراجع ليست وصفة أو مرجعًا عامًا للاستخدام الطبي.','Synthetic example only; values/references are not universal clinical ranges.');
 };
 async function preview(body){
  invalidate();
  const version=++epoch,user=state.user?.id;
  let d=await api('lab-results/preview','POST',body);
  if(version!==epoch||user!==state.user?.id)return;
  rows=d.preview.rows.length?d.preview.rows:[empty()];renderRows();el('labConfirmed').checked=false;
  el('labParseStatus').textContent=(d.preview.rows.length?say('تمت قراءة ','Read ')+d.preview.rows.length+say(' صفوف. ',' rows. '):say('لم أتعرف على صفوف كاملة. أدخلها يدويًا. ','No complete rows recognized. Enter them manually. '))+say('راجع كل قيمة ووحدة ومرجع مقابل الملف الأصلي قبل التفسير.','Verify every value/unit/reference against the original report before interpretation.')+' '+(d.preview.warnings||[]).filter(w=>ar()?/[\u0600-\u06ff]/.test(w):!/[\u0600-\u06ff]/.test(w)).join(' ')+(d.preview.unparsedLines?say(' هناك أسطر أخرى لم تُفسَّر؛ تأكد من عدم فقد فحوص.',' Some lines were not parsed; check that no tests are missing.'):'');
 }
 el('labParse').onclick=()=>preview({text:el('labPaste').value}).catch(e=>toast(e.message));
 el('labRead').onclick=()=>{let id=Number(el('labDocument').value);if(!id){toast(say('اختر تقريرًا خاصًا جاهزًا.','Choose a Ready private report.'));return;}preview({documentId:id}).catch(e=>toast(e.message));};
 el('labUpload').onclick=()=>el('labFile').click();
 el('labFile').onchange=async()=>{
  let file=el('labFile').files[0];if(!file)return;let user=state.user?.id,version=++epoch;
  try{
   progress(say('رفع التقرير الخاص…','Uploading private report…'));let form=new FormData();form.append('files',file);form.append('knowledgeBase','false');
   let response=await fetch('/api/documents/upload',{method:'POST',headers:{'X-LabMind':'1'},body:form});let data=await response.json();if(!response.ok)throw Error(data.error||'Upload failed.');
   let did=data[0].id;
   for(let i=0;i<180;i++){
    if(version!==epoch||user!==state.user?.id)return;
    let list=await api('documents'),d=list.find(x=>x.id===did);
    if(d?.status==='Failed')throw Error(d.error||'Cannot read this document.');
    if(d?.status==='Ready'){
     await documents();el('labDocument').value=String(did);await preview({documentId:did});progress(say('التقرير جاهز للمراجعة.','Report ready for review.'));await loadDocs();return;
    }
    progress(say('فهرسة التقرير فعليًا…','Indexing report…'));await new Promise(resolve=>setTimeout(resolve,1000));
   }
   progress(say('الفهرسة ما زالت تعمل؛ راجع مكتبة الملفات.','Indexing continues; check the document library.'));
  }catch(e){toast(e.message);progress('');}finally{el('labFile').value='';}
 };
 function renderAssessment(d){
  let a=d.assessment,out=el('labOutput');out.replaceChildren();out.hidden=false;out.dir=ar()?'rtl':'ltr';
  out.append(node('h2','',say('نتائج المقارنة بمرجع التقرير','Comparison with report references')));
  let grid=node('div','lab-summary-grid');
  for(let [count,label,attention] of [[a.results.filter(r=>r.status==='within').length,say('ضمن مرجع التقرير','Within report reference'),false],[a.results.filter(r=>['high','low','outside'].includes(r.status)).length,say('خارج المرجع / الهدف','Outside reference / target'),true],[a.results.filter(r=>['unassessed','indeterminate'].includes(r.status)).length,say('تحتاج مراجعة','Need review'),true]]){
   let card=node('div','lab-stat'+(attention?' attention':''));card.append(node('strong','',String(count)),node('span','',label));grid.append(card);
  }out.append(grid);
  let model=node('section','lab-model-summary');model.append(node('h3','',say('ملخص النتائج — ينظمه الموديل','Results summary — model organized')),node('div','answer',say('النتائج والشرح التفصيلي جاهزان أدناه؛ جارٍ تنظيم الملخص.','The checked results and detailed explanations below are ready; organizing the summary.')));out.append(model);
  if(a.urgent.length){let urgent=node('div','lab-urgent');for(let t of a.urgent)urgent.append(node('p','',t));out.append(urgent);}
  let wrap=node('div','lab-table-wrap'),table=node('table','lab-result-table'),head=node('tr');
  for(let t of (ar()?['الفحص','القيمة','الوحدة','المرجع','الحالة','ملاحظة']:['Test','Value','Unit','Reference','Status','Note']))head.append(node('th','',t));
  table.append(head);
  const labels=ar()?{within:'ضمن المرجع',outside:'خارج المرجع',low:'منخفض',high:'مرتفع',unassessed:'يحتاج مراجعة',indeterminate:'غير محسوم'}:{within:'Within reference',outside:'Outside reference',low:'Low',high:'High',unassessed:'Needs review',indeterminate:'Indeterminate'};
  for(let r of a.results){
   let tr=node('tr');for(let text of [r.name,r.value,r.unit,r.reference+(r.referenceUnit?" "+r.referenceUnit:"")]){let td=node('td','',text);td.dir='auto';tr.append(td);}
   let status=node('td');status.append(node('span','lab-badge '+r.status,labels[r.status]));tr.append(status,node('td','',r.reason));table.append(tr);
  }wrap.append(table);out.append(wrap);
  out.append(node('h2','',say('شرح كل فحص','Understanding each test')));
  let detailGrid=node('div','lab-detail-grid');
  a.results.forEach((r,i)=>{
   let card=node('article','lab-detail'),heading=node('h3');heading.append(node('span','',r.name),node('span','lab-badge '+r.status,labels[r.status]));card.append(heading);
   let detail=(a.details||[])[i];card.append(node('p','',detail?.text||r.reason));
   if(r.referenceNotes)card.append(node('p','lab-reference-note',say('فئات التقرير: ','Report categories: ')+r.referenceNotes));
   if(detail){let link=node('a','',say('المصدر الطبي للشرح ↗','Explanation source ↗'));link.href=detail.url;link.target='_blank';link.rel='noopener noreferrer';card.append(link);}detailGrid.append(card);
  });out.append(detailGrid);
  let evidenceNotes=node('details','lab-evidence-notes');evidenceNotes.open=true;evidenceNotes.hidden=!a.relationships.length&&!a.followUp.length;evidenceNotes.append(node('summary','',say('الملاحظات الموثقة والمصادر (متاحة فورًا)','Verified notes and sources (available immediately)')));out.append(evidenceNotes);
  function notes(title,list){if(!list.length)return;evidenceNotes.append(node('h3','',title));for(let item of list){let p=node('p','lab-note',item.text+' '),link=node('a','',say('المصدر','Source'));link.href=item.url;link.target='_blank';link.rel='noopener noreferrer';p.append(link);evidenceNotes.append(p);}}
  notes(say('الربط بين المؤشرات','Related findings'),a.relationships);
  notes(say('فحوص محتملة للمناقشة، وليست طلبًا آليًا','Possible tests to discuss, not automatic orders'),a.followUp);
  if(el('labSuggest').checked&&!a.followUp.length)out.append(node('p','file-note',say('لم يُقترح فحص إضافي تلقائيًا: النتائج وحدها أو السياق المتاح لا يكفيان لتبرير طلب فحص جديد.','No additional test was automatically suggested: these results alone or the available context do not justify a new test order.')));
  for(let warning of a.warnings)out.append(node('p','file-note',warning));
  let link=node('a','lab-note',say('لماذا نستخدم مرجع التقرير؟','Why use the report reference?'));link.href=d.source;link.target='_blank';link.rel='noopener noreferrer';out.append(link);
  isolateValues(out);out.scrollIntoView({behavior:'smooth',block:'start'});

 }
 el('labAnalyze').onclick=async()=>{
  if(abort)return;let selected=rows.filter(r=>Object.values(r).some(v=>typeof v==='string'&&v.trim()));
  if(!selected.length){toast(say('أدخل نتيجة واحدة على الأقل.','Enter at least one result.'));return;}
  const user=state.user?.id,version=++epoch,requestAbort=new AbortController();abort=requestAbort;el('labAnalyze').disabled=true;el('labStop').hidden=false;
  let payload={rows:selected,confirmed:el('labConfirmed').checked,age:el('labAge').value===''?null:Number(el('labAge').value),sex:el('labSex').value||null,pregnant:el('labPregnant').value===''?null:el('labPregnant').value==='true',language:el('labLanguage').value,suggestTests:el('labSuggest').checked};
  const start=performance.now();progress(say('مقارنة القيم…','Checking values…'));
  try{
   let response=await fetch('/api/lab-results/analyze/stream',{method:'POST',headers:{'Content-Type':'application/json','X-LabMind':'1'},body:JSON.stringify(payload),signal:abort.signal});
   if(!response.ok){let d=await response.json();throw Error(d.error||'Check the result fields.');}
   let reader=response.body.getReader(),decoder=new TextDecoder(),buffer='',doneEvent=false;
   while(true){
    let {done,value}=await reader.read();buffer+=decoder.decode(value||new Uint8Array(),{stream:!done});let pos;
    while((pos=buffer.indexOf('\n\n'))>=0){
     let block=buffer.slice(0,pos);buffer=buffer.slice(pos+2);let type=block.split('\n').find(x=>x.startsWith('event: '))?.slice(7),line=block.split('\n').find(x=>x.startsWith('data: '));
     if(!line)continue;let d=JSON.parse(line.slice(6));if(version!==epoch||user!==state.user?.id)return;
     if(type==='checked'){renderAssessment(d);progress(say('الجدول جاهز؛ جارٍ طلب شرح الموديل…','Table ready; requesting model explanation…'));}
     if(type==='status')progress(d.message);
     if(type==='done'){
      doneEvent=true;let target=el('labOutput').querySelector('.answer');
      if(d.modelGenerated){target.innerHTML=DOMPurify.sanitize(marked.parse(d.answer),{USE_PROFILES:{html:true}});isolateValues(target);}
      else target.textContent=d.reason==='critical-review'?say('لوجود علامة حرجة، تم إيقاف التفسير الآلي؛ راجع الفريق الطبي مباشرة.','Automated narration withheld for a critical flag; contact the clinical team.'):d.reason==='review-input'?say('أكمل مراجعة البيانات وتأكيد المرجع أولًا.','Review inputs and confirm references first.'):say('تعذر تنظيم الملخص بالموديل؛ نتائج المقارنة وشرح كل فحص والمصادر معروضة أدناه.','Model summary unavailable; checked results, per-test explanations and sources remain available below.');
      progress(say('الزمن الكلي: ','Total time: ')+((performance.now()-start)/1000).toFixed(1)+'s · '+say('إظهار الجدول: ','Checked table: ')+(d.checkedMs/1000).toFixed(2)+'s');
     }
    }if(done)break;
   }if(!doneEvent)throw Error('Narration interrupted; checked results remain visible.');
  }catch(e){if(version===epoch&&user===state.user?.id){progress(e.name==='AbortError'?say('أُوقف شرح الموديل؛ جدول التحقق باقٍ.','Model narration stopped; checked table remains.'):e.message);}}
  finally{if(abort===requestAbort){abort=null;el('labAnalyze').disabled=false;el('labStop').hidden=true;}}
 };
 el('labStop').onclick=()=>abort?.abort();
 for(let id of ['labAge','labSex','labPregnant','labSuggest'])el(id).addEventListener('change',()=>invalidate(id!=='labSuggest'));
 el('labConfirmed').addEventListener('change',()=>invalidate(false));
 reset();
})();
