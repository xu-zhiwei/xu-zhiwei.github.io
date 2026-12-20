"""Refresh the marked sections of index.html using only the Python standard library."""
from html import escape as esc
import json
import re
from pathlib import Path
from textwrap import indent

ROOT = Path(__file__).resolve().parent


def read(name):
    return json.loads((ROOT / 'data' / f'{name}.json').read_text(encoding='utf8'))


def fold(rows, limit, zh):
    visible = '\n'.join(rows[:limit])
    if len(rows) <= limit:
        return visible
    more = f"再显示 {len(rows)-limit} 篇" if zh else f"Show {len(rows)-limit} more"
    less = "收起" if zh else "Show fewer"
    rest = indent('\n'.join(rows[limit:]), '  ')
    return f'''{visible}
<details>
  <summary><span>{more}</span><span>{less}</span></summary>
{rest}
</details>'''


def link(url, label):
    return f'<a href="{esc(url)}">{esc(label)}</a>'


def bibtex(p):
    journal = p.get('journal')
    fields = {
        'author': ' and '.join(p['authors']),
        'title': '{' + p['title'] + '}',
        'journal' if journal else 'booktitle': p['publication'],
        'year': p['year'],
        'doi': p.get('doi'),
        'url': p.get('preprint') or p.get('poster'),
    }
    key = p['title'].split(':')[0].lower() + str(p['year'])
    body = ',\n'.join(f'  {k} = {{{v}}}' for k, v in fields.items() if v)
    kind = 'article' if journal else 'inproceedings'
    return f'@{kind}{{{key},\n{body}\n}}'


def article(p, zh):
    labels = {'Paper': '论文', 'Preprint': '预印本', 'Poster': '海报',
              'Code': '代码', 'Project': '项目'} if zh else {}
    names = []
    for author in p['authors'][:3]:
        if author == 'Zhiwei Xu':
            suffix = ('（共同一作）' if zh else ' (co-first author)') if p.get('cofirst') else ''
            names.append(f'<strong>{author}{suffix}</strong>')
        else:
            names.append(esc(author))
    if len(p['authors']) > 3:
        names.append('et al.')
    status = (' · 已录用' if zh else ' · Accepted') if p.get('accepted') else ''
    resources = []
    if p.get('doi'):
        resources.append(link('https://doi.org/' + p['doi'], labels.get('Paper', 'Paper')))
    for field, label in [('preprint','Preprint'), ('pdf','PDF'), ('poster','Poster'),
                         ('code','Code'), ('project','Project')]:
        if p.get(field):
            resources.append(link(p[field], labels.get(label, label)))
    resource_links = f"\n      {' '.join(resources)}" if resources else ''
    authors = ', '.join(names)
    if zh:
        authors = '、'.join(names[:3]) + (' 等' if len(names) > 3 else '')
    return f'''<article>
  <span class="venue">{esc(p['venue'])}</span>
  <time>{p['year']}</time>
  <div>
    <h3>{esc(p['title'])}</h3>
    <p>{authors}{status}</p>
    <div class="resources">{resource_links}
      <button hidden type="button" class="bib" data-bib="{esc(bibtex(p)).replace(chr(10), '&#10;')}">BibTeX</button>
    </div>
  </div>
</article>'''


def news(papers, zh):
    items = read('news')
    for p in papers:
        if 'news' not in p:
            continue
        name = p['title'].split(':')[0]
        venue = p['venue']
        if p.get('accepted'):
            action = 'accepted by' if p.get('journal') else 'accepted at'
        else:
            action = 'published in'
        text = f"{action} {venue} {p['year']}"
        if zh:
            text = f"被 {venue} {p['year']} 录用" if p.get('accepted') else f"发表于 {venue}（{p['year']}）"
        url = p.get('preprint') or p.get('poster') or p.get('pdf')
        if p.get('doi'):
            url = 'https://doi.org/' + p['doi']
        items.append(dict(order=p['news'], label=name,
                          text=text, url=url))
    rows = []
    for item in sorted(items, key=lambda item: item['order']):
        if zh:
            item = {**item, **item.get('zh', {})}
        label = link(item['url'], item['label']) if item.get('url') else esc(item['label'])
        award = item.get('kind') == 'award'
        icon = 'award' if award else 'paper'
        prefix = esc(item.get('prefix', ''))
        separator = '' if award else ' '
        rows.append(f'<p><svg aria-hidden="true"><use href="#icon-{icon}"/></svg>'
                    f'<span>{prefix}<strong>{label}</strong>{separator}{esc(item["text"])}</span></p>')
    return '\n'.join(rows[:4])


def localized_entry(row):
    months = "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split()
    dates = re.sub(r'([A-Z][a-z]{2}) (\d{4})',
                   lambda m: f'{m[2]} 年 {months.index(m[1])+1} 月', row['dates'])
    return {**row, **row.get('zh', {}), 'dates': dates.replace(' (expected)', '（预计）')}


def entries(name, zh):
    rows = read(name)
    if zh:
        rows = map(localized_entry, rows)
    return '\n'.join(f'''<div class="entry">
  <img src="{esc(row['logo'])}" alt="" loading="lazy">
  <div>
    <div class="organization"><strong>{link(row['url'], row['name']) if row.get('url') else esc(row['name'])}</strong><span>{esc(row['dates'])}</span></div>
    <p>{row['description']}</p>
    <small>{esc(row['location'])}</small>
  </div>
</div>''' for row in rows)


def award_row(index, name, year, distinction=None, *, zh):
    badge = ''
    if distinction:
        badge = f"""<div class="honor-tip">
      <button type="button" class="honor" aria-describedby="honor-{index}">{'最高荣誉' if zh else 'Highest Honor'}</button>
      <strong role="tooltip" id="honor-{index}">{esc(distinction)}</strong>
    </div>"""
    return f'<li><span>{esc(name)}</span>{badge}<span>{esc(year)}</span></li>'


def build(zh=False):
    translations = read('zh') if zh else {}
    def translate(text):
        return translations.get(text, text)

    papers = read('publications')
    awards = [award_row(i, *map(translate, row), zh=zh) for i, row in enumerate(read('awards'))]
    projects = read('projects')
    if zh:
        projects = [row.get('zh', row) for row in projects]
    separator = '，' if zh else ', '
    sections = {
        'projects': '\n'.join(f'<p><strong>{esc(row["title"])}</strong>{separator}{esc(row["funding"])}</p>'
                              for row in projects),
        'news': news(papers, zh),
        'publications': fold([article(p, zh) for p in papers], 4, zh),
        'education': entries('education', zh),
        'internships': entries('internships', zh),
        'visits': entries('visits', zh),
        'services': '\n'.join(f'<p><strong>{esc(translate(role))}</strong> · {esc(text)}</p>'
                              for role, text in read('services')),
        'awards': '<ul>\n' + indent('\n'.join(awards), '  ') + '\n</ul>',
    }
    path = ROOT / ('zh.html' if zh else 'index.html')
    html = path.read_text(encoding='utf8')
    for name, content in sections.items():
        start = html.index(f'<!-- begin {name} -->') + len(f'<!-- begin {name} -->')
        end = html.index(f'      <!-- end {name} -->', start)
        html = html[:start] + '\n' + indent(content, '      ') + '\n' + html[end:]
    path.write_text(html, encoding='utf8')


if __name__ == '__main__':
    build()
    build(zh=True)
