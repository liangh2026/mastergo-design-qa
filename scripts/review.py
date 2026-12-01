import argparse,json,hashlib,html,re,pathlib
from PIL import Image,ImageDraw

def load(p): return json.loads(pathlib.Path(p).read_text())
def same(a,b,t=0):
 if a==b:return True
 m=[re.fullmatch(r'(-?\d+(?:\.\d+)?)px',str(x)) for x in (a,b)]
 return bool(all(m) and abs(float(m[0][1])-float(m[1][1]))<=t)
def run(d,a,r,previous=None):
 if d.get('platform') not in ('pc','mobile'):raise ValueError('每次任务仅允许 pc 或 mobile')
 if previous is not None and previous.get('platform')!=d['platform']:raise ValueError('禁止跨端复验')
 if d['platform']!=a['platform'] or d['platform']!=r['platform'] or d['viewport']!=a['viewport']:raise ValueError('平台或视口不一致')
 actual={n['id']:n for n in a['nodes']}; issues={}; checked=set()
 def add(n,p,kind,expected,observed,source,box=None):
  root=n.get('rootCause') if kind=='IMPLEMENTATION_MISMATCH' else None
  key=[d['platform'],root or n['id'],p,kind,str(expected) if root else '']; ident=hashlib.sha256(json.dumps(key).encode()).hexdigest()[:12]
  item=issues.setdefault(ident,dict(id=ident,category=kind,severity='待定' if kind=='NEEDS_CONFIRMATION' else 'P2',property=p,expected=expected,actual=observed,source=source,locations=[],status='待修复' if kind!='NEEDS_CONFIRMATION' else '待确认',suggestion=f'核对并调整 {p} 至已确认预期；冲突先由设计负责人裁定。',acceptance=f'{p} 与确认预期一致'))
  item['locations'].append(dict(node=n['id'],name=n.get('name'),selector=n.get('selector'),box=box,actual=observed))
  return ident
 for n in d['nodes']:
  x=actual.get(n['id'],{}); box=x.get('box'); source=n.get('source');
  if not n.get('confirmed') or not source or x.get('count')!=1 or not x.get('visible'):
   add(n,'mapping','NEEDS_CONFIRMATION','唯一可见且已确认的映射',x.get('count'),source,box);continue
  for p,v in n.get('styles',{}).items():
   z=x.get('styles',{}).get(p)
   if z is None:add(n,p,'NEEDS_CONFIRMATION',v,None,source,box);continue
   if not same(v,z):add(n,p,'IMPLEMENTATION_MISMATCH',v,z,source,box)
   else:checked.add((n['id'],p,'IMPLEMENTATION_MISMATCH'))
   for rule in r.get('rules',[]):
    if rule.get('status')!='verified' or not rule.get('source') or rule.get('selector')!=n['selector'] or rule.get('property')!=p:continue
    for kind,val in [('DESIGN_SPEC_CONFLICT',v),('DEV_SPEC_CONFLICT',z)]:
     if not same(rule['value'],val,rule.get('tolerance',0)):add(n,p,kind,rule['value'],val,rule['source'],box)
     else:checked.add((n['id'],p,kind))
 if previous:
  for old in previous['issues']:
   if old['id'] in issues:issues[old['id']]['status']='未通过';continue
   ok=all((l['node'],old['property'],old['category']) in checked for l in old['locations'])
   issues[old['id']]={**old,'status':'已通过' if ok else '无法验证'}
 return dict(platform=d['platform'],version=d.get('version','未知'),rules_version=r.get('version','未知'),viewport=d['viewport'],issues=list(issues.values()),limitations=['自动检查仅覆盖已映射的 CSS 属性；交互、视觉语义及未确认 Token 需人工核验。','默认 P2 需按实际影响复核。'])
def output(report,out,screenshot=None):
 out.mkdir(parents=True,exist_ok=True); (out/'report.json').write_text(json.dumps(report,ensure_ascii=False,indent=2))
 lines=['# 设计走查报告',f"平台：{report['platform']}；设计版本：{report['version']}；规范版本：{report['rules_version']}",*report['limitations']]; rows=[]
 for i,x in enumerate(report['issues'],1):
  s=f"{i}. {x['id']} | {x['severity']} | {x['category']} | {x['property']} | 预期 {x['expected']} | 实际 {x['actual']} | {x['status']}"; lines.extend([s,f"位置：{x['locations']}；证据：{x['source']}；建议：{x['suggestion']}；验收：{x['acceptance']}"]);rows.append('<section><h2>'+html.escape(s)+'</h2><p>'+html.escape(lines[-1])+'</p></section>')
 img=''
 if screenshot and screenshot.exists():
  im=Image.open(screenshot).convert('RGB'); draw=ImageDraw.Draw(im)
  for i,x in enumerate(report['issues'],1):
   if x['status'] in ('已通过','无法验证'):continue
   for l in x['locations']:
    if l.get('box'):
     a,b,w,h=l['box'];draw.rectangle((a,b,a+w,b+h),outline='red',width=3);draw.rectangle((a,b,a+25,b+18),fill='red');draw.text((a+2,b+2),str(i),fill='white')
  im.save(out/'annotated.png');img='<img src="annotated.png" alt="问题标注">'
 (out/'report.md').write_text('\n\n'.join(lines));(out/'report.html').write_text('<!doctype html><html lang="zh-CN"><meta charset="utf-8"><title>设计走查报告</title><style>body{font:16px system-ui;margin:40px auto;max-width:1000px;padding:16px;color:#172033}section{border-bottom:1px solid #ddd;padding:12px}img{max-width:100%}h2{font-size:17px}</style><h1>设计走查报告</h1>'+''.join('<p>'+html.escape(x)+'</p>' for x in lines[1:4])+img+''.join(rows)+'</html>')
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('design');p.add_argument('actual');p.add_argument('rules');p.add_argument('out');p.add_argument('--previous');args=p.parse_args();a=load(args.actual);output(run(load(args.design),a,load(args.rules),load(args.previous) if args.previous else None),pathlib.Path(args.out),pathlib.Path(args.actual).parent/a['screenshot'] if a.get('screenshot') else None)
