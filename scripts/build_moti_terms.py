#!/usr/bin/env python3
"""Render the MotiDoti terms of service from policy/dotimoti/terms/ko.json. No network or user data.

The same source is published on GitHub Pages, on the company site and bundled in the Android and iOS apps.
The apps record the bundled document's version, so the bundled copies must match the source byte for byte.
"""
import argparse
import json
import re
from hashlib import sha256
from pathlib import Path
from build_privacy import ROOT, e

SOURCE = ROOT/'policy/dotimoti/terms/ko.json'
BASE = 'https://kizwond.github.io/dotimoti-legal/dotimoti/terms/'
COMPANY_BASE = 'https://opensky.co.kr/motidoti/terms/'
WORDMARK = ROOT/'dotimoti/privacy/motidoti-wordmark.svg'
WORDMARK_KEY = sha256(WORDMARK.read_bytes()).hexdigest()[:12]
ANDROID_ASSET = ROOT.parent/'doti_moti/app/src/main/assets/legal/moti_terms_ko.json'
IOS_ASSET = ROOT.parent/'doti_moti-ios/iosApp/moti_terms_ko.json'


def load():
    source = json.loads(SOURCE.read_text())
    assert source['language'] == 'ko'
    assert re.fullmatch(r'\d{4}-\d{2}-\d{2}', source['version'])
    assert re.fullmatch(r'\d{4}-\d{2}-\d{2}', source['effectiveDate'])
    assert source['publicUrl'] == COMPANY_BASE and source['legacyUrl'] == BASE
    assert isinstance(source['effectiveDateConfirmed'], bool)
    titles = [s['title'] for s in source['sections']]
    assert titles[4].startswith('제5조 (이용자 보호와 이용 제한)'), 'Article 5 must stay the user protection article'
    for section in source['sections']:
        assert section['title'] and (section['paragraphs'] or section['bullets'])
    return source


def article(sections):
    result = '<article id="ko" lang="ko">'
    for section in sections:
        result += '<section><h2>' + e(section['title']) + '</h2>'
        result += ''.join('<p>' + e(p) + '</p>' for p in section['paragraphs'])
        if section['bullets']:
            result += '<ul>' + ''.join('<li>' + e(b) + '</li>' for b in section['bullets']) + '</ul>'
        result += '</section>\n'
    return result + '</article>'


def render(source, base=BASE):
    company = source['company']
    privacy = source['privacyUrl'] if base == COMPANY_BASE else 'https://kizwond.github.io/dotimoti-legal/dotimoti/privacy/'
    effective = source['effectiveDate']
    edition = f"{e(source['edition'])} · " if source.get('edition') else ''
    history = (
        ' · <a href="https://opensky.co.kr/service-policies/motidoti/terms/?version=3">내부 테스트 적용본</a>'
        if base == COMPANY_BASE else '')
    draft = '' if source['effectiveDateConfirmed'] else (
        '<p class="draft" role="note">검토본 · 시행일은 회사 확정 전 예정일입니다.</p>')
    return f'''<!doctype html>
<html lang="ko"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>MotiDoti · {e(source['title'])}</title><link rel="canonical" href="{base}">
<style>
*{{box-sizing:border-box}}body{{margin:0;background:#f5f8fb;color:#183444;font-family:system-ui,-apple-system,"Segoe UI",sans-serif;line-height:1.8;overflow-wrap:anywhere}}main{{max-width:920px;margin:auto;padding:32px 20px 64px}}header{{border-bottom:1px solid #d7e1e9;padding-bottom:24px}}h1{{font-size:clamp(28px,6vw,44px);line-height:1.25;letter-spacing:-.03em}}h2{{font-size:22px;margin:32px 0 12px;line-height:1.45}}p,li{{font-size:16px}}p{{margin:0 0 14px}}ul{{padding-left:22px}}nav{{display:flex;flex-wrap:wrap;gap:8px 16px;margin:12px 0}}a{{color:#285575}}a[aria-current]{{font-weight:800;text-decoration-thickness:3px;text-underline-offset:6px}}.muted,footer{{color:#536b7c}}footer{{border-top:1px solid #d7e1e9;margin-top:40px;padding-top:20px}}a:focus-visible{{outline:3px solid #f47a2b;outline-offset:4px}}
.wordmark{{display:block;width:120px;max-width:100%;height:auto;margin-bottom:10px}}.draft{{background:#fff4e5;border:1px solid #f4b266;border-radius:10px;padding:10px 14px;color:#7a3d00}}
</style></head><body><main><header><img class="wordmark" src="../privacy/motidoti-wordmark.svg?v={WORDMARK_KEY}" width="120" height="27" alt=""><p class="muted">모티도티 · 주식회사 오픈스카이</p><h1>{e(source['title'])}</h1><p>{edition}시행일 <time datetime="{effective}">{effective}</time> · 버전 {e(source['version'])}</p>{draft}<p class="muted">MotiDoti · Play: com.opensky.motidoti</p><nav aria-label="문서 이동"><a href="{base}" aria-current="page">이용약관</a><a href="{e(privacy)}">개인정보처리방침</a><a href="{e(source['deletionUrl'])}">계정 삭제 요청</a></nav></header>
{article(source['sections'])}
<footer><p>{e(company['name'])} · 대표 {e(company['representative'])} · 사업자등록번호 {e(company['registrationNumber'])}<br>{e(company['address'])} · <a href="tel:+82{company['phone'].replace('-', '')[1:]}">{e(company['phone'])}</a> · <a href="mailto:{e(company['email'])}">{e(company['email'])}</a></p><a href="{e(privacy)}">개인정보처리방침</a> · <a href="https://kizwond.github.io/dotimoti-legal/dotimoti/child-safety/">아동 안전 기준</a> · <a href="https://opensky.co.kr/motidoti/guide/account#deletion">데이터 삭제 안내</a>{history}</footer></main></body></html>
'''


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--check', action='store_true')
    parser.add_argument('--company-site-root', type=Path, help='OpenSky static export directory')
    parser.add_argument('--android-asset', action='store_true', help='also write or check the Android bundled copy')
    parser.add_argument('--ios-asset', action='store_true', help='also write or check the iOS bundled copy')
    parser.add_argument('--require-confirmed', action='store_true', help='fail while the effective date is unconfirmed')
    args = parser.parse_args()
    source = load()
    if args.require_confirmed:
        assert source['effectiveDateConfirmed'], 'effective date is not confirmed by the company'
    base = COMPANY_BASE if args.company_site_root else BASE
    target = (args.company_site_root/'motidoti/terms' if args.company_site_root else ROOT/'dotimoti/terms')/'index.html'
    rendered = render(source, base)
    if args.check:
        assert target.read_text() == rendered, str(target)+' is stale'
        if args.company_site_root:
            assert (args.company_site_root/'motidoti/privacy/motidoti-wordmark.svg').read_bytes() == WORDMARK.read_bytes()
    else:
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(rendered)
    for enabled, asset in ((args.android_asset, ANDROID_ASSET), (args.ios_asset, IOS_ASSET)):
        if not enabled:
            continue
        if args.check:
            assert asset.read_bytes() == SOURCE.read_bytes(), str(asset)+' differs from the terms source'
        else:
            asset.parent.mkdir(parents=True, exist_ok=True)
            asset.write_bytes(SOURCE.read_bytes())
    print(f'Moti terms {source["version"]}: {"verified" if args.check else "rendered"} for {base}'
          + (' (effective date unconfirmed)' if not source['effectiveDateConfirmed'] else ''))


if __name__ == '__main__':
    main()
