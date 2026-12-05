import re,sys
s=open(sys.argv[1],encoding='utf-8').read()
s=s.replace('<meta charset="utf-8">','<meta name="robots" content="noindex">\n<meta charset="utf-8">',1) if '<meta name="robots"' not in s else s
names='accessibility|beats|brand|drums|favicon|fonts|icon-180|icon-512|icons|licenses|manifest|privacy|sounds|terms|voice'
s=re.sub(r'(?<![\w./-])(?<!\.\./)((?:%s)(?:/[A-Za-z0-9_${}./-]*|\.(?:js|png|webp|svg|html|webmanifest|css)\b))'%names, lambda m: '../'+m.group(1), s)
s=re.sub(r"if \('serviceWorker' in navigator && /\^https\?:\$/\.test\(location\.protocol\)\) window\.addEventListener\('load', \(\) => \{.*?\}\);\n", "if ('serviceWorker' in navigator && /^https?:$/.test(location.protocol)) window.addEventListener('load', () => { Promise.reject().catch(() => { /* not available here */ }); });\n", s, count=1, flags=re.S)
open(sys.argv[2],'w',encoding='utf-8').write(s)
