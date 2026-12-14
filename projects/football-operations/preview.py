"""Render a compact SVG result preview from the regenerated mart."""
from collections import Counter
from html import escape
from build import ROOT, fixtures, mart

rows = mart(fixtures())
counts = Counter(r["team"] for r in rows if r["rest_days"] is not None and r["rest_days"] <= 3)
known = sum(r["rest_days"] is not None for r in rows)
total = sum(counts.values())
svg = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 680 340" role="img" aria-labelledby="title desc">',
       '<title id="title">Short turnarounds by fictional club</title>',
       '<desc id="desc">Counts of games following an interval of three or fewer calendar days.</desc>',
       '<rect width="680" height="340" rx="18" fill="#142a25"/>',
       '<g font-family="system-ui,sans-serif">',
       '<text x="30" y="43" fill="#fff" font-size="26" font-weight="700">Football Fixture Load</text>',
       f'<text x="30" y="70" fill="#c3efa2" font-size="15">{total} of {known} had short rest · {total/known:.1%} · Synthetic data</text>']
for i, (club, count) in enumerate(sorted(counts.items(), key=lambda kv: (-kv[1],kv[0]))):
    y = 103 + i * 28
    width = count * 90
    svg.extend([f'<text x="30" y="{y+12}" fill="#fff" font-size="14">{escape(club)}</text>',
                f'<rect x="180" y="{y}" width="{width}" height="15" rx="5" fill="#a6dd75"/>',
                f'<text x="{190+width}" y="{y+12}" fill="#fff" font-size="14">{count}</text>'])
svg.append('</g></svg>')
(ROOT / 'preview.svg').write_text('\n'.join(svg) + '\n',encoding='utf-8')
