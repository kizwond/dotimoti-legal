#!/usr/bin/env python3
"""Render public Moti policies exported from the actual Android runtime; no duplicate translations."""
import argparse,json,re
from hashlib import sha256
from pathlib import Path
from shutil import copyfile
from build_privacy import ROOT,LANGUAGES,LANGUAGE_LABELS,COMPANY_BASE as DOIT_COMPANY_BASE,article,app_navigation,e
BASE='https://kizwond.github.io/dotimoti-legal/dotimoti/privacy/'
COMPANY_BASE='https://opensky.co.kr/motidoti/privacy/'
WORDMARK='motidoti-wordmark.svg'
WORDMARK_KEY=sha256((ROOT/'dotimoti/privacy'/WORDMARK).read_bytes()).hexdigest()[:12]

def render(language, source, base=BASE):
    code,path,name,title,_=language
    assert source['language']==code and source['publicUrl'] in (BASE+path, COMPANY_BASE+path)
    assert re.fullmatch(r'\d{4}-\d{2}-\d{2}',source['effectiveDate'])
    assert len(source['sections'])==20
    nav=''.join(f'<a href="{base}{p}" lang="{c}" hreflang="{c}"'+(' aria-current="page"' if c==code else '')+f'>{e(n)}</a>' for c,p,n,_,_ in LANGUAGES)
    alternates=''.join(f'<link rel="alternate" hreflang="{c}" href="{base}{p}">' for c,p,_,_,_ in LANGUAGES)
    apps=app_navigation('dotimoti',path,DOIT_COMPANY_BASE) if base==COMPANY_BASE else app_navigation('dotimoti',path)
    content=article(code,source['sections'],expected=20)
    wordmark_url=f'{"../" if path else "./"}{WORDMARK}?v={WORDMARK_KEY}'
    return f'''<!doctype html>
<html lang="{code}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>MotiDoti · {e(title)}</title><link rel="canonical" href="{base}{path}">{alternates}
<link rel="alternate" hreflang="x-default" href="{base}">
<style>
*{{box-sizing:border-box}}body{{margin:0;background:#f5f8fb;color:#183444;font-family:system-ui,-apple-system,"Segoe UI",sans-serif;line-height:1.8;overflow-wrap:anywhere}}main{{max-width:920px;margin:auto;padding:32px 20px 64px}}header{{border-bottom:1px solid #d7e1e9;padding-bottom:24px}}h1{{font-size:clamp(28px,6vw,44px);line-height:1.25;letter-spacing:-.03em}}h2{{font-size:22px;margin:32px 0 12px;line-height:1.45}}p,li{{font-size:16px}}p{{margin:0 0 14px}}ul{{padding-left:22px}}nav{{display:flex;flex-wrap:wrap;gap:8px 16px;margin:12px 0}}a{{color:#285575}}a[aria-current]{{font-weight:800;text-decoration-thickness:3px;text-underline-offset:6px}}.muted,footer{{color:#536b7c}}footer{{border-top:1px solid #d7e1e9;margin-top:40px;padding-top:20px}}a:focus-visible{{outline:3px solid #f47a2b;outline-offset:4px}}
.wordmark{{display:block;width:120px;max-width:100%;height:auto;margin-bottom:10px}}
</style></head><body><main><header><img class="wordmark" src="{wordmark_url}" width="120" height="27" alt=""><p class="muted">MotiDoti · {e("주식회사 오픈스카이" if code == "ko" else "OpenSky Co., Ltd.")}</p><h1>{e(title)}</h1><p><time datetime="{source['effectiveDate']}">{source['effectiveDate']}</time></p><p class="muted">MotiDoti · Play: com.opensky.motidoti</p>{apps}<nav aria-label="{e(LANGUAGE_LABELS[code])}">{nav}</nav></header>
{content}
<footer><p>© {e("주식회사 오픈스카이" if code == "ko" else "OpenSky Co., Ltd.")} · <a href="mailto:moti-support@opensky.co.kr">moti-support@opensky.co.kr</a></p><a href="{e(source['deletionUrl'])}">{e(source['deletionLabel'])}</a> · <a href="https://kizwond.github.io/dotimoti-legal/dotimoti/child-safety/">Child Safety · 아동 안전 기준</a> · <a href="https://kizwond.github.io/dotimoti-legal/dotimoti/data-deletion/">Data deletion · 데이터 삭제 안내</a></footer></main></body></html>
'''

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--check', action='store_true')
    parser.add_argument('--company-site-root', type=Path, help='OpenSky static export directory')
    args = parser.parse_args()
    legacy = ROOT/'dotimoti/privacy'
    output = args.company_site_root/'motidoti/privacy' if args.company_site_root else legacy
    base = COMPANY_BASE if args.company_site_root else BASE
    for language in LANGUAGES:
        source=json.loads((ROOT/'policy/dotimoti'/f'{language[0]}.json').read_text())
        target = output/language[1]/'index.html'
        rendered = render(language, source, base)
        if args.check:
            assert target.read_text() == rendered, str(target)+' is stale'
        else:
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text(rendered)
    if args.company_site_root:
        if args.check:
            assert (output/WORDMARK).read_bytes() == (legacy/WORDMARK).read_bytes()
        else:
            copyfile(legacy/WORDMARK, output/WORDMARK)
    print(f'Moti: {"verified" if args.check else "rendered"} 7 policies for {base}')
if __name__=='__main__':main()
