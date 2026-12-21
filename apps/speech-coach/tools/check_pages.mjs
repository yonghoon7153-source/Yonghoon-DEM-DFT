// The preview evidence gallery is served separately. Never publish it with the app.
import {readFile, readdir, writeFile, access} from 'node:fs/promises';
import {join} from 'node:path';
const root=process.argv[2]||'dist';
const text=file=>readFile(join(root,file),'utf8');
const allowed=new Set('404.html _headers _routes.json assets events fonts icons index.html manifest.webmanifest mascot mediapipe models notice.css privacy scenes sitemap.xml terms'.split(' '));
for(const name of await readdir(root)){
  if(!allowed.has(name))throw Error("Unexpected Pages entry: "+name);
}
for(const path of await readdir(root,{recursive:true})){
  if(/(^|\/)(review[-/]|antigravity|compare\b|(?:old|new)(375|1280))/i.test(path))throw Error("Review-only file: "+path);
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
console.log('Pages bundle checked:',site.origin);
