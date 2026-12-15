#!/usr/bin/env python3
"""Render the seven approved offline policy mirrors. No network or user data."""
import argparse
import html
import json
from hashlib import sha256
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
LEGACY_BASE = 'https://kizwond.github.io/dotimoti-legal/dotidoit/privacy/'
COMPANY_BASE = 'https://opensky.co.kr/motidoit/privacy/'
WORDMARK = 'motidoit-wordmark.svg'
WORDMARK_KEY = sha256((ROOT/'dotidoit/privacy'/WORDMARK).read_bytes()).hexdigest()[:12]
LANGUAGES = [
    ('ko', '', '한국어', '개인정보처리방침', '시행일: 2026년 11월 10일'),
    ('en', 'en/', 'English', 'Privacy Policy', 'Effective November 10, 2026'),
    ('ja', 'ja/', '日本語', 'プライバシーポリシー', '施行日：2026年11月10日'),
    ('zh-Hans', 'zh-hans/', '简体中文', '隐私政策', '生效日期：2026年11月10日'),
    ('zh-Hant', 'zh-hant/', '繁體中文', '隱私權政策', '生效日期：2026年11月10日'),
    ('es', 'es/', 'Español', 'Política de privacidad', 'En vigor desde el 10 de noviembre de 2026'),
    ('vi', 'vi/', 'Tiếng Việt', 'Chính sách quyền riêng tư', 'Có hiệu lực ngày 10 tháng 11 năm 2026'),
]
LANGUAGE_LABELS = {'ko':'언어','en':'Language','ja':'言語','zh-Hans':'语言','zh-Hant':'語言','es':'Idioma','vi':'Ngôn ngữ'}
NOTICES = {
    'ko': '광고 안내는 광고가 포함된 Android·iPhone 버전에 적용됩니다. iPhone의 Apple 건강 데이터는 제16절에서 안내합니다.',
    'en': 'The advertising notice applies to Android and iPhone versions that contain ads. See section 16 for Apple Health data on iPhone.',
    'ja': '広告の説明は広告付きのAndroid版・iPhone版に適用されます。iPhoneのヘルスケアデータについては第16節をご覧ください。',
    'zh-Hans': '广告说明适用于含广告的 Android 和 iPhone 版本。iPhone 上的 Apple 健康数据请参阅第16节。',
    'zh-Hant': '廣告說明適用於含廣告的 Android 和 iPhone 版本。iPhone 的 Apple 健康資料請參閱第16節。',
    'es': 'El aviso publicitario se aplica a las versiones de Android y iPhone con anuncios. Consulta el apartado 16 para los datos de Salud de Apple en iPhone.',
    'vi': 'Thông báo quảng cáo áp dụng cho các phiên bản Android và iPhone có quảng cáo. Xem mục 16 về dữ liệu Sức khỏe Apple trên iPhone.',
}
NFC_SCOPE = {
    'ko': 'NFC 태그를 등록해 미션을 여는 기능은 Android 버전에서 지원합니다. 모티두잇 iOS 1.0에서는 이 기능을 제공하지 않습니다.',
    'en': 'Registering and using NFC tags to open missions is supported on Android. MotiDoit for iOS 1.0 does not include this feature.',
    'ja': 'NFCタグを登録してミッションを開く機能はAndroid版で利用できます。MotiDoitのiOS版1.0には、この機能はありません。',
    'zh-Hans': 'Android 版支持注册 NFC 标签并使用标签打开任务。MotiDoit iOS 1.0 不提供此功能。',
    'zh-Hant': 'Android 版支援註冊 NFC 標籤並使用標籤開啟任務。MotiDoit iOS 1.0 不提供此功能。',
    'es': 'En Android puedes registrar etiquetas NFC y usarlas para abrir misiones. MotiDoit para iOS 1.0 no incluye esta función.',
    'vi': 'Phiên bản Android hỗ trợ đăng ký và dùng thẻ NFC để mở nhiệm vụ. MotiDoit trên iOS 1.0 không có tính năng này.',
}
CLARIFICATIONS = {
    'ko': '설명 보완: 2026년 12월 11일',
    'en': 'Clarified December 11, 2026',
    'ja': '説明補足：2026年12月11日',
    'zh-Hans': '说明补充：2026年12月11日',
    'zh-Hant': '說明補充：2026年12月11日',
    'es': 'Aclarado el 11 de diciembre de 2026',
    'vi': 'Làm rõ nội dung ngày 11 tháng 12 năm 2026',
}
e = html.escape

def article(code, sections, expected=16, scope_note=None):
    assert len(sections) == expected, (code, f'expected {expected} sections')
    result = f'<article id="{code}" lang="{code}">'
    if scope_note:
        result += f'<p data-platform-scope="nfc">{e(scope_note)}</p>\n'
    for section in sections:
        result += '<section><h2>' + e(section['title']) + '</h2>'
        result += ''.join('<p>' + e(p) + '</p>' for p in section['paragraphs'])
        if section['bullets']:
            result += '<ul>' + ''.join('<li>' + e(p) + '</li>' for p in section['bullets']) + '</ul>'
        result += '</section>\n'
    return result + '</article>'

def app_navigation(current, path, base=LEGACY_BASE):
    motidoti = ('https://opensky.co.kr/motidoti/privacy/' if base == COMPANY_BASE
                else 'https://kizwond.github.io/dotimoti-legal/dotimoti/privacy/')
    return '<nav class="apps" aria-label="Doti apps">' + ''.join(
        f'<a href="{url}{path}"'
        + (' aria-current="page"' if app == current else '') + f'>{label}</a>'
        for app, label, url in [('dotidoit', 'MotiDoit', base), ('dotimoti', 'MotiDoti', motidoti)]) + '</nav>'


def render(language, sources, base):
    code, path, name, title, effective = language
    nav = ''.join(f'<a href="{base}{p}" lang="{c}" hreflang="{c}"' + (' aria-current="page"' if c == code else '') + f'>{e(n)}</a>' for c,p,n,_,_ in LANGUAGES)
    alternates = ''.join(f'<link rel="alternate" hreflang="{c}" href="{base}{p}">' for c,p,_,_,_ in LANGUAGES)
    apps = app_navigation("dotidoit", path, base)
    wordmark_url = f'{"../" if path else "./"}{WORDMARK}?v={WORDMARK_KEY}'
    content = article(code, sources[code], scope_note=NFC_SCOPE[code])
    # Preserve the historic root #ko and #en anchors used by existing installations/bookmarks.
    if code == 'ko':
        content += '<div class="divider"><h2>English · Privacy Policy</h2></div>' + article('en', sources['en'], scope_note=NFC_SCOPE['en'])
    return f'''<!doctype html>
<html lang="{code}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>MotiDoit · {e(title)}</title><link rel="canonical" href="{base}{path}">{alternates}
<link rel="alternate" hreflang="x-default" href="{base}">
<style>
*{{box-sizing:border-box}}body{{margin:0;background:#fbfdfc;color:#17202f;font-family:system-ui,-apple-system,"Segoe UI",sans-serif;line-height:1.75;overflow-wrap:anywhere}}main{{max-width:920px;margin:auto;padding:40px 20px 72px}}header,footer{{border-bottom:1px solid #e4e7ec;padding-bottom:24px;margin-bottom:28px}}h1{{font-size:clamp(30px,6vw,54px);line-height:1.2;letter-spacing:-.03em}}h2{{font-size:24px;margin:32px 0 12px;line-height:1.4}}p,li{{font-size:16px}}p{{margin:0 0 14px}}ul{{padding-left:22px}}nav{{display:flex;flex-wrap:wrap;gap:8px 16px}}a{{color:#115e59}}a[aria-current]{{font-weight:800}}.muted,footer{{color:#667085}}.divider{{border-top:1px solid #e4e7ec;margin-top:52px;padding-top:20px}}footer{{border-top:1px solid #e4e7ec;border-bottom:0;margin-top:40px;padding-top:20px}}
.wordmark{{display:block;width:120px;max-width:100%;height:auto;margin-bottom:10px}}
</style></head><body><main><header><img class="wordmark" src="{wordmark_url}" width="120" height="27" alt=""><p class="muted">MotiDoit · {e("주식회사 오픈스카이" if code == "ko" else "OpenSky Co., Ltd.")}</p><h1>{e(title)}</h1><p>{e(effective)}</p><p>{e(NOTICES[code])}</p><p>{e(CLARIFICATIONS[code])}</p>{apps}<nav aria-label="{e(LANGUAGE_LABELS[code])}">{nav}</nav></header>
{content}
<footer>© {e("주식회사 오픈스카이" if code == "ko" else "OpenSky Co., Ltd.")} · <a href="mailto:moti-support@opensky.co.kr">moti-support@opensky.co.kr</a></footer></main></body></html>
'''

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--check', action='store_true')
    parser.add_argument('--company-site-root', type=Path)
    args = parser.parse_args()
    sources = {code: json.loads((ROOT/'policy'/f'{code}.json').read_text()) for code,_,_,_,_ in LANGUAGES}
    directory = ROOT/'dotidoit/privacy'
    base = LEGACY_BASE
    if args.company_site_root:
        directory = args.company_site_root/'motidoit/privacy'
        base = COMPANY_BASE
        asset = directory/WORDMARK
        source = (ROOT/'dotidoit/privacy'/WORDMARK).read_bytes()
        if args.check:
            assert asset.read_bytes() == source, str(asset) + ' is out of date'
        else:
            directory.mkdir(parents=True, exist_ok=True)
            asset.write_bytes(source)
    for language in LANGUAGES:
        output = directory/language[1]/'index.html'
        rendered = render(language, sources, base)
        if args.check:
            assert output.read_text() == rendered, str(output) + ' is out of date'
        else:
            output.parent.mkdir(parents=True, exist_ok=True)
            output.write_text(rendered)
    print('Verified seven policies, 16 sections each, and legacy root anchors' if args.check else 'Rendered seven policies')

if __name__ == '__main__': main()
