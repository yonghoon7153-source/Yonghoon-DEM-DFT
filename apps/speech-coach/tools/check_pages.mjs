// 공개 묶음 검사 — npm run build:pages 의 마지막 단계. 하나라도 걸리면 배포용 빌드가 실패한다.
//   node tools/check_pages.mjs [dist]
//   node tools/check_pages.mjs --selftest   # 틀린 묶음을 실제로 잡는지
// 못 하는 것: 그림·영상 안의 글자, 아래 목록에 없는 새 개인 이야기, functions/ 서버의 응답은 보지 않는다.
import {readFile, readdir, writeFile, access, mkdir, mkdtemp, rm} from 'node:fs/promises';
import {join, dirname} from 'node:path';
import {tmpdir} from 'node:os';
import {pathToFileURL} from 'node:url';

/** 공개 묶음에 있으면 안 되는 말. 개인 대사(src/data/personal.ts)나 내부 문서 이름을 새로 쓰면 여기에도 더한다. */
export const PRIVATE_WORDS={
  '개인 이야기':['지도교수는','교수님','용훈','데이너스','REIL','주간보고','전고체 건식'],
  '내부 출처 표기':['그룹미팅','랩 표준','방어 Q&A','kb/seminars','지침 D-','CLAUDE.md'],
};

/** 글에서 찾은 공개 금지어. 번들러가 한글을 \uXXXX 로 바꿔 적어도 찾는다. */
export function privateWords(text){
  const plain=text.replace(/\\u([0-9a-f]{4})/gi,(_,hex)=>String.fromCharCode(parseInt(hex,16)));
  return Object.entries(PRIVATE_WORDS).flatMap(([kind,words])=>words.filter(word=>plain.includes(word)).map(word=>kind+' "'+word+'"'));
}

const BINARY=/\.(png|webp|jpe?g|gif|ico|woff2?|wasm|task|tflite|mp4|webm|mp3|wav)$/i;
const ALLOWED=new Set('404.html _headers _routes.json assets events fonts icons index.html manifest.webmanifest mascot mediapipe models notice.css privacy scenes sitemap.xml terms'.split(' '));

export async function checkPages(root){
  const text=file=>readFile(join(root,file),'utf8');
  // The preview evidence gallery is served separately. Never publish it with the app.
  for(const name of await readdir(root)){
    if(!ALLOWED.has(name))throw Error('Unexpected Pages entry: '+name);
  }
  const files=(await readdir(root,{recursive:true,withFileTypes:true})).filter(f=>f.isFile())
    .map(f=>join(f.parentPath??f.path,f.name).slice(join(root,'/').length));
  for(const path of files){
    if(/(^|\/)(review[-/]|antigravity|compare\b|(?:old|new)(375|1280))/i.test(path))throw Error('Review-only file: '+path);
    if(BINARY.test(path))continue;
    const found=privateWords(await text(path));
    if(found.length)throw Error('Private wording in '+path+': '+found.join(', '));
  }
  for(const file of ['404.html','terms/index.html','privacy/index.html','index.html'])await access(join(root,file));
  for(const name of ['privacy','terms']){
    if(!(await text(name+'/index.html')).includes('noindex'))throw Error('Draft is indexable');
  }
  const routes=JSON.parse(await text('_routes.json'));
  if(!['/api/config','/api/tts'].every(k=>routes.include.includes(k)))throw Error('Pages API route missing');
  // No draft links in a search index. Use the stable public beta origin if one is assigned.
  const site=new URL(process.env.PUBLIC_SITE_ORIGIN || 'https://speech-coach.bmlwork.kr');
  if(site.protocol!=='https:'||site.username||site.password||site.search||site.hash||site.pathname!=='/')throw Error('Expected HTTPS site origin');
  await writeFile(join(root,'sitemap.xml'),'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9"><url><loc>'+site.origin+'/</loc></url></urlset>\n');
  return site.origin;
}

async function selftest(){
  const good={
    'index.html':'<title>리허설 랩</title>','404.html':'<p>없는 화면이에요</p>',
    'privacy/index.html':'<meta name="robots" content="noindex">','terms/index.html':'<meta name="robots" content="noindex">',
    '_routes.json':'{"include":["/api/config","/api/tts"]}','assets/app.js':'const t="첫 문장부터 시작해 볼까요?"','assets/face.png':'주간보고',
  };
  const escaped=word=>[...word].map(c=>'\\u'+c.charCodeAt(0).toString(16).padStart(4,'0')).join('');
  const bad=[
    ...Object.values(PRIVATE_WORDS).flat().map(word=>[word,{'assets/app.js':'const t="'+word+' …"'}]),
    ['데이너스',{'assets/app.js':'const t="'+escaped('데이너스')+'"'}],
    ['교수님',{'events/evt_x.json':'{"text":"교수님 질문"}'}],
    ['kb/seminars',{'_headers':'# kb/seminars'}],
    ['Unexpected',{'notes.txt':'x'}],
    ['Review-only',{'assets/review-1.png':'x'}],
    ['indexable',{'privacy/index.html':'<p>초안</p>'}],
    ['route missing',{'_routes.json':'{"include":["/api/tts"]}'}],
  ];
  const run=async files=>{
    const root=await mkdtemp(join(tmpdir(),'pages-'));
    try{
      for(const [name,body] of Object.entries(files)){
        await mkdir(dirname(join(root,name)),{recursive:true});
        await writeFile(join(root,name),body);
      }
      await checkPages(root);
      return '';
    }catch(e){return String(e.message)}finally{await rm(root,{recursive:true,force:true})}
  };
  const pass=await run(good);
  if(pass)throw Error('selftest: 멀쩡한 묶음을 막았어요 — '+pass);
  for(const [expected,change] of bad){
    const got=await run({...good,...change});
    if(!got.includes(expected))throw Error('selftest: 놓쳤어요 — '+expected+' ('+(got||'통과함')+')');
  }
  return bad.length;
}

if(process.argv[1] && import.meta.url===pathToFileURL(process.argv[1]).href){
  if(process.argv.includes('--selftest'))console.log('check_pages selftest: 정상 1 · 틀린 묶음 '+await selftest()+'개 모두 확인');
  else console.log('Pages bundle checked:',await checkPages(process.argv[2]||'dist'));
}
