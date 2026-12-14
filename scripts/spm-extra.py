#!/usr/bin/env python3
"""cap sync'ten sonra çalışır: AdMob aracılık bağdaştırıcılarını (Unity Ads, Liftoff Monetize) CapApp-SPM paketine ekler."""
p = 'ios/App/CapApp-SPM/Package.swift'
s = open(p).read()
DEPS = [
    ('https://github.com/googleads/googleads-mobile-ios-mediation-unity.git', '85ed786e866d6de9cdb30c9059c36d77bcb76af4', 'UnityAdapterTarget', 'googleads-mobile-ios-mediation-unity'),
    ('https://github.com/googleads/googleads-mobile-ios-mediation-liftoffmonetize.git', '1419a7037b2d18b0b49901edf19b08bdc9297bbf', 'LiftoffMonetizeAdapterTarget', 'googleads-mobile-ios-mediation-liftoffmonetize'),
]
for url, rev, prod, pkg in DEPS:
    if url in s:
        continue
    s = s.replace('    dependencies: [\n', f'    dependencies: [\n        .package(url: "{url}", revision: "{rev}"),\n', 1)
    i = s.index('.target(')
    j = s.index('dependencies: [', i) + len('dependencies: [')
    s = s[:j] + f'\n                .product(name: "{prod}", package: "{pkg}"),' + s[j:]
open(p, 'w').write(s)
print(s)
