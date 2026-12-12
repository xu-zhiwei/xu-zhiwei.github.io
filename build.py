"""Refresh the marked sections of index.html using only the Python standard library."""
from html import escape as esc
import json
from pathlib import Path
from textwrap import indent

ROOT = Path(__file__).resolve().parent


def read(name):
    return json.loads((ROOT / 'data' / f'{name}.json').read_text(encoding='utf8'))


def fold(rows, limit):
    visible = '\n'.join(rows[:limit])
    if len(rows) <= limit:
        return visible
    rest = indent('\n'.join(rows[limit:]), '  ')
    return f'''{visible}
<details>
  <summary><span>Show {len(rows)-limit} more</span><span>Show fewer</span></summary>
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
        'note': 'Accepted' if p.get('accepted') else None,
    }
    key = p['title'].split(':')[0].lower() + str(p['year'])
    body = ',\n'.join(f'  {k} = {{{v}}}' for k, v in fields.items() if v)
    kind = 'article' if journal else 'inproceedings'
    return f'@{kind}{{{key},\n{body}\n}}'


def article(p):
    names = []
    for author in p['authors'][:3]:
        if author == 'Zhiwei Xu':
            suffix = ' (co-first author)' if p.get('cofirst') else ''
            names.append(f'<strong>{author}{suffix}</strong>')
        else:
            names.append(esc(author))
    if len(p['authors']) > 3:
        names.append('et al.')
    status = ' · Accepted' if p.get('accepted') else ''
    resources = []
    if p.get('doi'):
        resources.append(link('https://doi.org/' + p['doi'], 'Paper'))
    for field, label in [('preprint','Preprint'), ('pdf','PDF'), ('poster','Poster'),
                         ('code','Code'), ('project','Project')]:
        if p.get(field):
            resources.append(link(p[field], label))
    return f'''<article>
  <span class="venue">{esc(p['venue'])}</span>
  <time>{p['year']}</time>
  <div>
    <h3>{esc(p['title'])}</h3>
    <p>{', '.join(names)}{status}</p>
    <div class="resources">
      {' '.join(resources)}
      <button hidden type="button" class="bib" data-bib="{esc(bibtex(p)).replace(chr(10), '&#10;')}">BibTeX</button>
    </div>
  </div>
</article>'''


def news(papers):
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
        url = p.get('preprint') or p.get('poster') or p.get('pdf')
        if p.get('doi'):
            url = 'https://doi.org/' + p['doi']
        items.append(dict(order=p['news'], label=name,
                          text=text, url=url))
    rows = []
    for item in sorted(items, key=lambda item: item['order']):
        label = link(item['url'], item['label']) if item.get('url') else esc(item['label'])
        award = item.get('kind') == 'award'
        icon = 'award' if award else 'paper'
        prefix = esc(item.get('prefix', ''))
        separator = '' if award else ' '
        rows.append(f'<p><svg aria-hidden="true"><use href="#icon-{icon}"/></svg>'
                    f'<span>{prefix}<strong>{label}</strong>{separator}{esc(item["text"])}</span></p>')
    return '\n'.join(rows[:4])


def entries(name):
    return '\n'.join(f'''<div class="entry">
  <img src="{esc(row['logo'])}" alt="" loading="lazy">
  <div>
    <div class="organization"><strong>{link(row['url'], row['name']) if row.get('url') else esc(row['name'])}</strong><span>{esc(row['dates'])}</span></div>
    <p>{row['description']}</p>
    <small>{esc(row['location'])}</small>
  </div>
</div>''' for row in read(name))


def award_row(index, name, year, distinction=None):
    badge = ''
    if distinction:
        badge = f"""<div class="honor-tip">
      <button type="button" class="honor" aria-describedby="honor-{index}">Highest Honor</button>
      <strong role="tooltip" id="honor-{index}">{esc(distinction)}</strong>
    </div>"""
    return f'<li><span>{esc(name)}</span>{badge}<span>{esc(year)}</span></li>'


def build():
    papers = read('publications')
    awards = [award_row(i, *row) for i, row in enumerate(read('awards'))]
    sections = {
        'news': news(papers),
        'publications': fold(list(map(article, papers)), 4),
        'education': entries('education'),
        'internships': entries('internships'),
        'visits': entries('visits'),
        'services': '\n'.join(f'<p><strong>{esc(role)}</strong> · {esc(text)}</p>'
                              for role, text in read('services')),
        'awards': '<ul>\n' + indent('\n'.join(awards), '  ') + '\n</ul>',
    }
    path = ROOT / 'index.html'
    html = path.read_text(encoding='utf8')
    for name, content in sections.items():
        start = html.index(f'<!-- begin {name} -->') + len(f'<!-- begin {name} -->')
        end = html.index(f'      <!-- end {name} -->', start)
        html = html[:start] + '\n' + indent(content, '      ') + '\n' + html[end:]
    path.write_text(html, encoding='utf8')


if __name__ == '__main__':
    build()
