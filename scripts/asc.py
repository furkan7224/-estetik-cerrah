#!/usr/bin/env python3
"""Estetik Cerrah · App Store Connect API
Kullanım: asc.py durum | kurulum | gonder | geri_cek | yayinla
Ortam: APP_STORE_KEY_ID, APP_STORE_ISSUER_ID, APP_STORE_KEY_PATH, VERSION, (REVIEW_NAME, REVIEW_PHONE, REVIEW_EMAIL)
"""
import os, sys, time, json, hashlib, glob
import jwt, requests

BUNDLE = 'com.gulergamestudios.estetikcerrah'
VERSION = os.environ.get('VERSION', '1.0.0')
PRIVACY_URL = os.environ.get('PRIVACY_URL', 'https://gulerstudio.dev/estetik-cerrah/gizlilik.html')
SUPPORT_URL = os.environ.get('SUPPORT_URL', PRIVACY_URL)
MARKETING_URL = os.environ.get('MARKETING_URL', 'https://furkan7224.github.io')
BASE = 'https://api.appstoreconnect.apple.com'
MODE = sys.argv[1] if len(sys.argv) > 1 else 'durum'
SHOTS = sorted(glob.glob('magaza-paketi/ekran/appstore-ekran-*.jpg'), key=lambda p: int(p.split('-')[-1].split('.')[0]))

TEXT = {
    'tr': {
        'name': 'Estetik Cerrah Simülatörü',
        'subtitle': 'Klinik kur, ameliyat yap',
        'promo': 'Bakımsız bir poliklinikten dünyanın en iyi estetik enstitüsüne! Ameliyatları kendi ellerinle yap, kliniğini kur, Glowgram\'da ünlen.',
        'keywords': 'estetik,cerrah,doktor,hastane,ameliyat,simülasyon,klinik,burun,güzellik,kariyer,hekim,tıp,makyaj',
        'desc': (
            "Bakımsız bir poliklinikte asistan doktor olarak başla, dünyanın en iyi estetik enstitüsünde zirveye çık!\n\n"
            "AMELİYATLARI KENDİN YAP\n"
            "• Burun estetiği, dudak dolgusu, botoks, saç ekimi, göz kapağı, kepçe kulak, liposuction, meme ve kalça estetiği, boy uzatma.\n"
            "• Anestezi dozunu ayarla, kesiyi çiz, dokuyu şekillendir, profesyonel dikiş at.\n"
            "• Sonucu hastanın kendi fotoğrafında gerçekçi önce / sonra olarak gör.\n"
            "• Kanama, tansiyon düşüşü, elektrik kesintisi: ameliyat sırasında krizleri yönet.\n\n"
            "HER HASTA FARKLI\n"
            "• Dünyanın dört bir yanından sağlık turistleri, fenomenler, gizli ünlüler ve acil vakalar.\n"
            "• Hasta dosyasını incele, fiyatı belirle, gerçekçi olmayan beklentilere hayır de.\n"
            "• Kontrole dönen hastalar, teşekkür hediyeleri ve bazen davalar.\n\n"
            "KARİYER VE KENDİ KLİNİĞİN\n"
            "• Altı kademeli hastane yolculuğu: poliklinikten devlet hastanesine, lüks özel hastanelerden dünya klasına.\n"
            "• Kendi kliniğini kur: adını ve semtini seç, asistan doktor, hemşire ve resepsiyonist tut, VIP oda kur.\n"
            "• Şehir liginde rakip cerrahlarla yarış, haftalık hedefleri tamamla. Her hafta yeni bir sezon: düğün, yaz, bayram, sağlık turizmi.\n\n"
            "LÜKS BİR HAYAT\n"
            "• Kiralık daireden tarihi yalıya, ikinci el hatchback'ten hiper otomobile. Al, sat, değiştir.\n"
            "• Çevrendeki tanıdıklarla görüş, sevgili ol, birlikte yemeğe ve tatile git.\n"
            "• Glowgram'da önce / sonra paylaş, takipçi kazan, viral ol.\n\n"
            "Kendi doktorunu tasarla, iki farklı arayüz arasından seç: şık Klinik Dergi ya da renkli 3D Oyun.\n\n"
            "Oyundaki tüm kişiler, hastaneler ve olaylar kurgusaldır. Oyun tıbbi bilgi veya tavsiye sunmaz."),
    },
    'en-US': {
        'name': 'Aesthetic Surgeon Simulator',
        'subtitle': 'Open a clinic, do surgery',
        'promo': 'From a run-down clinic to the world\'s best aesthetic institute! Operate with your own hands, open your clinic and go viral.',
        'keywords': 'plastic,surgeon,doctor,hospital,surgery,simulator,clinic,beauty,makeover,career,medical,nose',
        'desc': (
            "Start as an assistant doctor in a run-down clinic and rise to the top of the world's best aesthetic institute!\n\n"
            "OPERATE YOURSELF\n"
            "• Nose jobs, lip fillers, botox, hair transplants, eyelids, ear pinning, liposuction, breast and buttock surgery, limb lengthening.\n"
            "• Dose the anesthesia, draw the incision, shape the tissue and stitch like a pro.\n"
            "• See realistic before / after results on the patient's own photo.\n"
            "• Handle bleeding, blood pressure drops and power cuts mid-surgery.\n\n"
            "EVERY PATIENT IS DIFFERENT\n"
            "• Health tourists, influencers, secret celebrities and emergencies.\n"
            "• Review the file, set your price, say no to unrealistic wishes.\n\n"
            "CAREER AND YOUR OWN CLINIC\n"
            "• Six hospital tiers, from a shabby clinic to world class.\n"
            "• Open your own clinic: pick its name and district, hire staff, build a VIP room.\n"
            "• Compete with rival surgeons in a weekly city league and seasonal events.\n\n"
            "A LUXURY LIFE\n"
            "• Buy, sell and trade homes and cars, date, travel and share on Glowgram.\n\n"
            "All people, hospitals and events are fictional. The game does not provide medical advice.\n"
            "The game is currently in Turkish."),
    },
}


def token():
    key = open(os.environ['APP_STORE_KEY_PATH']).read()
    now = int(time.time())
    return jwt.encode({'iss': os.environ['APP_STORE_ISSUER_ID'], 'iat': now, 'exp': now + 1100, 'aud': 'appstoreconnect-v1'},
                      key, algorithm='ES256', headers={'kid': os.environ['APP_STORE_KEY_ID'], 'typ': 'JWT'})


S = requests.Session()


def call(method, path, body=None, ok=(200, 201, 204), soft=False):
    url = path if path.startswith('http') else BASE + path
    r = S.request(method, url, json=body, headers={'Authorization': 'Bearer ' + token(), 'Content-Type': 'application/json'})
    if r.status_code not in ok:
        print('HATA', method, path, r.status_code, r.text[:1200])
        if soft:
            return None
        raise SystemExit(1)
    return r.json() if r.text else {}


def log(*a):
    print('•', *a, flush=True)


def app_id():
    r = call('GET', f'/v1/apps?filter[bundleId]={BUNDLE}')
    if not r['data']:
        raise SystemExit(f'App Store Connect\'te {BUNDLE} paket kimlikli uygulama yok. Önce uygulamayı oluştur (APP-STORE-REHBERI.md 2. adım).')
    return r['data'][0]['id']


def version(aid):
    r = call('GET', f'/v1/apps/{aid}/appStoreVersions?filter[platform]=IOS&limit=10')
    for v in r['data']:
        if v['attributes']['versionString'] == VERSION:
            return v
    for v in r['data']:
        if v['attributes']['appStoreState'] in ('PREPARE_FOR_SUBMISSION', 'DEVELOPER_REJECTED', 'REJECTED', 'METADATA_REJECTED'):
            return call('PATCH', f"/v1/appStoreVersions/{v['id']}", {'data': {'type': 'appStoreVersions', 'id': v['id'], 'attributes': {'versionString': VERSION}}})['data']
    return call('POST', '/v1/appStoreVersions', {'data': {'type': 'appStoreVersions', 'attributes': {'platform': 'IOS', 'versionString': VERSION, 'releaseType': 'AFTER_APPROVAL'},
                                                         'relationships': {'app': {'data': {'type': 'apps', 'id': aid}}}}})['data']


def step(name, fn):
    try:
        fn(); log('TAMAM:', name)
    except SystemExit:
        log('ELLE YAPILACAK:', name, '(yukarıdaki HATA satırına bak)')
    except Exception as e:
        log('ELLE YAPILACAK:', name, str(e)[:300])


def kurulum():
    aid = app_id(); log('Uygulama', aid)
    v = version(aid); vid = v['id']; log('Sürüm', VERSION, v['attributes']['appStoreState'])
    infos = call('GET', f'/v1/apps/{aid}/appInfos')['data']
    info = [i for i in infos if i['attributes'].get('appStoreState') != 'READY_FOR_SALE'] or infos
    iid = info[0]['id']

    def app_attrs():
        call('PATCH', f'/v1/apps/{aid}', {'data': {'type': 'apps', 'id': aid, 'attributes': {'primaryLocale': 'tr', 'contentRightsDeclaration': 'DOES_NOT_USE_THIRD_PARTY_CONTENT'}}})

    def categories():
        call('PATCH', f'/v1/appInfos/{iid}', {'data': {'type': 'appInfos', 'id': iid, 'relationships': {
            'primaryCategory': {'data': {'type': 'appCategories', 'id': 'GAMES'}},
            'primarySubcategoryOne': {'data': {'type': 'appCategories', 'id': 'GAMES_ROLE_PLAYING'}},
            'primarySubcategoryTwo': {'data': {'type': 'appCategories', 'id': 'GAMES_SIMULATION'}}}}})

    def info_locs():
        have = {l['attributes']['locale']: l for l in call('GET', f'/v1/appInfos/{iid}/appInfoLocalizations')['data']}
        for loc, t in TEXT.items():
            attrs = {'name': t['name'], 'subtitle': t['subtitle'], 'privacyPolicyUrl': PRIVACY_URL}
            if loc in have:
                call('PATCH', f"/v1/appInfoLocalizations/{have[loc]['id']}", {'data': {'type': 'appInfoLocalizations', 'id': have[loc]['id'], 'attributes': attrs}})
            else:
                call('POST', '/v1/appInfoLocalizations', {'data': {'type': 'appInfoLocalizations', 'attributes': dict(attrs, locale=loc),
                     'relationships': {'appInfo': {'data': {'type': 'appInfos', 'id': iid}}}}})

    def ver_locs():
        have = {l['attributes']['locale']: l for l in call('GET', f'/v1/appStoreVersions/{vid}/appStoreVersionLocalizations')['data']}
        for loc, t in TEXT.items():
            attrs = {'description': t['desc'], 'keywords': t['keywords'], 'promotionalText': t['promo'], 'supportUrl': SUPPORT_URL, 'marketingUrl': MARKETING_URL}
            if loc in have:
                call('PATCH', f"/v1/appStoreVersionLocalizations/{have[loc]['id']}", {'data': {'type': 'appStoreVersionLocalizations', 'id': have[loc]['id'], 'attributes': attrs}})
            else:
                call('POST', '/v1/appStoreVersionLocalizations', {'data': {'type': 'appStoreVersionLocalizations', 'attributes': dict(attrs, locale=loc),
                     'relationships': {'appStoreVersion': {'data': {'type': 'appStoreVersions', 'id': vid}}}}})

    def copyright_():
        call('PATCH', f'/v1/appStoreVersions/{vid}', {'data': {'type': 'appStoreVersions', 'id': vid, 'attributes': {'copyright': '2026 Guler Game Studios', 'releaseType': 'AFTER_APPROVAL'}}})

    def age():
        ad = call('GET', f'/v1/appInfos/{iid}/ageRatingDeclaration')['data']
        base = {'alcoholTobaccoOrDrugUseOrReferences': 'INFREQUENT_OR_MILD', 'contests': 'NONE', 'gamblingSimulated': 'NONE',
                'horrorOrFearThemes': 'NONE', 'matureOrSuggestiveThemes': 'INFREQUENT_OR_MILD', 'medicalOrTreatmentInformation': 'INFREQUENT_OR_MILD',
                'profanityOrCrudeHumor': 'NONE', 'sexualContentGraphicAndNudity': 'NONE', 'sexualContentOrNudity': 'NONE',
                'violenceCartoonOrFantasy': 'NONE', 'violenceRealistic': 'NONE', 'violenceRealisticProlongedGraphicOrSadistic': 'NONE',
                'gambling': False, 'unrestrictedWebAccess': False, 'lootBox': False}
        extra = {'messagingAndChat': False, 'userGeneratedContent': False, 'advertising': True, 'parentalControls': False,
                 'ageAssurance': False, 'healthOrWellnessTopics': True, 'gunsOrOtherWeapons': 'NONE'}
        attrs = dict(base, **extra, socialMedia=False)
        for _ in range(12):
            r = S.request('PATCH', BASE + f"/v1/ageRatingDeclarations/{ad['id']}", json={'data': {'type': 'ageRatingDeclarations', 'id': ad['id'], 'attributes': attrs}},
                          headers={'Authorization': 'Bearer ' + token(), 'Content-Type': 'application/json'})
            if r.status_code < 300:
                log('Yaş bilgileri:', ', '.join(f'{k}={v}' for k, v in attrs.items() if v not in (False, 'NONE'))); return
            errs = r.json().get('errors', [])
            fixed = False
            for e in errs:
                ptr = (e.get('source') or {}).get('pointer', '').split('/')[-1]
                if not ptr:
                    continue
                if e.get('code', '').endswith('REQUIRED') and ptr not in attrs:
                    attrs[ptr] = False; fixed = True
                elif ptr in attrs:
                    cur = attrs.pop(ptr)
                    if isinstance(cur, bool):
                        attrs[ptr] = 'NONE'
                    elif e.get('code', '').endswith('REQUIRED'):
                        attrs[ptr] = False
                    fixed = True
            if not fixed:
                print('HATA', r.status_code, r.text[:800]); raise SystemExit(1)
        raise SystemExit(1)

    def review():
        nm = (os.environ.get('REVIEW_NAME') or '').strip()
        if not nm:
            raise Exception('İnceleme iletişim bilgisi girilmedi (ad / telefon / e-posta)')
        first, _, last = nm.partition(' ')
        attrs = {'contactFirstName': first, 'contactLastName': last or first, 'contactPhone': os.environ.get('REVIEW_PHONE', ''),
                 'contactEmail': os.environ.get('REVIEW_EMAIL', ''), 'demoAccountRequired': False,
                 'notes': ('Offline single-player simulation game. No account, no ads, no purchases, no data collection. '
                           'All patients, people and the in-game social network "Glowgram" are fictional; "share" actions stay inside the game. '
                           'The game is in Turkish: tap "YENİ KARİYER" (New career), then "MUAYENEYE AL" (Take patient) to play.')}
        ex = call('GET', f'/v1/appStoreVersions/{vid}/appStoreReviewDetail', ok=(200, 404))
        if ex.get('data'):
            call('PATCH', f"/v1/appStoreReviewDetails/{ex['data']['id']}", {'data': {'type': 'appStoreReviewDetails', 'id': ex['data']['id'], 'attributes': attrs}})
        else:
            call('POST', '/v1/appStoreReviewDetails', {'data': {'type': 'appStoreReviewDetails', 'attributes': attrs,
                 'relationships': {'appStoreVersion': {'data': {'type': 'appStoreVersions', 'id': vid}}}}})

    def price():
        pts = call('GET', f'/v1/apps/{aid}/appPricePoints?filter[territory]=TUR&limit=200')['data']
        free = [p for p in pts if float(p['attributes'].get('customerPrice') or 0) == 0]
        if not free:
            raise Exception('Ücretsiz fiyat noktası bulunamadı')
        call('POST', '/v1/appPriceSchedules', {'data': {'type': 'appPriceSchedules', 'relationships': {
            'app': {'data': {'type': 'apps', 'id': aid}}, 'baseTerritory': {'data': {'type': 'territories', 'id': 'TUR'}},
            'manualPrices': {'data': [{'type': 'appPrices', 'id': '${p1}'}]}}},
            'included': [{'type': 'appPrices', 'id': '${p1}', 'attributes': {'startDate': None},
                          'relationships': {'appPricePoint': {'data': {'type': 'appPricePoints', 'id': free[0]['id']}}}}]}, ok=(200, 201, 409))

    def availability():
        ex = call('GET', f'/v1/apps/{aid}/appAvailabilityV2', ok=(200, 404))
        if ex.get('data'):
            log('Satış ülkeleri zaten ayarlı'); return
        terr = []; url = '/v1/territories?limit=200'
        while url:
            r = call('GET', url); terr += [t['id'] for t in r['data']]
            nxt = r.get('links', {}).get('next'); url = nxt.replace(BASE, '') if nxt else None
        inc = [{'type': 'territoryAvailabilities', 'id': f'${{t{i}}}', 'attributes': {'available': True},
                'relationships': {'territory': {'data': {'type': 'territories', 'id': t}}}} for i, t in enumerate(terr)]
        call('POST', '/v2/appAvailabilities', {'data': {'type': 'appAvailabilities', 'attributes': {'availableInNewTerritories': True},
             'relationships': {'app': {'data': {'type': 'apps', 'id': aid}},
                               'territoryAvailabilities': {'data': [{'type': 'territoryAvailabilities', 'id': x['id']} for x in inc]}}},
             'included': inc}, ok=(200, 201, 409))
        log('Satış ülkeleri:', len(terr))

    def screenshots():
        upload_shots(vid)

    for n, f in [('Telif ve içerik hakları', app_attrs), ('Kategori: Oyun > Rol Yapma + Simülasyon', categories), ('Ad, alt başlık, gizlilik URL', info_locs),
                 ('Açıklama, anahtar kelimeler', ver_locs), ('Telif satırı', copyright_), ('Yaş derecelendirmesi', age),
                 ('İnceleme iletişim bilgisi', review), ('Fiyat: Ücretsiz', price), ('Satış ülkeleri', availability), ('Ekran görüntüleri', screenshots)]:
        step(n, f)
    log('Kurulum bitti. "Uygulama Gizliliği" bölümünü App Store Connect\'te elle doldur: "Veri toplamıyoruz".')


def upload_shots(vid):
    if not SHOTS:
        raise Exception('Ekran görüntüsü yok')
    locs = call('GET', f'/v1/appStoreVersions/{vid}/appStoreVersionLocalizations')['data']
    for l in locs:
        sets = call('GET', f"/v1/appStoreVersionLocalizations/{l['id']}/appScreenshotSets")['data']
        st = [x for x in sets if x['attributes']['screenshotDisplayType'] == 'APP_IPHONE_67']
        if st:
            sid = st[0]['id']
            for old in call('GET', f'/v1/appScreenshotSets/{sid}/appScreenshots')['data']:
                call('DELETE', f"/v1/appScreenshots/{old['id']}")
        else:
            sid = call('POST', '/v1/appScreenshotSets', {'data': {'type': 'appScreenshotSets', 'attributes': {'screenshotDisplayType': 'APP_IPHONE_67'},
                       'relationships': {'appStoreVersionLocalization': {'data': {'type': 'appStoreVersionLocalizations', 'id': l['id']}}}}})['data']['id']
        for path in SHOTS:
            data = open(path, 'rb').read()
            r = call('POST', '/v1/appScreenshots', {'data': {'type': 'appScreenshots', 'attributes': {'fileName': os.path.basename(path), 'fileSize': len(data)},
                     'relationships': {'appScreenshotSet': {'data': {'type': 'appScreenshotSets', 'id': sid}}}}})['data']
            for op in r['attributes']['uploadOperations']:
                q = requests.request(op['method'], op['url'], data=data[op['offset']:op['offset'] + op['length']],
                                     headers={h['name']: h['value'] for h in op['requestHeaders']})
                if q.status_code >= 300:
                    raise Exception(f'Yükleme hatası {q.status_code}')
            call('PATCH', f"/v1/appScreenshots/{r['id']}", {'data': {'type': 'appScreenshots', 'id': r['id'],
                 'attributes': {'uploaded': True, 'sourceFileChecksum': hashlib.md5(data).hexdigest()}}})
        log('Ekran görüntüleri yüklendi:', l['attributes']['locale'], len(SHOTS))



def ekranlar():
    aid = app_id(); v = version(aid); log('Sürüm', VERSION, v['attributes']['appStoreState'])
    upload_shots(v['id'])


# ================= UYGULAMA İÇİ SATIN ALMALAR =================
IAPS = [
    {'key': 'noads', 'pid': BUNDLE + '.reklamsiz', 'type': 'NON_CONSUMABLE', 'ref': 'Reklamsiz Paket', 'price': '99.99', 'shot': 'iap_noads.jpg',
     'tr': ('Reklamsız Paket', 'Reklamlar kalkar + 300.000 oyun parası hediye'), 'en-US': ('No Ads Pack', 'Removes ads + 300,000 game coins bonus')},
    {'key': 'pass', 'pid': BUNDLE + '.pasaport', 'type': 'NON_CONSUMABLE', 'ref': 'Premium Pasaport', 'price': '299.99', 'shot': 'iap_pass.jpg',
     'tr': ('Premium Pasaport', 'Reklamsız, mavi tik, +100 B takipçi, yeni şehirler'), 'en-US': ('Premium Passport', 'No ads, blue tick, +100K followers, new cities')},
    {'key': 'c1', 'pid': BUNDLE + '.para_1m', 'type': 'CONSUMABLE', 'ref': '1M Oyun Parasi', 'price': '99.99', 'shot': 'iap_coins.jpg',
     'tr': ('1.000.000 Oyun Parası', 'Hesabına 1.000.000 oyun parası eklenir'), 'en-US': ('1,000,000 Coins', 'Adds 1,000,000 game coins to your career')},
    {'key': 'c2', 'pid': BUNDLE + '.para_2m', 'type': 'CONSUMABLE', 'ref': '2M Oyun Parasi', 'price': '149.99', 'shot': 'iap_coins.jpg',
     'tr': ('2.000.000 Oyun Parası', 'Hesabına 2.000.000 oyun parası eklenir'), 'en-US': ('2,000,000 Coins', 'Adds 2,000,000 game coins to your career')},
]
SUB = {'pid': BUNDLE + '.elit_aylik', 'ref': 'Elit Cerrah Aylik', 'price': '149.99', 'shot': 'iap_elite.jpg',
       'tr': ('Elit Cerrah Kulübü', 'Reklamsız, %25 fazla kazanç, kriz kalkanı, VIP'), 'en-US': ('Elite Surgeon Club', 'No ads, +25% earnings, crisis shield, VIP looks')}
GROUP = {'ref': 'Elit Cerrah', 'tr': 'Elit Cerrah Kulübü', 'en-US': 'Elite Surgeon Club'}
REVIEW_NOTE = ('Ana menüde "Premium Mağaza" butonuna veya oyun içinde üst bilgi çubuğundaki altın "PREMIUM" butonuna dokunarak mağazayı açabilirsiniz. '
               'Store: tap "Premium Mağaza" on the main menu or the gold PREMIUM button in the top bar.')


def territories():
    t = [x['id'] for x in call('GET', '/v1/territories?limit=200')['data']]
    return [x for x in t if x != 'CHN']


def upload_review_shot(kind, rel, oid, fname):
    path = 'magaza-paketi/iap/' + fname
    data = open(path, 'rb').read()
    if kind == 'iap':
        cur = call('GET', f'/v2/inAppPurchases/{oid}/appStoreReviewScreenshot', soft=True, ok=(200,))
        if cur and cur.get('data'):
            return log('  inceleme görseli var')
        r = call('POST', '/v1/inAppPurchaseAppStoreReviewScreenshots', {'data': {'type': 'inAppPurchaseAppStoreReviewScreenshots', 'attributes': {'fileName': fname, 'fileSize': len(data)},
                 'relationships': {'inAppPurchaseV2': {'data': {'type': 'inAppPurchases', 'id': oid}}}}})['data']
        typ = 'inAppPurchaseAppStoreReviewScreenshots'
    else:
        cur = call('GET', f'/v1/subscriptions/{oid}/appStoreReviewScreenshot', soft=True, ok=(200,))
        if cur and cur.get('data'):
            return log('  inceleme görseli var')
        r = call('POST', '/v1/subscriptionAppStoreReviewScreenshots', {'data': {'type': 'subscriptionAppStoreReviewScreenshots', 'attributes': {'fileName': fname, 'fileSize': len(data)},
                 'relationships': {'subscription': {'data': {'type': 'subscriptions', 'id': oid}}}}})['data']
        typ = 'subscriptionAppStoreReviewScreenshots'
    for op in r['attributes']['uploadOperations']:
        q = requests.request(op['method'], op['url'], data=data[op['offset']:op['offset'] + op['length']], headers={h['name']: h['value'] for h in op['requestHeaders']})
        if q.status_code >= 300:
            raise Exception(f'Görsel yükleme hatası {q.status_code}')
    call('PATCH', f"/v1/{typ}/{r['id']}", {'data': {'type': typ, 'id': r['id'], 'attributes': {'uploaded': True, 'sourceFileChecksum': hashlib.md5(data).hexdigest()}}})
    log('  inceleme görseli yüklendi')


def iap_one(aid, P, terr):
    have = call('GET', f"/v1/apps/{aid}/inAppPurchasesV2?filter[productId]={P['pid']}&limit=5")['data']
    if have:
        iid = have[0]['id']; log(P['pid'], 'zaten var, durum:', have[0]['attributes'].get('state'))
    else:
        attrs = {'name': P['ref'], 'productId': P['pid'], 'inAppPurchaseType': P['type'], 'reviewNote': REVIEW_NOTE}
        if P['type'] == 'NON_CONSUMABLE':
            attrs['familySharable'] = False
        iid = call('POST', '/v2/inAppPurchases', {'data': {'type': 'inAppPurchases', 'attributes': attrs, 'relationships': {'app': {'data': {'type': 'apps', 'id': aid}}}}})['data']['id']
        log(P['pid'], 'oluşturuldu')
    locs = {l['attributes']['locale']: l for l in call('GET', f'/v2/inAppPurchases/{iid}/inAppPurchaseLocalizations')['data']}
    for loc in ('tr', 'en-US'):
        nm, ds = P[loc]
        if loc in locs:
            call('PATCH', f"/v1/inAppPurchaseLocalizations/{locs[loc]['id']}", {'data': {'type': 'inAppPurchaseLocalizations', 'id': locs[loc]['id'], 'attributes': {'name': nm, 'description': ds}}})
        else:
            call('POST', '/v1/inAppPurchaseLocalizations', {'data': {'type': 'inAppPurchaseLocalizations', 'attributes': {'locale': loc, 'name': nm, 'description': ds},
                 'relationships': {'inAppPurchaseV2': {'data': {'type': 'inAppPurchases', 'id': iid}}}}})
    log('  açıklamalar tamam')
    pts = call('GET', f'/v2/inAppPurchases/{iid}/pricePoints?filter[territory]=TUR&limit=8000')['data']
    pp = [x for x in pts if x['attributes']['customerPrice'] == P['price']]
    if not pp:
        near = sorted(pts, key=lambda x: abs(float(x['attributes']['customerPrice']) - float(P['price'])))[:3]
        raise Exception('Fiyat noktası yok ' + P['price'] + ' en yakın: ' + str([x['attributes']['customerPrice'] for x in near]))
    call('POST', '/v1/inAppPurchasePriceSchedules', {'data': {'type': 'inAppPurchasePriceSchedules', 'relationships': {
        'inAppPurchase': {'data': {'type': 'inAppPurchases', 'id': iid}}, 'baseTerritory': {'data': {'type': 'territories', 'id': 'TUR'}},
        'manualPrices': {'data': [{'type': 'inAppPurchasePrices', 'id': '${p1}'}]}}},
        'included': [{'type': 'inAppPurchasePrices', 'id': '${p1}', 'attributes': {'startDate': None},
                      'relationships': {'inAppPurchasePricePoint': {'data': {'type': 'inAppPurchasePricePoints', 'id': pp[0]['id']}}}}]})
    log('  fiyat: TRY', P['price'], '(diğer ülkeler otomatik)')
    av = call('GET', f'/v2/inAppPurchases/{iid}/inAppPurchaseAvailability', soft=True, ok=(200,))
    if not (av and av.get('data')):
        call('POST', '/v1/inAppPurchaseAvailabilities', {'data': {'type': 'inAppPurchaseAvailabilities', 'attributes': {'availableInNewTerritories': True},
             'relationships': {'inAppPurchase': {'data': {'type': 'inAppPurchases', 'id': iid}}, 'availableTerritories': {'data': [{'type': 'territories', 'id': t} for t in terr]}}}})
    log('  satış ülkeleri tamam')
    upload_review_shot('iap', None, iid, P['shot'])
    return iid


def sub_one(aid, terr):
    gs = call('GET', f'/v1/apps/{aid}/subscriptionGroups?limit=50')['data']
    g = [x for x in gs if x['attributes']['referenceName'] == GROUP['ref']]
    gid = g[0]['id'] if g else call('POST', '/v1/subscriptionGroups', {'data': {'type': 'subscriptionGroups', 'attributes': {'referenceName': GROUP['ref']},
                                                                            'relationships': {'app': {'data': {'type': 'apps', 'id': aid}}}}})['data']['id']
    gl = {l['attributes']['locale'] for l in call('GET', f'/v1/subscriptionGroups/{gid}/subscriptionGroupLocalizations')['data']}
    for loc in ('tr', 'en-US'):
        if loc not in gl:
            call('POST', '/v1/subscriptionGroupLocalizations', {'data': {'type': 'subscriptionGroupLocalizations', 'attributes': {'locale': loc, 'name': GROUP[loc]},
                 'relationships': {'subscriptionGroup': {'data': {'type': 'subscriptionGroups', 'id': gid}}}}})
    log('Abonelik grubu tamam')
    ss = [x for x in call('GET', f'/v1/subscriptionGroups/{gid}/subscriptions?limit=50')['data'] if x['attributes']['productId'] == SUB['pid']]
    if ss:
        sid = ss[0]['id']; log(SUB['pid'], 'zaten var, durum:', ss[0]['attributes'].get('state'))
    else:
        sid = call('POST', '/v1/subscriptions', {'data': {'type': 'subscriptions', 'attributes': {'name': SUB['ref'], 'productId': SUB['pid'], 'subscriptionPeriod': 'ONE_MONTH',
                   'familySharable': False, 'groupLevel': 1, 'reviewNote': REVIEW_NOTE}, 'relationships': {'group': {'data': {'type': 'subscriptionGroups', 'id': gid}}}}})['data']['id']
        log(SUB['pid'], 'oluşturuldu')
    locs = {l['attributes']['locale']: l for l in call('GET', f'/v1/subscriptions/{sid}/subscriptionLocalizations')['data']}
    for loc in ('tr', 'en-US'):
        nm, ds = SUB[loc]
        if loc in locs:
            call('PATCH', f"/v1/subscriptionLocalizations/{locs[loc]['id']}", {'data': {'type': 'subscriptionLocalizations', 'id': locs[loc]['id'], 'attributes': {'name': nm, 'description': ds}}})
        else:
            call('POST', '/v1/subscriptionLocalizations', {'data': {'type': 'subscriptionLocalizations', 'attributes': {'locale': loc, 'name': nm, 'description': ds},
                 'relationships': {'subscription': {'data': {'type': 'subscriptions', 'id': sid}}}}})
    log('  açıklamalar tamam')
    av = call('GET', f'/v1/subscriptions/{sid}/subscriptionAvailability', soft=True, ok=(200,))
    if not (av and av.get('data')):
        call('POST', '/v1/subscriptionAvailabilities', {'data': {'type': 'subscriptionAvailabilities', 'attributes': {'availableInNewTerritories': True},
             'relationships': {'subscription': {'data': {'type': 'subscriptions', 'id': sid}}, 'availableTerritories': {'data': [{'type': 'territories', 'id': t} for t in terr]}}}})
    log('  satış ülkeleri tamam')
    cur = call('GET', f'/v1/subscriptions/{sid}/prices?limit=200&include=territory')
    done = {(x.get('relationships', {}).get('territory', {}).get('data') or {}).get('id') for x in cur['data']}
    if 'TUR' not in done or 'CHN' not in done:
        pts = call('GET', f'/v1/subscriptions/{sid}/pricePoints?filter[territory]=TUR&limit=8000')['data']
        pp = [x for x in pts if x['attributes']['customerPrice'] == SUB['price']]
        if not pp:
            raise Exception('Abonelik fiyat noktası yok ' + SUB['price'])
        base = pp[0]['id']
        eq = call('GET', f'/v1/subscriptionPricePoints/{base}/equalizations?limit=200&include=territory')['data']
        allp = [(base, 'TUR')] + [(x['id'], x['relationships']['territory']['data']['id']) for x in eq]
        n = 0
        for ppid, ter in allp:
            if (ter not in terr and ter != 'CHN') or ter in done:  # Apple, satılmasa da CHN fiyatı istiyor
                continue
            r = call('POST', '/v1/subscriptionPrices', {'data': {'type': 'subscriptionPrices', 'attributes': {'startDate': None, 'preserveCurrentPrice': False},
                     'relationships': {'subscription': {'data': {'type': 'subscriptions', 'id': sid}}, 'subscriptionPricePoint': {'data': {'type': 'subscriptionPricePoints', 'id': ppid}},
                                       'territory': {'data': {'type': 'territories', 'id': ter}}}}}, soft=True)
            n += 1 if r else 0
        log('  fiyat: TRY', SUB['price'], '+', n - 1, 'ülke (eşdeğer fiyat)')
    else:
        log('  fiyatlar zaten var')
    upload_review_shot('sub', None, sid, SUB['shot'])
    return sid


def urunler():
    aid = app_id(); terr = territories(); log('Satış ülkesi:', len(terr))
    for P in IAPS:
        step('Ürün ' + P['key'], lambda P=P: iap_one(aid, P, terr))
    step('Abonelik elit', lambda: sub_one(aid, terr))
    urun_durum()


def urun_durum():
    aid = app_id()
    for x in call('GET', f'/v1/apps/{aid}/inAppPurchasesV2?limit=50')['data']:
        log('ÜRÜN', x['attributes']['productId'], x['attributes'].get('state'))
    for g in call('GET', f'/v1/apps/{aid}/subscriptionGroups?limit=50')['data']:
        for x in call('GET', f"/v1/subscriptionGroups/{g['id']}/subscriptions?limit=50")['data']:
            log('ABONELİK', x['attributes']['productId'], x['attributes'].get('state'))


def urun_gonder_ekle(aid):
    """İlk ürünler uygulama sürümüyle birlikte incelemeye girer."""
    for x in call('GET', f'/v1/apps/{aid}/inAppPurchasesV2?limit=50')['data']:
        if x['attributes'].get('state') == 'READY_TO_SUBMIT':
            r = call('POST', '/v1/inAppPurchaseSubmissions', {'data': {'type': 'inAppPurchaseSubmissions', 'relationships': {'inAppPurchaseV2': {'data': {'type': 'inAppPurchases', 'id': x['id']}}}}}, soft=True)
            log('Ürün incelemeye eklendi' if r else 'Ürün eklenemedi', x['attributes']['productId'])
    for g in call('GET', f'/v1/apps/{aid}/subscriptionGroups?limit=50')['data']:
        for x in call('GET', f"/v1/subscriptionGroups/{g['id']}/subscriptions?limit=50")['data']:
            if x['attributes'].get('state') in ('READY_TO_SUBMIT', 'MISSING_METADATA'):  # API durumu bazen yanlış 'MISSING_METADATA' gösteriyor
                r = call('POST', '/v1/subscriptionSubmissions', {'data': {'type': 'subscriptionSubmissions', 'relationships': {'subscription': {'data': {'type': 'subscriptions', 'id': x['id']}}}}}, soft=True)
                log('Abonelik incelemeye eklendi' if r else 'Abonelik eklenemedi', x['attributes']['productId'])


def abonelik_kontrol():
    aid = app_id()
    for g in call('GET', f'/v1/apps/{aid}/subscriptionGroups?limit=50')['data']:
        log('GRUP', g['attributes'])
        for l in call('GET', f"/v1/subscriptionGroups/{g['id']}/subscriptionGroupLocalizations")['data']:
            log('  GRUP DİL', l['attributes'])
        for x in call('GET', f"/v1/subscriptionGroups/{g['id']}/subscriptions?limit=50")['data']:
            sid = x['id']; log('ABONELİK', json.dumps(x['attributes'], ensure_ascii=False))
            for l in call('GET', f'/v1/subscriptions/{sid}/subscriptionLocalizations')['data']:
                log('  DİL', json.dumps(l['attributes'], ensure_ascii=False))
            pr = call('GET', f'/v1/subscriptions/{sid}/prices?limit=200&include=territory')
            log('  FİYAT SAYISI', len(pr['data']), 'TUR var mı:', any((y.get('relationships', {}).get('territory', {}).get('data') or {}).get('id') == 'TUR' for y in pr['data']))
            av = call('GET', f'/v1/subscriptions/{sid}/subscriptionAvailability?include=availableTerritories', soft=True, ok=(200,))
            log('  SATIŞ', json.dumps(av['data']['attributes']) if av and av.get('data') else 'YOK')
            sh = call('GET', f'/v1/subscriptions/{sid}/appStoreReviewScreenshot', soft=True, ok=(200,))
            log('  GÖRSEL', json.dumps(sh['data']['attributes'].get('assetDeliveryState'), ensure_ascii=False) if sh and sh.get('data') else 'YOK')
            for rel in ('introductoryOffers', 'promotionalOffers'):
                r = call('GET', f'/v1/subscriptions/{sid}/{rel}', soft=True, ok=(200,))
                log('  ', rel, len(r['data']) if r else '?')


def build(aid):
    want = os.environ.get('YAPI', '').strip()
    for _ in range(120):
        r = call('GET', f'/v1/builds?filter[app]={aid}&filter[preReleaseVersion.version]={VERSION}&sort=-uploadedDate&limit=5')['data']
        ok = [b for b in r if b['attributes']['processingState'] == 'VALID']
        if r and r[0]['attributes']['processingState'] != 'VALID':
            ok = []  # en yeni yapı hâlâ işleniyor: onu bekle
        if want and not any(x['attributes']['version'] == want for x in ok):
            ok = []  # istenen yapı numarası henüz yok
        elif want:
            ok = [x for x in ok if x['attributes']['version'] == want]
        if ok:
            b = ok[0]
            if b['attributes'].get('usesNonExemptEncryption') is None:
                call('PATCH', f"/v1/builds/{b['id']}", {'data': {'type': 'builds', 'id': b['id'], 'attributes': {'usesNonExemptEncryption': False}}})
            log('Yapı hazır:', b['attributes']['version']); return b
        log('Yapı bekleniyor...', [(b['attributes']['version'], b['attributes']['processingState']) for b in r])
        time.sleep(30)
    raise SystemExit('Yapı bulunamadı: önce "iOS → TestFlight" iş akışını çalıştır.')


WHATS_NEW_ALL = {
    '1.1.6': {'tr': '• Küçük ekranlı telefonlarda hafta sonu lig tablosunun altındaki "Yeni haftaya geç" butonunun görünmemesi ve oyunun 7. günde takılması sorunu giderildi. Uzun pencereler artık kaydırılabiliyor. Kayıtlı kariyerin aynen duruyor.\n• Performans ve kararlılık iyileştirmeleri.',
              'en-US': '• Fixed an issue on smaller phones where the "Next week" button under the weekly league table was off-screen, leaving the game stuck on day 7. Long pop-ups can now be scrolled. Your saved career is kept.\n• Performance and stability improvements.'},
    '1.1.5': {'tr': '• Telefon dili İngilizce olan bazı cihazlarda ana menüde butonların tepki vermemesi sorunu giderildi. Kayıtlı kariyerin aynen duruyor.\n• Çeviri katmanı çok daha hızlı çalışıyor.\n• Performans ve kararlılık iyileştirmeleri.',
              'en-US': '• Fixed an issue where main menu buttons could stop responding on some devices set to English. Your saved career is safe.\n• The translation layer is now much faster.\n• Performance and stability improvements.'},
    '1.1.4': {'tr': '• YENİ: İngilizce dil desteği! Telefonun dili İngilizceyse oyun otomatik İngilizce açılır; Arayüz menüsünden dili değiştirebilirsin.\n• Mağaza ekranında küçük bir hata düzeltildi.\n• Performans ve kararlılık iyileştirmeleri.',
              'en-US': '• NEW: The game is now fully playable in English! It switches automatically based on your device language, and you can change it any time from the Interface menu.\n• Fixed a small issue on the store screen.\n• Performance and stability improvements.'},
    '1.1.3': {'tr': '• Oyun deneyimini iyileştirmek için küçük düzenlemeler.\n• Performans ve kararlılık iyileştirmeleri.',
              'en-US': '• Small tweaks to improve the game experience.\n• Performance and stability improvements.'},
    '1.0.1': {'tr': 'Glowgram paylaşım ekranında açıklama seçerken oluşan ekran titremesi giderildi. Performans ve kararlılık iyileştirmeleri.',
              'en-US': 'Fixed a screen flicker when choosing a caption on the Glowgram share screen. Performance and stability improvements.'},
    '1.1.0': {'tr': 'YENİ: Premium Mağaza!\n• Elit Cerrah Kulübü: reklamsız oyun, her ameliyattan %25 fazla kazanç, günlük kriz kalkanı, altın çerçeve ve VIP görünümler.\n• Premium Pasaport: 10 ülkede yeni şehirler, istediğin şehirde klinik aç, +100.000 takipçi ve mavi tik.\n• Reklamsız Paket ve oyun parası paketleri.\n• Gün sonunda reklam izleyerek kazancını 2 katına çıkarabilirsin.',
              'en-US': 'NEW: Premium Store!\n• Elite Surgeon Club: no ads, +25% earnings per surgery, daily crisis shield, gold frame and VIP looks.\n• Premium Passport: new cities in 10 countries, open a clinic anywhere, +100,000 followers and a blue tick.\n• No Ads Pack and coin packs.\n• Watch an ad at the end of the day to double your earnings.'},
    '1.1.2': {'tr': '• Bazı oyuncularda ilerleyen günlerde ekranın takılıp dokunmalara yanıt vermemesi sorunu giderildi.\n• Boy uzatma ameliyatında aşama geçişindeki hata düzeltildi.\n• Performans ve kararlılık iyileştirmeleri.',
              'en-US': '• Fixed an issue where the screen could freeze and stop responding to taps for some players in later days.\n• Fixed an error during phase changes in the limb lengthening surgery.\n• Performance and stability improvements.'},
    '1.1.1': {'tr': '• Hasta muayenesinde fiyat seçerken ekranın yukarı zıplaması düzeltildi.\n• Haftalık sezon penceresindeki görsel artık tam görünüyor.\n• Ameliyat sırasında Canlı Sonuç penceresi artık ameliyat alanını kapatmıyor.\n• Yurt dışına taşındığında evler o ülkeye göre değişiyor: Londra\'da Mayfair, Dubai\'de Palm Jumeirah, Tokyo\'da Roppongi...\n• Şehir liginde artık bulunduğun ülkenin doktorlarıyla yarışıyorsun.\n• Oyunu App Store üzerinden puanlayabilirsin.\n• Performans ve kararlılık iyileştirmeleri.',
              'en-US': '• Fixed the screen jumping to the top when choosing a price during patient consultation.\n• The weekly season image now displays in full.\n• The Live Result preview no longer covers the surgery area.\n• Homes now change with your country: Mayfair in London, Palm Jumeirah in Dubai, Roppongi in Tokyo and more.\n• The city league now features local surgeons from the country you work in.\n• You can now rate the game via the App Store.\n• Performance and stability improvements.'},
}
WHATS_NEW = WHATS_NEW_ALL.get(VERSION, WHATS_NEW_ALL['1.0.1'])
TERMS_LINE = {'tr': '\n\nKullanım Koşulları (EULA): https://www.apple.com/legal/internet-services/itunes/dev/stdeula/\nGizlilik Politikası: ' + PRIVACY_URL,
              'en-US': '\n\nTerms of Use (EULA): https://www.apple.com/legal/internet-services/itunes/dev/stdeula/\nPrivacy Policy: ' + PRIVACY_URL}


def yenilikler(vid):
    for l in call('GET', f'/v1/appStoreVersions/{vid}/appStoreVersionLocalizations')['data']:
        loc = l['attributes']['locale']; t = WHATS_NEW.get(loc, WHATS_NEW['en-US'])
        attrs = {'whatsNew': t}
        if VERSION >= '1.1.0' and loc in TEXT:
            attrs['description'] = TEXT[loc]['desc'] + TERMS_LINE[loc]
        call('PATCH', f"/v1/appStoreVersionLocalizations/{l['id']}", {'data': {'type': 'appStoreVersionLocalizations', 'id': l['id'], 'attributes': attrs}}, soft=True)
        log('Yenilikler yazıldı:', l['attributes']['locale'])


def gonder():
    aid = app_id(); b = build(aid); v = version(aid)
    try:
        kategori()
    except SystemExit:
        log('Kategori ayarlanamadı')
    try:
        gizlilik_url(aid)
    except SystemExit:
        log('Gizlilik adresi güncellenemedi')
    if VERSION != '1.0.0':
        yenilikler(v['id'])
        call('PATCH', f"/v1/appStoreVersions/{v['id']}", {'data': {'type': 'appStoreVersions', 'id': v['id'], 'attributes': {'releaseType': 'AFTER_APPROVAL'}}}, soft=True)
        log('Yayın: onaydan sonra otomatik')
    call('PATCH', f"/v1/appStoreVersions/{v['id']}/relationships/build", {'data': {'type': 'builds', 'id': b['id']}})
    log('Yapı sürüme bağlandı')
    subs = call('GET', f'/v1/reviewSubmissions?filter[app]={aid}&filter[platform]=IOS&filter[state]=READY_FOR_REVIEW&limit=5')['data']
    sid = subs[0]['id'] if subs else call('POST', '/v1/reviewSubmissions', {'data': {'type': 'reviewSubmissions', 'attributes': {'platform': 'IOS'},
                                           'relationships': {'app': {'data': {'type': 'apps', 'id': aid}}}}})['data']['id']
    items = call('GET', f'/v1/reviewSubmissions/{sid}/items')['data']
    if not any(i.get('relationships', {}).get('appStoreVersion', {}).get('data') for i in items):
        call('POST', '/v1/reviewSubmissionItems', {'data': {'type': 'reviewSubmissionItems', 'relationships': {
            'reviewSubmission': {'data': {'type': 'reviewSubmissions', 'id': sid}},
            'appStoreVersion': {'data': {'type': 'appStoreVersions', 'id': v['id']}}}}})
    if VERSION >= '1.1.0':
        urun_gonder_ekle(aid)
    call('PATCH', f'/v1/reviewSubmissions/{sid}', {'data': {'type': 'reviewSubmissions', 'id': sid, 'attributes': {'submitted': True}}})
    log('GÖNDERİLDİ: sürüm', VERSION, 'Apple incelemesinde')
    durum()


def durum():
    aid = app_id(); log('Uygulama', aid)
    for v in call('GET', f'/v1/apps/{aid}/appStoreVersions?filter[platform]=IOS&limit=5')['data']:
        log('Sürüm', v['attributes']['versionString'], v['attributes']['appStoreState'])
    for b in call('GET', f'/v1/builds?filter[app]={aid}&sort=-uploadedDate&limit=5')['data']:
        log('Yapı', b['attributes']['version'], b['attributes']['processingState'])
    for s in call('GET', f'/v1/reviewSubmissions?filter[app]={aid}&limit=5')['data']:
        log('İnceleme', s['attributes'].get('state'), s['attributes'].get('submittedDate'))


def geri_cek():
    aid = app_id()
    for x in call('GET', f'/v1/reviewSubmissions?filter[app]={aid}&filter[platform]=IOS&limit=10')['data']:
        if x['attributes'].get('state') in ('WAITING_FOR_REVIEW', 'IN_REVIEW', 'UNRESOLVED_ISSUES'):
            call('PATCH', f"/v1/reviewSubmissions/{x['id']}", {'data': {'type': 'reviewSubmissions', 'id': x['id'], 'attributes': {'canceled': True}}})
            log('Geri çekildi', x['id'])
    durum()


def yayinla():
    aid = app_id(); v = version(aid)
    if v['attributes']['appStoreState'] != 'PENDING_DEVELOPER_RELEASE':
        raise SystemExit('Yayına hazır değil: ' + v['attributes']['appStoreState'])
    call('POST', '/v1/appStoreVersionReleaseRequests', {'data': {'type': 'appStoreVersionReleaseRequests',
         'relationships': {'appStoreVersion': {'data': {'type': 'appStoreVersions', 'id': v['id']}}}}})
    log('YAYINLANDI')


NOTES = """Estetik Cerrah Simülatörü (Aesthetic Surgeon Simulator) - App Review information

1. Typical flow: launch the app, create a doctor, take a patient, perform the surgery mini-games, view the before/after result, then visit the life/clinic screens. The app has no account registration or login and no user-generated content. Optional in-app purchases are described in section 7.

2. Purpose and audience: an offline single-player casual simulation game for teens and adults (13+). The player starts as a junior aesthetic surgeon, performs stylized cosmetic procedures through simple touch mini-games, grows a hospital career, opens a clinic and manages a virtual lifestyle. It is purely entertainment; all patients, people and places are fictional and the game does not provide medical information or advice.

3. Instructions: no login or setup is required. Launch the app, tap "YENİ KARİYER" (New career), customize the doctor and tap "Başla". On the hospital screen tap "MUAYENEYE AL" (Take patient), choose a price and accept, then complete the surgery stages by following the on-screen hints. The bottom bar opens Life (home, car, activities, dating), Career, the clinic and the in-game social feed "Glowgram". The interface is in Turkish.

4. External services: Google AdMob (with Unity Ads and Liftoff mediation) shows interstitial ads between in-game days (not before day 3) and an optional rewarded video at the end of a day that doubles the day's earnings. The App Tracking Transparency prompt and Google's consent form (UMP) are shown before any ad request. RevenueCat is used only to process and restore App Store in-app purchases. No account or login exists; game progress is stored locally on the device. The character and scene artwork was created in advance with Google Gemini and is bundled inside the app as static images.

5. Regional differences: none. The app functions identically in all regions where it is available. It is not distributed in China mainland.

6. Regulated industry: not applicable. The app is a fictional game; it does not offer medical, health or any regulated services and contains no protected third-party material.

7. In-App Purchases (all optional; the full game is free): open the store by tapping the gold "PREMIUM" button in the top bar during play, or "Premium Mağaza" on the main menu.
- Premium Pasaport (non-consumable): removes ads, +100,000 Glowgram followers, blue tick, unlocks cities abroad and opening a clinic in any city.
- Elit Cerrah Kulübü (auto-renewable, 1 month): no ads, +25% surgery earnings, one daily crisis shield, gold frame and VIP looks. Subscription terms, price, Terms of Use (EULA) and Privacy Policy links are shown in the store; "Satın alımları geri yükle" restores purchases.
- Reklamsız Paket (non-consumable): removes ads and adds 300,000 in-game money.
- 1M / 2M Oyun Parası (consumable): adds in-game money.
Purchases can be tested with a sandbox account; the effect is visible immediately (money in the top bar, follower count and tick in Glowgram, ads no longer shown)."""


def notlar():
    aid = app_id(); v = version(aid)
    ex = call('GET', f"/v1/appStoreVersions/{v['id']}/appStoreReviewDetail", ok=(200, 404))
    if not ex.get('data'):
        raise SystemExit('İnceleme bilgisi yok; önce kurulum çalıştır')
    call('PATCH', f"/v1/appStoreReviewDetails/{ex['data']['id']}", {'data': {'type': 'appStoreReviewDetails', 'id': ex['data']['id'], 'attributes': {'notes': NOTES}}})
    log('İnceleme notları güncellendi:', len(NOTES), 'karakter')
    durum()


def testflight():
    aid = app_id()
    for b in call('GET', f'/v1/builds?filter[app]={aid}&sort=-uploadedDate&limit=3')['data']:
        if b['attributes'].get('usesNonExemptEncryption') is None:
            call('PATCH', f"/v1/builds/{b['id']}", {'data': {'type': 'builds', 'id': b['id'], 'attributes': {'usesNonExemptEncryption': False}}}, soft=True)
        log('Yapı', b['attributes']['version'], b['attributes']['processingState'])
    groups = call('GET', f'/v1/apps/{aid}/betaGroups?limit=20')['data']
    g = [x for x in groups if x['attributes'].get('isInternalGroup')]
    if g:
        gid = g[0]['id']; log('İç test grubu var:', g[0]['attributes']['name'])
        if not g[0]['attributes'].get('hasAccessToAllBuilds'):
            call('PATCH', f'/v1/betaGroups/{gid}', {'data': {'type': 'betaGroups', 'id': gid, 'attributes': {'hasAccessToAllBuilds': True}}}, soft=True)
    else:
        gid = call('POST', '/v1/betaGroups', {'data': {'type': 'betaGroups', 'attributes': {'name': 'Ekip', 'isInternalGroup': True, 'hasAccessToAllBuilds': True},
                   'relationships': {'app': {'data': {'type': 'apps', 'id': aid}}}}})['data']['id']
        log('İç test grubu oluşturuldu: Ekip')
    users = call('GET', '/v1/users?limit=50')['data']
    have = {t['attributes'].get('email', '').lower() for t in call('GET', f'/v1/betaGroups/{gid}/betaTesters?limit=200')['data']}
    for u in users:
        em = u['attributes']['username']
        if em.lower() in have:
            log('Zaten test kullanıcısı:', em); continue
        r = call('POST', '/v1/betaTesters', {'data': {'type': 'betaTesters', 'attributes': {'email': em, 'firstName': u['attributes'].get('firstName', ''), 'lastName': u['attributes'].get('lastName', '')},
                 'relationships': {'betaGroups': {'data': [{'type': 'betaGroups', 'id': gid}]}}}}, ok=(200, 201, 409), soft=True)
        log('Test kullanıcısı eklendi:' if r is not None else 'Eklenemedi:', em)
    log('TestFlight hazır: iPhone\'da TestFlight uygulamasını aç, Estetik Cerrah görünecek (davet e-postası da gelir).')


def yapi():
    aid = app_id(); b = build(aid); v = version(aid)
    call('PATCH', f"/v1/appStoreVersions/{v['id']}/relationships/build", {'data': {'type': 'builds', 'id': b['id']}})
    log('Sürüme bağlanan yapı:', b['attributes']['version'])
    durum()


def gizlilik_url(aid):
    for inf in call('GET', f'/v1/apps/{aid}/appInfos')['data']:
        if (inf['attributes'].get('appStoreState') or inf['attributes'].get('state')) == 'READY_FOR_SALE':
            continue
        for l in call('GET', f"/v1/appInfos/{inf['id']}/appInfoLocalizations")['data']:
            r = call('PATCH', f"/v1/appInfoLocalizations/{l['id']}", {'data': {'type': 'appInfoLocalizations', 'id': l['id'], 'attributes': {'privacyPolicyUrl': PRIVACY_URL}}}, soft=True)
            log('GIZLILIK', l['attributes']['locale'], 'TAMAM' if r is not None else 'KİLİTLİ')

def kategori():
    aid = app_id(); infos = call('GET', f'/v1/apps/{aid}/appInfos')['data']
    for inf in infos:
        st = inf['attributes'].get('appStoreState') or inf['attributes'].get('state')
        r = call('PATCH', f"/v1/appInfos/{inf['id']}", {'data': {'type': 'appInfos', 'id': inf['id'], 'relationships': {
            'primaryCategory': {'data': {'type': 'appCategories', 'id': 'GAMES'}},
            'primarySubcategoryOne': {'data': {'type': 'appCategories', 'id': 'GAMES_ROLE_PLAYING'}},
            'primarySubcategoryTwo': {'data': {'type': 'appCategories', 'id': 'GAMES_SIMULATION'}}}}}, soft=True)
        log('KATEGORI', inf['id'], st, 'TAMAM' if r is not None else 'KİLİTLİ (yeni sürüm gerekli)')
    for inf in call('GET', f'/v1/apps/{aid}/appInfos?include=primarySubcategoryOne,primarySubcategoryTwo')['data']:
        rel = inf['relationships']
        log('SONUC', inf['attributes'].get('appStoreState') or inf['attributes'].get('state'),
            (rel.get('primarySubcategoryOne', {}).get('data') or {}).get('id'), (rel.get('primarySubcategoryTwo', {}).get('data') or {}).get('id'))

def yas():
    aid = app_id(); infos = call('GET', f'/v1/apps/{aid}/appInfos')['data']
    for inf in infos:
        ad = call('GET', f"/v1/appInfos/{inf['id']}/ageRatingDeclaration")['data']
        a = ad['attributes']; log('YAS_ONCE', json.dumps(a, ensure_ascii=False))
        nul = {k: False for k, v in a.items() if v is None and k in ('datingAndRelationships', 'sharedLocation')}
        if a.get('advertising') is not True:
            nul['advertising'] = True  # 1.1.0+ AdMob reklamları var
        if not nul:
            log('Boş alan yok'); continue
        attrs = dict(nul)
        for _ in range(12):
            r = S.request('PATCH', BASE + f"/v1/ageRatingDeclarations/{ad['id']}", json={'data': {'type': 'ageRatingDeclarations', 'id': ad['id'], 'attributes': attrs}},
                          headers={'Authorization': 'Bearer ' + token(), 'Content-Type': 'application/json'})
            if r.status_code < 300:
                log('YAS_SONRA', json.dumps(r.json()['data']['attributes'], ensure_ascii=False)); break
            fixed = False
            for e in r.json().get('errors', []):
                ptr = (e.get('source') or {}).get('pointer', '').split('/')[-1]
                if ptr in attrs and attrs[ptr] == 'INFREQUENT_OR_MILD':
                    attrs[ptr] = True; fixed = True
                elif ptr in attrs and isinstance(attrs[ptr], bool):
                    attrs[ptr] = 'NONE'; fixed = True
                elif ptr in attrs:
                    attrs.pop(ptr); fixed = True
            if not fixed:
                print('HATA', r.text[:800]); break


{'kategori': kategori, 'abonelik_kontrol': abonelik_kontrol, 'urunler': urunler, 'urun_durum': urun_durum, 'yas': yas, 'yapi': yapi, 'testflight': testflight, 'notlar': notlar, 'durum': durum, 'kurulum': kurulum, 'gonder': gonder, 'geri_cek': geri_cek, 'yayinla': yayinla, 'ekranlar': ekranlar}[MODE]()
