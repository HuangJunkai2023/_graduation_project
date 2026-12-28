// Run via visual_method.py with the bundled Node and Artifact Tool runtime.
import fs from 'node:fs/promises';
import {FileBlob,PresentationFile} from '@oai/artifact-tool';
const [src,out]=process.argv.slice(2);
const deck=await PresentationFile.importPptx(await FileBlob.load(src));
const before=(await deck.inspect({select:'$.slides[3]',include:['id','layout','elements.id','elements.text','elements.name']})).records[0];
const slide=deck.resolve(before.id);
console.log(before.layout,slide.placeholders.summary(),deck.masters.items.length);
if(!before.elements.some(x=>x.text==='How the system finds evidence'))throw Error('Slide 4 changed');
for(const o of before.elements)if(o.name!=='Title')deck.delete(o.id);
const navy='#16334F',blue='#144D90',green='#00736B',sky='#E7F1FC',mint='#DBF3ED',grey='#445F79',rule='#B6CDE5';
function box(x,y,w,h){return {left:x*4/3,top:y*4/3,width:w*4/3,height:h*4/3}}
function t(name,x,y,w,h,txt,size,clr=navy,bold=false,bg='none',font='Calibri',align='center'){
 const shape=slide.shapes.add({name:'Example '+name,geometry:'rect',position:box(x,y,w,h),fill:bg,line:{style:'solid',fill:'none',width:0}});
 shape.text=txt;
 shape.text.style={fontSize:size+'pt',typeface:font,color:clr,bold,alignment:align,verticalAlignment:'middle',insets:0,autoFit:'none',wrap:'none'};
 return shape
}
function line(name,x,y,w,h,color=rule,pt=1,arr=false){
 return slide.shapes.add({name:'Example '+name,geometry:'connector',kind:'straight',position:box(x,y,w,h),line:{fill:color,style:'solid',width:pt*4/3},...(arr?{tail:{type:'triangle',width:'med',length:'med'}}:{})})
}
const arrow=(n,x,y,w,h=0,c=blue)=>line(n,x,y,w,h,c,2.5,true);
const cn='Microsoft YaHei';
t('question',32,81,274,46,'螺栓怎么拧紧？',29,navy,true,'none',cn);
t('translation',27,128,287,33,'How do I tighten the bolt?',19,grey);
t('tokeniser',314,77,182,34,'Jieba',21,blue,true);
arrow('split',322,117,167);
t('cut',306,127,199,32,'Splits the question',17,grey);
for(const [i,a,b] of [[0,'螺栓','bolt'],[1,'怎么','how'],[2,'拧紧','tighten']]){
 const x=525+i*137;
 t('word '+i,x,80,126,48,a,25,i===0?green:blue,true,i===0?mint:sky,cn);
 t('gloss '+i,x,129,126,32,b,18,i===0?green:grey,i===0);
}
line('rule',33,177,894,0);
line('divider',479,195,0,153);
t('keyword heading',28,188,425,36,'BM25 matches words',22,blue,true);
t('standard',34,226,150,27,'TB/T 2074-2020',16,grey);
t('excerpt',34,253,150,27,'Clause 3.4',17,grey);
t('matched word',188,234,65,40,'螺栓',21,green,true,mint,cn);
t('rest of clause',255,234,211,40,'缓慢施加紧固力矩',20,navy,false,'none',cn,'left');
t('keyword explanation',27,288,439,30,'Both texts contain “螺栓” (bolt).',18,green,true);
t('shared word',24,318,447,31,'Rarer matches carry more weight.',17);
t('semantic heading',495,188,435,36,'Dense compares meanings',22,blue,true);
arrow('question vector',525,248,123,0,blue);
arrow('clause vector',525,248,117,35,green);
t('question vector label',663,227,271,35,'Question    “tighten the bolt”',17,blue,true,'none','Calibri','left');
t('passage vector label',663,266,271,34,'Clause         “apply torque”',17,green,true,'none','Calibri','left');
t('directions',488,309,456,28,'A smaller angle suggests closer meanings.',17);
t('illustrative',487,285,162,25,'BGE-M3 sketch',14,grey);
t('hybrid',34,372,183,48,'Hybrid',21,'#FFFFFF',true,blue);
t('mix',217,372,710,48,'50% BM25 score   +   50% Dense score   (both scaled to 0–1)',18.5,blue,true,sky);
t('top five',28,439,195,34,'Top 5 passages',18,navy,true);
arrow('five into gate',218,456,42);
t('evidence gate',261,439,201,34,'Evidence Gate',18,navy,true);
arrow('gate to model',458,456,42);
t('model',507,439,148,34,'DeepSeek',18,navy,true);
arrow('draft to check',663,456,42);
t('result',705,439,230,34,'Answer with citations',18,navy,true);
t('if blocked',30,483,900,38,'If no passage passes the gate, the system stops before calling DeepSeek.',17.5,blue,true);
await (await PresentationFile.exportPptx(deck)).save(out);
