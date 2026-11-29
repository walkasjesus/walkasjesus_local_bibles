#!/usr/bin/env python3
"""Extract CC0 OpenVertaling word links from a pinned upstream checkout."""

import argparse
import gzip
import hashlib
import json
import subprocess
from pathlib import Path


REVISION = '4c81705660adeec2b9150a89c003fe87f76ea69c'
ROOT = Path(__file__).resolve().parent
FIELDS = ('tekst', 'voorkomen', 'strongs', 'lemma_strongs', 'reviewstatus',
          'confidence', 'status', 'anker', 'plaats', 'herkomst')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('checkout', type=Path, help='Sparse checkout of the upstream repository')
    args = parser.parse_args()
    checkout = args.checkout.resolve()
    revision = subprocess.check_output(
        ['git', '-C', str(checkout), 'rev-parse', 'HEAD'], text=True,
    ).strip()
    if revision != REVISION:
        raise ValueError(f'Expected upstream revision {REVISION}, got {revision}.')
    changes = subprocess.check_output(
        ['git', '-C', str(checkout), 'status', '--porcelain', '--', 'data'], text=True,
    ).strip()
    if changes:
        raise ValueError('Upstream chapter data has local modifications.')

    with (ROOT / 'open-vertaling-bijbel.json').open(encoding='utf-8') as handle:
        books = json.load(handle)['boeken']
    if len(books) != 66 or len({book['slug'] for book in books}) != 66:
        raise ValueError('Expected 66 distinct canonical books.')

    output = ROOT / 'woordkoppelingen'
    output.mkdir(exist_ok=True)
    total_verses = total_links = 0
    for book in books:
        slug = book['slug']
        chapters = {}
        hashes = {}
        for expected in book['hoofdstukken']:
            number = int(expected['hoofdstuk'])
            source = checkout / 'data' / slug / f'{number}.json'
            raw = source.read_bytes()
            payload = json.loads(raw)
            if int(payload['number']) != number:
                raise ValueError(f'Unexpected chapter number in {source}.')
            hashes[str(number)] = hashlib.sha256(raw).hexdigest()
            verses = {}
            for verse in payload['verses']:
                verse_number = int(verse['number'])
                if verse_number < 1 or str(verse_number) in verses:
                    raise ValueError(f'Invalid verse number in {source}: {verse_number}')
                text = verse.get('text2026') or verse.get('textHerzien') or ''
                if not isinstance(text, str):
                    raise ValueError(f'Invalid verse text in {source}: {verse_number}')
                links = [{field: link[field] for field in FIELDS if field in link}
                         for link in verse.get('woordnummers', [])]
                verses[str(verse_number)] = {'text': text, 'links': links}
                total_verses += 1
                total_links += len(links)
            chapters[str(number)] = verses
        document = {'book': slug, 'revision': REVISION, 'chapter_sha256': hashes, 'chapters': chapters}
        encoded = json.dumps(document, ensure_ascii=False, separators=(',', ':')).encode('utf-8')
        with (output / f'{slug}.json.gz').open('wb') as handle:
            with gzip.GzipFile(filename='', mode='wb', fileobj=handle, mtime=0) as compressed:
                compressed.write(encoded)
    print(f'Imported {len(books)} books, {total_verses} verses and {total_links} word-link records.')


if __name__ == '__main__':
    main()
