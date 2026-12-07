import csv, io, json, zipfile


def bundle(result):
    f = io.BytesIO()
    s = result['strategy']
    lines = ['# AdCraft AI campaign', f"Mode: {result['mode']}", f"Status: {result['status']}", '', 'Human review required. No ads have been published.', '', '## Brief']
    lines.extend(f'- {k}: {v}' for k,v in result['brief'].items())
    lines += ['', '## Strategy'] + [f'- {k}: {v}' for k,v in s.items() if k!='weights']
    for ch, c in result['creatives'].items():
        lines += ['', '## '+ch, f"Budget: INR {result['budget'][ch]:,.2f}"] + [f'- {k}: {v}' for k,v in c.items()]
    lines += ['', '## Review', result['review']['summary'], json.dumps(result['review']['revise'],ensure_ascii=False)]
    cal=io.StringIO(); writer=csv.DictWriter(cal,fieldnames=list(result['calendar'][0])); writer.writeheader()
    def safe(v):
        if isinstance(v,str) and v.lstrip().startswith(('=','+','-','@')): return "'"+v
        return v
    writer.writerows({k:safe(v) for k,v in row.items()} for row in result['calendar'])
    with zipfile.ZipFile(f,'w',zipfile.ZIP_DEFLATED) as z:
        z.writestr('campaign.md','\n'.join(lines)); z.writestr('calendar.csv',cal.getvalue()); z.writestr('campaign.json',json.dumps(result,indent=2,ensure_ascii=False))
    return f.getvalue()
