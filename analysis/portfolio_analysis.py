"""Host-portfolio analysis of the Inside Airbnb Chicago snapshot (listings.csv.gz). Pure Python, no extra packages.
Usage: python portfolio_analysis.py path/to/listings.csv.gz [reviews_file.json ...]   -> writes portfolio_summary.json
The optional review files (our scraped review sets, not published) are matched to listings by listing id / host id.
Source data: Inside Airbnb (insideairbnb.com), Chicago. Not redistributed here."""
import csv, gzip, io, json, statistics as st, sys
from collections import defaultdict

BANDS = [('1', 1, 1), ('2-5', 2, 5), ('6-20', 6, 20), ('21+', 21, 10**9)]
PRICE = [('under $100', 0, 100), ('$100-199', 100, 200), ('$200-299', 200, 300), ('$300+', 300, 10**9)]
band_of = lambda n: next(b for b, lo, hi in BANDS if lo <= n <= hi)
price_of = lambda p: next(b for b, lo, hi in PRICE if lo <= p < hi)
num = lambda s: float(s.replace('$', '').replace(',', '')) if s not in ('', None) else None

rows = list(csv.DictReader(io.TextIOWrapper(gzip.open(sys.argv[1]), encoding='utf-8')))
L = []
for r in rows:
    n = int(r['calculated_host_listings_count'] or 1)
    L.append(dict(id=r['id'], host=r['host_id'], band=band_of(n), life=int(r['number_of_reviews'] or 0), ltm=int(r['number_of_reviews_ltm'] or 0), band_n=n, price=num(r['price']),
                  rating=num(r['review_scores_rating']), reviews=int(r['number_of_reviews'] or 0),
                  sub={k: num(r['review_scores_' + k]) for k in ('cleanliness', 'accuracy', 'checkin', 'communication', 'location', 'value')}))

out = {'listings': len(L), 'bands': {}, 'price_mix': {}}
for b, _, _ in BANDS:
    x = [l for l in L if l['band'] == b]
    rated = [l['rating'] for l in x if l['rating'] is not None]
    pr = [l['price'] for l in x if l['price'] is not None]
    out['bands'][b] = dict(listings=len(x), hosts=len({l['host'] for l in x}),
        pct_listings=round(100 * len(x) / len(L), 1), median_price=st.median(pr) if pr else None,
        life_reviews=sum(l['life'] for l in x), ltm_reviews=sum(l['ltm'] for l in x), rated=len(rated), mean_rating=round(st.mean(rated), 3), median_rating=st.median(rated),
        pct_rating_below_4_5=round(100 * sum(r < 4.5 for r in rated) / len(rated), 1),
        subscores={k: round(st.mean([l['sub'][k] for l in x if l['sub'][k] is not None]), 3) for k in x[0]['sub']})
tot_hosts = sum(v['hosts'] for v in out['bands'].values())
TL, TM = sum(v['life_reviews'] for v in out['bands'].values()), sum(v['ltm_reviews'] for v in out['bands'].values())
for v in out['bands'].values():
    v['pct_hosts'] = round(100 * v['hosts'] / tot_hosts, 1)
    v['pct_lifetime_reviews'] = round(100 * v['life_reviews'] / TL, 1); v['pct_last_12m_reviews'] = round(100 * v['ltm_reviews'] / TM, 1)
    v['reviews_per_listing_12m'] = round(v['ltm_reviews'] / v['listings'], 1)
out['reviews_total'] = dict(lifetime=TL, last_12m=TM)
g = [l for l in L if l['band'] == '6-20' and l['price'] is not None and l['price'] < 200]
out['band_6_20_under_200_listings'] = len(g)
if len(sys.argv) > 2:                                   # match our review set to listings by listing id
    ids = {}
    for f in sys.argv[2:]:
        for r in json.load(open(f, encoding='utf-8'))['reviews']: ids[r['listing_id']] = ids.get(r['listing_id'], 0) + 1
    by_id = {l['id']: l for l in L}
    hit = [by_id[i] for i in ids if i in by_id]
    cnt = defaultdict(int)
    for i, n in ids.items():
        if i in by_id: cnt[by_id[i]['band']] += n
    out['review_set'] = dict(reviews=sum(ids.values()), listings=len(ids), matched_to_listings=len(hit), hosts=len({l['host'] for l in hit}),
                             reviews_by_host_group=dict(cnt), listings_of_6_20_hosts_under_200=len(g), coverage_of_that_group_pct=round(100 * len(hit) / len(g), 1))
for p, lo, hi in PRICE:
    x = [l for l in L if l['price'] is not None and lo <= l['price'] < hi]
    c = {b: sum(l['band'] == b for l in x) for b, _, _ in BANDS}
    out['price_mix'][p] = dict(listings=len(x), share_by_band={b: round(100 * n / len(x), 1) for b, n in c.items()},
                               pct_of_price_band_in_6_20=round(100 * c['6-20'] / len(x), 1))
m = [l for l in L if l['price'] is not None and 100 <= l['price'] < 300]
rv = {}
for p, lo, hi in PRICE:                                  # reviews of the 6-20 group by price band, and their share of all reviews in that band
    allp = [l for l in L if l['price'] is not None and lo <= l['price'] < hi]; g6 = [l for l in allp if l['band'] == '6-20']
    rv[p] = dict(listings=len(g6), lifetime_reviews=sum(l['life'] for l in g6), last_12m_reviews=sum(l['ltm'] for l in g6),
                 share_of_band_lifetime_reviews=round(100 * sum(l['life'] for l in g6) / sum(l['life'] for l in allp), 1),
                 share_of_band_last_12m_reviews=round(100 * sum(l['ltm'] for l in g6) / sum(l['ltm'] for l in allp), 1))
g0 = [l for l in L if l['band'] == '6-20' and l['price'] is not None and l['price'] < 300]; a0 = [l for l in L if l['price'] is not None and l['price'] < 300]
rv['$0-299 total'] = dict(listings=len(g0), lifetime_reviews=sum(l['life'] for l in g0), last_12m_reviews=sum(l['ltm'] for l in g0),
    share_of_band_lifetime_reviews=round(100 * sum(l['life'] for l in g0) / sum(l['life'] for l in a0), 1),
    share_of_band_last_12m_reviews=round(100 * sum(l['ltm'] for l in g0) / sum(l['ltm'] for l in a0), 1))
out['reviews_of_6_20_by_price'] = rv
u = [l for l in L if l['price'] is not None and l['price'] < 300]
out['price_0_299'] = dict(listings=len(u), share_by_band={b: round(100 * sum(l['band'] == b for l in u) / len(u), 1) for b, _, _ in BANDS},
    pct_of_each_band_priced_under_300={b: round(100 * sum(l['price'] is not None and l['price'] < 300 for l in L if l['band'] == b) / sum(1 for l in L if l['band'] == b and l['price'] is not None), 1) for b, _, _ in BANDS})
out['price_100_299'] = dict(listings=len(m), share_by_band={b: round(100 * sum(l['band'] == b for l in m) / len(m), 1) for b, _, _ in BANDS})
json.dump(out, open('portfolio_summary.json', 'w'), indent=1)
print(json.dumps(out, indent=1))
