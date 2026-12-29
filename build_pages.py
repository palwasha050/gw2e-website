"""Export an isolated, read-only review of the website for GitHub Pages."""
import os
import re
import shutil
import tempfile
from pathlib import Path
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parent
SITE = "https://palwasha050.github.io/gw2e-website"
PREFIX = urlsplit(SITE).path
DEST = ROOT / "docs"
PREVIEW_JS = """
const reviewForm = document.querySelector('[data-review]');
if (reviewForm) {
  const brief = new URLSearchParams(location.search).get('project');
  if (brief) reviewForm.querySelector('textarea').value = brief.slice(0, 500);
  reviewForm.addEventListener('submit', event => {
    event.preventDefault();
    const note = document.querySelector('#receipt');
    note.hidden = false;
    note.focus();
  });
}
"""


def review_form(html, slug, intro):
    html, count = re.subn(r'<form method="post">.*?autocomplete="off">', '<form data-review>', html)
    if count != 1:
        raise ValueError("Check the enquiry form before publishing")
    html = html.replace(intro, f'Use sample details to try the {slug} form. Live enquiries will be enabled after review.')
    html = html.replace('We use your details to respond to this request.', 'Phase 1 preview. Try this form with sample details. No enquiry will be sent.')
    html = html.replace('Send '+slug+' request', 'Check sample request')
    html = html.replace('</form>', '<p class="long" id="receipt" tabindex="-1" hidden role="status">Your sample request is complete. Nothing was sent or saved.</p></form>')
    html = re.sub(r' name="(name|email|company|country|project)"', '', html)
    if re.search(r'<(?:input|textarea|select)\b[^>]*\bname=', html):
        raise ValueError('Sample fields must have no submission names')
    return html


def export(out):
    import app as site
    pages = site.pages
    pages['privacy'].update(
        intro='This is a Phase 1 preview of the Global Waste 2 Energy website.',
        sections=[
            ('Review forms', 'The quote and demonstration forms are for review only. Entries stay in your browser and are not submitted to the sales team. Use sample information when trying them.'),
            ('Media and hosting', 'This website is hosted on GitHub Pages. Our hosting provider processes requests to deliver the pages, videos and fonts. External links have separate privacy policies.')
        ])
    refs = set()

    def link(match):
        url = match[2]
        path = urlsplit(url).path
        if path.strip('/') in pages and not path.endswith('/'):
            url = path + '/' + url[len(path):]
        refs.add(urlsplit(url).path)
        return match[1] + '="' + PREFIX + url + '"'

    def absolute(match):
        path = match[1]
        return SITE + '/' + path + ('/' if path in pages and path else '')

    client = site.app.test_client()
    for slug in [*pages, 'missing-page']:
        error = slug == 'missing-page'
        response = client.get('/' + slug)
        if response.status_code != (404 if error else 200):
            raise RuntimeError(slug)
        html = response.get_data(as_text=True)
        if slug in ('demo', 'quote'):
            html = review_form(html, slug, pages[slug]['intro'])
        html = re.sub(r' nonce="[^"]+"', '', html)
        html = re.sub(r'(href|src|poster)="(/(?!/)[^"]*)"', link, html)
        html = re.sub(re.escape(SITE) + r'/([^"?#\s]*)', absolute, html)
        if any(x in html for x in ('csrf_token', '/admin', 'method="post"')) or (not error and 'noindex' not in html):
            raise ValueError('Unsafe page ' + slug)
        target = out / '404.html' if error else out / slug / 'index.html'
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(html, encoding='utf-8')

    for f in (ROOT / 'static').rglob('*'):
        if not f.is_file() or f.name in ('admin.css', 'intro.mp4', 'kenya.webp', 'green-side.webp'):
            continue
        if f.suffix not in ('.js', '.css', '.pdf', '.jpg', '.webp', '.svg', '.mp4', '.bin', '.woff2', '.vtt') and f.name not in ('credits.txt','inter-license.txt','manrope-license.txt'):
            raise ValueError('Unrecognised static asset ' + f.name)
        dst = out / 'documents' / f.name if f.suffix == '.pdf' else out / f.relative_to(ROOT)
        dst.parent.mkdir(parents=True, exist_ok=True)
        if f.suffix == '.js':
            js = f.read_text(encoding='utf-8').replace("'/static/", "'" + PREFIX + "/static/")
            dst.write_text(js + (PREVIEW_JS if f.name == 'site.js' else ''), encoding='utf-8')
        else:
            shutil.copyfile(f, dst)
    for url in refs:
        file = out / url.lstrip('/')
        if not (file / 'index.html' if url.endswith('/') else file).is_file():
            raise FileNotFoundError(url)
    (out / '.nojekyll').touch()
    print(f'Validated {len(pages)} pages and {len(refs)} paths')


if __name__ == '__main__':
    with tempfile.TemporaryDirectory() as work:
        os.environ.update(GW_LIVE='0', GW_DATA=work, GW_ORIGIN=SITE)
        output = Path(work) / 'public'
        export(output)
        # Only replace files in the dedicated generated folder.
        if DEST.exists() and not (DEST / '.nojekyll').is_file():
            raise ValueError('Unexpected docs folder')
        if DEST.exists():
            for existing in DEST.rglob('*'):
                if existing.is_file() and not (output / existing.relative_to(DEST)).exists():
                    raise ValueError(f'Review obsolete file before publishing: {existing}')
        shutil.copytree(output, DEST, dirs_exist_ok=True)
