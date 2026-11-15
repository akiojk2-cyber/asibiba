import re,sys
ver=sys.argv[1]
body=open('asobiba_web.html',encoding='utf8').read()
te=body.index('</title>')+len('</title>')
meta='''
<meta name="apple-mobile-web-app-capable" content="yes">
<meta name="mobile-web-app-capable" content="yes">
<meta name="apple-mobile-web-app-title" content="あそびば">
<meta name="apple-mobile-web-app-status-bar-style" content="default">
<meta name="theme-color" content="#fff6e0">
<link rel="manifest" href="manifest.webmanifest">
<link rel="apple-touch-icon" href="icon-180.png">
<style>:root{padding-top:env(safe-area-inset-top,0px);padding-bottom:env(safe-area-inset-bottom,0px)}</style>
'''
b=body[:te]+meta+body[te:]
b=b.replace('<meta name="claude:viewport-fit-sides" content="cover">\n','')
mse=b.index('</style>',b.index('/* 縦向きiPad'))+len('</style>')
head='''<!doctype html>
<html lang="ja">
<head>
<meta charset="utf-8">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; script-src @@HASHES@@; style-src 'self' 'unsafe-inline'; img-src 'self' data:; font-src 'self'; connect-src 'self'; manifest-src 'self'; worker-src 'self'; object-src 'none'; frame-src 'none'; child-src 'none'; base-uri 'none'; form-action 'none'">
<meta name="referrer" content="no-referrer">
<meta name="viewport" content="width=device-width,initial-scale=1,maximum-scale=1,user-scalable=no,viewport-fit=cover">
<script>
/* スマホ（みじかい へんが 600px みまん）では、はば600pxの がめんとして レイアウトし、ブラウザに がめんぴったりへ ちぢめて ひょうじさせる */
(function(){var m=document.querySelector('meta[name=viewport]'),B=600;
  function fit(){var s=Math.min(screen.width,screen.height),l=Math.max(screen.width,screen.height);if(s>=B)return;
    var w=innerWidth>innerHeight?Math.round(B*l/s):B;
    m.setAttribute('content','width='+w+',user-scalable=no,viewport-fit=cover');}
  fit();addEventListener('orientationchange',function(){setTimeout(fit,100);});})();
</script>
'''
b=head+b[:mse]+'\n</head>\n<body>'+b[mse:].rstrip()+'''
<script>
/* ほかの サイトの なかに うめこまれたら ひょうじしない（クリックジャッキング たいさく） */
if(window.top!==window.self){document.documentElement.style.display='none';}
if('serviceWorker' in navigator){const had=!!navigator.serviceWorker.controller;let rl=false;navigator.serviceWorker.addEventListener('controllerchange',()=>{if(had&&!rl){rl=true;location.reload();}});window.addEventListener('load',()=>{navigator.serviceWorker.register('sw.js',{scope:'./',updateViaCache:'none'}).then(r=>{r.update();document.addEventListener('visibilitychange',()=>{if(!document.hidden)r.update().catch(()=>{});});}).catch(()=>{});});}
</script>
</body>
</html>
'''
import hashlib,base64
hs=[]
for sc in re.findall(r'<script>(.*?)</script>',b,re.S):
    hs.append("'sha256-"+base64.b64encode(hashlib.sha256(sc.encode('utf8')).digest()).decode()+"'")
assert len(hs)==b.count('<script'),'script tag mismatch'
b=b.replace('@@HASHES@@',' '.join(hs))
assert ' onclick=' not in b and "'unsafe-inline'; style" not in b.split('script-src')[1][:20]
open('pwa/index.html','w',encoding='utf8').write(b)
w=open('pwa/sw.js',encoding='utf8').read()

w=re.sub(r"const VERSION='[^']+';",f"const VERSION='{ver}';",w)
open('pwa/sw.js','w',encoding='utf8').write(w)
