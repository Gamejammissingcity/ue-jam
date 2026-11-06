from pathlib import Path
import json,re,csv
r=Path(__file__).resolve().parents[1];d={}
for row in csv.DictReader((r/'Content/Localization/StringKeys_UI.csv').open(encoding='utf-8-sig')):
 if row['zh-Hans']:d[row['zh-Hans']]=row['en (Source)']
for line in (r/'Content/Localization/Gameplay.tsv').read_text(encoding='utf-8-sig').splitlines():
 if '\t' in line:
  a,b=line.split('\t',1);d[a.replace('\\n','\n')]=b.replace('\\n','\n')
d.update({'与旅店老板交谈':'Talk to the Innkeeper','与旅馆老板交谈':'Talk to the Innkeeper','与医生交谈':'Talk to the Doctor','水镜小镇':'Missing Water Town','水镜遗城':'Missing Water Town'})
(r/'Artifacts/FinalIntegration/catalog.json').write_text(json.dumps(d,ensure_ascii=False,indent=2),encoding='utf-8')
def c(s):return 'TEXT('+json.dumps(s,ensure_ascii=False)+')'
rows=[]
for zh,en in sorted(d.items(),key=lambda kv:-len(kv[0])):
 pat=rep=''
 if re.search(r'%(?:\.\d+)?[dfs]',zh):
  pat='';last=0;idx=0
  for m in re.finditer(r'%(?:\.\d+)?[dfs]|%%',zh):
   pat+=re.escape(zh[last:m.start()]);last=m.end()
   if m.group()=='%%':pat+='%';continue
   idx+=1;pat+=r'(-?\d+(?:\.\d+)?)' if m.group()[-1] in 'df' else r'(.*?)'
  pat+=re.escape(zh[last:]);i=[0]
  def subst(m):
   if m.group()=='%%':return '%'
   i[0]+=1;return '{'+str(i[0])+'}'
  rep=re.sub(r'%(?:\.\d+)?[dfs]|%%',subst,en)
  assert i[0]==idx,(zh,en)
 rows.append(' {'+','.join(c(x) for x in [zh,en,pat,rep])+'},')
(r/'Source/WaterMirrorTown/WMLocalizationCatalog.inl').write_text('// Authored UI and gameplay display translations. Generated from reviewed catalogue.\n'+'\n'.join(rows)+'\n',encoding='utf-8-sig')
print('Translation entries:',len(rows))
