#!/usr/bin/env python3
"""Render the current and archived public Moti policies."""
import argparse,json,re
from hashlib import sha256
from pathlib import Path
from shutil import copyfile
from build_privacy import ROOT,LANGUAGES,LANGUAGE_LABELS,COMPANY_BASE as DOIT_COMPANY_BASE,article,app_navigation,e
BASE='https://kizwond.github.io/dotimoti-legal/dotimoti/privacy/'
COMPANY_BASE='https://opensky.co.kr/motidoti/privacy/'
WORDMARK='motidoti-wordmark.svg'
WORDMARK_KEY=sha256((ROOT/'dotimoti/privacy'/WORDMARK).read_bytes()).hexdigest()[:12]
PREVIOUS_POLICY='2026-11-27'
PRE_ADS_ARCHIVE='before-advertising'
AD_TRANSFER_INFO='https://business.safety.google/adsdatatransfers/'
AD_PROVIDER_NOTICE={
    'ko': '대한민국 결제 프로필에 적용되는 Google 표준 약관의 AdMob 계약 법인은 Google Asia Pacific Pte. Ltd.입니다. 광고가 포함된 버전에서 Google은 표준 광고 게재에 필요한 데이터를 독립적으로 처리하며, 해당 데이터는 대한민국 밖의 Google 데이터센터에서 처리될 수 있습니다. Google의 광고 데이터 국외 처리 안내',
    'en': 'The AdMob contracting entity under Google’s standard terms for our South Korean payments profile is Google Asia Pacific Pte. Ltd. In versions with ads, Google acts as an independent controller for standard ad serving, and related data may be processed at Google data centers outside South Korea. Google’s information on international transfers of advertising data',
    'ja': '韓国のお支払いプロファイルに適用されるGoogleの標準利用規約では、AdMobの契約相手はGoogle Asia Pacific Pte. Ltd.です。広告を含むバージョンでは、Googleが通常の広告配信に必要なデータを独立した管理者として処理し、そのデータは韓国外のGoogleデータセンターで処理される場合があります。広告データの国外移転に関するGoogleの案内',
    'zh-Hans': '根据适用于韩国付款资料的 Google 标准条款，AdMob 的签约实体为 Google Asia Pacific Pte. Ltd.。在含广告的版本中，Google 作为独立的数据控制者处理标准广告投放所需的数据，相关数据可能在韩国境外的 Google 数据中心处理。Google 关于广告数据跨境传输的说明',
    'zh-Hant': '依照適用於韓國付款資料的 Google 標準條款，AdMob 的簽約實體為 Google Asia Pacific Pte. Ltd.。在含廣告的版本中，Google 以獨立資料控制者的身分處理標準廣告放送所需的資料，相關資料可能在韓國境外的 Google 資料中心處理。Google 關於廣告資料跨境傳輸的說明',
    'es': 'Según las condiciones estándar de Google para nuestro perfil de pagos de Corea del Sur, la entidad contratante de AdMob es Google Asia Pacific Pte. Ltd. En las versiones con anuncios, Google actúa como responsable independiente para la publicación habitual de anuncios. Los datos relacionados pueden tratarse en centros de datos de Google fuera de Corea del Sur. Información de Google sobre las transferencias internacionales de datos publicitarios',
    'vi': 'Theo điều khoản tiêu chuẩn của Google áp dụng cho hồ sơ thanh toán tại Hàn Quốc, pháp nhân ký hợp đồng AdMob là Google Asia Pacific Pte. Ltd. Trong phiên bản có quảng cáo, Google là bên kiểm soát dữ liệu độc lập đối với việc phân phối quảng cáo thông thường. Dữ liệu liên quan có thể được xử lý tại các trung tâm dữ liệu của Google bên ngoài Hàn Quốc. Thông tin của Google về việc chuyển dữ liệu quảng cáo ra nước ngoài',
}
HISTORY_LABELS={
    'ko': ('이전 개인정보처리방침', '현재 개인정보처리방침', '측정 경로의 처리 방식을 변경했습니다. GPS 원본과 지도 이미지는 계정 서버에 저장하지 않으며, 사진에는 경로선을 선택해 추가할 수 있습니다.'),
    'en': ('Previous privacy policy', 'Current privacy policy', 'We changed how activity routes are handled. The account server does not store raw GPS data or map images. You can choose to add a route outline to a photo.'),
    'ja': ('以前のプライバシーポリシー', '現在のプライバシーポリシー', '測定ルートの取り扱いを変更しました。アカウントサーバーにはGPSの生データや地図画像を保存しません。写真にルートの線を追加できます。'),
    'zh-Hans': ('此前的隐私政策', '当前隐私政策', '我们更改了测量路线的处理方式。账号服务器不保存原始 GPS 数据或地图图片。你可以选择在照片中添加路线轮廓。'),
    'zh-Hant': ('先前的隱私權政策', '現行的隱私權政策', '我們已變更測量路線的處理方式。帳號伺服器不會儲存原始 GPS 資料或地圖圖片。你可以選擇將路線輪廓加到照片上。'),
    'es': ('Política de privacidad anterior', 'Política de privacidad vigente', 'Cambiamos cómo se procesan las rutas de actividad. El servidor de cuentas no guarda datos GPS sin procesar ni imágenes de mapas. Puedes añadir el trazado a una foto.'),
    'vi': ('Chính sách quyền riêng tư trước đây', 'Chính sách quyền riêng tư hiện hành', 'Chúng tôi đã thay đổi cách xử lý lộ trình đo. Máy chủ tài khoản không lưu dữ liệu GPS thô hoặc ảnh bản đồ. Bạn có thể thêm đường lộ trình vào ảnh.'),
}

def public_sections(code, sections, archived=False):
    if archived or len(sections) == 20:
        return sections
    advertising=sections[-1]
    clarification=f'{AD_PROVIDER_NOTICE[code]} ({AD_TRANSFER_INFO})'
    return [*sections[:-1], {**advertising, 'paragraphs': [*advertising['paragraphs'], clarification]}]

def render(language, source, base=BASE, archived=False):
    code,path,name,title,_=language
    assert source['language']==code and source['publicUrl'] in (BASE+path, COMPANY_BASE+path)
    assert re.fullmatch(r'\d{4}-\d{2}-\d{2}',source['effectiveDate'])
    assert len(source['sections']) in (20,21)
    nav=''.join(f'<a href="{base}{p}" lang="{c}" hreflang="{c}"'+(' aria-current="page"' if c==code else '')+f'>{e(n)}</a>' for c,p,n,_,_ in LANGUAGES)
    alternates=''.join(f'<link rel="alternate" hreflang="{c}" href="{base}{p}">' for c,p,_,_,_ in LANGUAGES)
    company=base.startswith(COMPANY_BASE)
    policy_base=COMPANY_BASE if company else BASE
    apps=app_navigation('dotimoti',path,DOIT_COMPANY_BASE) if company else app_navigation('dotimoti',path)
    sections=public_sections(code, source['sections'], archived)
    content=article(code,sections,expected=len(source['sections']))
    wordmark_url=f'{policy_base}{WORDMARK}?v={WORDMARK_KEY}'
    previous, current, change=HISTORY_LABELS[code]
    if archived:
        history=f'<p><a href="{policy_base}{path}">{e(current)}</a></p>'
    else:
        previous_url=f'{policy_base}archive/{PREVIOUS_POLICY}/{path}'
        history=f'<p>{e(change)}</p><p><a href="{previous_url}">{e(previous)} · {PREVIOUS_POLICY}</a></p>'
        if len(source['sections']) == 21:
            before_ads_url=f'{policy_base}archive/{PRE_ADS_ARCHIVE}/{path}'
            history+=f'<p><a href="{before_ads_url}">{e(previous)} · 2026-12-15</a></p>'
    return f'''<!doctype html>
<html lang="{code}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>MotiDoti · {e(title)}</title><link rel="canonical" href="{base}{path}">{alternates}
<link rel="alternate" hreflang="x-default" href="{base}">
<style>
*{{box-sizing:border-box}}body{{margin:0;background:#f5f8fb;color:#183444;font-family:system-ui,-apple-system,"Segoe UI",sans-serif;line-height:1.8;overflow-wrap:anywhere}}main{{max-width:920px;margin:auto;padding:32px 20px 64px}}header{{border-bottom:1px solid #d7e1e9;padding-bottom:24px}}h1{{font-size:clamp(28px,6vw,44px);line-height:1.25;letter-spacing:-.03em}}h2{{font-size:22px;margin:32px 0 12px;line-height:1.45}}p,li{{font-size:16px}}p{{margin:0 0 14px}}ul{{padding-left:22px}}nav{{display:flex;flex-wrap:wrap;gap:8px 16px;margin:12px 0}}a{{color:#285575}}a[aria-current]{{font-weight:800;text-decoration-thickness:3px;text-underline-offset:6px}}.muted,footer{{color:#536b7c}}footer{{border-top:1px solid #d7e1e9;margin-top:40px;padding-top:20px}}a:focus-visible{{outline:3px solid #f47a2b;outline-offset:4px}}
.wordmark{{display:block;width:120px;max-width:100%;height:auto;margin-bottom:10px}}
</style></head><body><main><header><img class="wordmark" src="{wordmark_url}" width="120" height="27" alt=""><p class="muted">MotiDoti · {e("주식회사 오픈스카이" if code == "ko" else "OpenSky Co., Ltd.")}</p><h1>{e(title)}</h1><p><time datetime="{source['effectiveDate']}">{source['effectiveDate']}</time></p><p class="muted">MotiDoti · Play: com.opensky.motidoti</p>{history}{apps}<nav aria-label="{e(LANGUAGE_LABELS[code])}">{nav}</nav></header>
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
    policies=ROOT/'policy/dotimoti'
    revisions=(
        (policies, output, base, False),
        (policies/'archive'/PREVIOUS_POLICY, output/'archive'/PREVIOUS_POLICY,
         f'{base}archive/{PREVIOUS_POLICY}/', True),
        (policies/'archive'/PRE_ADS_ARCHIVE, output/'archive'/PRE_ADS_ARCHIVE,
         f'{base}archive/{PRE_ADS_ARCHIVE}/', True),
    )
    for sources, pages, page_base, archived in revisions:
        for language in LANGUAGES:
            source=json.loads((sources/f'{language[0]}.json').read_text())
            if archived:
                assert source['effectiveDate'] in (PREVIOUS_POLICY,'2026-12-15')
                assert len(source['sections'])==20
            target=pages/language[1]/'index.html'
            rendered=render(language, source, page_base, archived)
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
