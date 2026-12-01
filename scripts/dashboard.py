#!/usr/bin/env python3
# 走查看板生成器：读取 review.py 的 report.json + 两侧截图 + 可选标注，输出自包含 HTML 看板。
# 用法:
#   python scripts/dashboard.py <report.json> <实现页截图> <设计稿截图> <输出.html> \
#        [--subtitle "PC 端 · CDP 实时采集 · 日期"] [--status "待复验"] \
#        [--left-title "MasterGo 设计稿"] [--right-title "实现页 · 已登录"] \
#        [--marks marks.json] [--passes "一致项文字"] [--panel-note "标注说明"] [--footer "证据说明"]
# marks.json 格式（坐标为图片原始像素，自动按图片宽高换算百分比）:
#   {"design":[{"n":1,"x":242,"y":60,"w":210,"h":36}], "impl":[{"n":1,"x":240,"y":64,"w":244,"h":28}]}
# n 为差异清单条目序号；pending:true 生成黄色待确认标注。
import argparse, base64, json, pathlib, html, re
from PIL import Image

CAT_LABEL = {'IMPLEMENTATION_MISMATCH': ('', ''), 'DESIGN_SPEC_CONFLICT': ('', ''), 'UX_RECOMMENDATION': ('', ''), 'NEEDS_CONFIRMATION': ('wait', '待确认')}

def img_data_uri(p):
    path = pathlib.Path(p)
    mime = 'image/png' if path.suffix.lower() == '.png' else 'image/jpeg'
    return f'data:{mime};base64,' + base64.b64encode(path.read_bytes()).decode()

def img_size(p):
    with Image.open(p) as im:
        return im.size

def marks_html(marks, size):
    if not marks:
        return ''
    w, h = size
    out = []
    for m in marks:
        style = (f'left:{m["x"]/w*100:.2f}%;top:{m["y"]/h*100:.2f}%;'
                 f'width:{m["w"]/w*100:.2f}%;height:{m["h"]/h*100:.2f}%')
        cls = ' class="mark pending"' if m.get('pending') else ' class="mark"'
        out.append(f'<button{cls} style="{style}" tabindex="0"><span>{m["n"]}</span></button>')
    return ''.join(out)

def fmt_issue(i):
    tag = CAT_LABEL.get(i['category'], ('', ''))
    loc = (i['locations'][0] if i.get('locations') else {})
    node = loc.get('name') or loc.get('node') or ''
    ev = (f"设计：{i.get('expected')!r}；实现：{i.get('actual')!r}；属性 {i.get('property')}"
          f"{'；节点 ' + str(node) if node else ''}；状态 {i.get('status','')}")
    if i.get('source'):
        ev += f"；证据来源：{i['source']}"
    title = html.escape(str(i.get('property') or node or i['id']))
    tagtxt = tag[1] if tag[1] else (i.get('severity') or '差异')
    return (f'<article id="{i["id"]}"><span class="tag">{html.escape(str(tagtxt))}</span>'
            f'<h3>{html.escape(title)}</h3><p>{html.escape(ev)}</p>'
            f'<p>{html.escape(i.get("suggestion",""))}</p></article>')

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('report'); ap.add_argument('impl_img'); ap.add_argument('design_img'); ap.add_argument('out')
    ap.add_argument('--subtitle'); ap.add_argument('--status', default='待复验')
    ap.add_argument('--left-title', default='MasterGo 设计稿'); ap.add_argument('--right-title', default='实现页 · 已登录')
    ap.add_argument('--left-note', default=''); ap.add_argument('--right-note', default='')
    ap.add_argument('--marks'); ap.add_argument('--passes'); ap.add_argument('--panel-note'); ap.add_argument('--footer')
    a = ap.parse_args()

    rep = json.loads(pathlib.Path(a.report).read_text())
    tpl = pathlib.Path(__file__).parent.parent.joinpath('templates/review-dashboard.html').read_text()

    issues = [x for x in rep.get('issues', []) if x['category'] != 'NEEDS_CONFIRMATION']
    waits = [x for x in rep.get('issues', []) if x['category'] == 'NEEDS_CONFIRMATION']
    sev_count = {}
    for x in issues:
        sev_count[x.get('severity','P2')] = sev_count.get(x.get('severity','P2'), 0) + 1
    stats = [f'<div>已记录差异<strong>{len(issues)}</strong></div>']
    for sev in ['P0','P1','P2','P3']:
        if sev_count.get(sev):
            stats.append(f'<div>{sev} 问题<strong>{sev_count[sev]}</strong></div>')
    if waits:
        stats.append(f'<div><a href="#{waits[0]["id"]}">待确认项</a><strong>{len(waits)}</strong></div>')

    marks = json.loads(pathlib.Path(a.marks).read_text()) if a.marks else {}
    d_size, i_size = img_size(a.design_img), img_size(a.impl_img)

    subs = {
        '{{TITLE}}': rep.get('title', '设计走查'),
        '{{SUBTITLE}}': a.subtitle or f"PC 端 · 视口 {rep.get('viewport',{}).get('width','?')}×{rep.get('viewport',{}).get('height','?')}",
        '{{STATUS}}': a.status,
        '{{STATS}}': ''.join(stats),
        '{{PANEL_LEFT_TITLE}}': a.left_title,
        '{{PANEL_LEFT_NOTE}}': a.left_note,
        '{{PANEL_RIGHT_TITLE}}': a.right_title,
        '{{PANEL_RIGHT_NOTE}}': a.right_note,
        '{{DESIGN_IMG}}': img_data_uri(a.design_img),
        '{{IMPL_IMG}}': img_data_uri(a.impl_img),
        '{{DESIGN_MARKS}}': marks_html(marks.get('design'), d_size),
        '{{IMPL_MARKS}}': marks_html(marks.get('impl'), i_size),
        '{{PANEL_NOTE}}': a.panel_note or '同根因问题已合并；编号与差异清单一一对应。',
        '{{ISSUES}}': ''.join(fmt_issue(x) for x in issues),
        '{{WAITS_SECTION}}': (f'<section class="section"><h2>待确认事项</h2>{"".join(fmt_issue(x) for x in waits)}</section>' if waits else ''),
        '{{PASSES}}': a.passes or '（本次未记录抽样一致项）',
        '{{FOOTER}}': a.footer or f"平台 {rep.get('platform','pc')}；规范版本 {rep.get('rules_version','?')}；生成于走查当日。" + (' '.join(rep.get('limitations',[]))),
    }
    for k, v in subs.items():
        tpl = tpl.replace(k, v)
    tpl = re.sub(r'\{\{[A-Z_]+\}\}', '', tpl)  # 清理未使用占位符
    out = pathlib.Path(a.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(tpl)
    print(f'看板已生成: {out}（{out.stat().st_size//1024} KB，差异 {len(issues)}，待确认 {len(waits)}）')

if __name__ == '__main__':
    main()
