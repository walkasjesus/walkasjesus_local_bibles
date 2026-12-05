# Local Bible texts

This directory contains Bible verse text bundled with the website and served directly by its local `Bible` adapters. These files are used as selectable translations on the Bible Study page; they are not the Strong's-tagging or lexicon data.

## Contents

- `statenvertaling/`: Dutch Statenvertaling verse text, one compressed JSON file per Bible book. The `LocalStatenvertalingBible` adapter in `walkasjesus_app/models/bibles.py` registers it as `NL - SV - Statenvertaling` (`svv-statenvertaling`).
- `openvertaling/`: publisher JSON exports for two separate Dutch translations:
  `OpenVertaling` (`openvertaling`, `OV`) and `OpenVertaling Paraphrase`
  (`openvertaling-parafrase`, `OVP`). Both use **CC0 1.0 (publiek domein)**,
  from [OpenVertaling downloads](https://openvertaling.nl/views/download/download.view.html).
  Keep `open-vertaling-bijbel.json` and `openvertaling-parafrase-bijbel.json`
  in this directory. Their chosen display settings, including divine names,
  are preserved. The plain-text adapter omits note and cross-reference markers,
  and does not replace either edition's text with the embedded `sv1888` text.
  That explicit pairing supplies cross-reference metadata to the existing local
  Statenvertaling as well; its CrossWire verse text and Strong's tags stay intact.
  No other translation receives these shared references. Bible Study shows passage headings
  through its existing section-heading switch and clickable cross-references.
  Cross-references appear under one book icon per verse; hover, click or use the
  keyboard to open the list. Selecting a reference opens a passage preview without
  navigating away.
  References to books absent from the local dataset remain visible without an
  internal link. In the Dutch interface, **OpenVertaling kanttekeningen** is
  available as a separate commentary source, regardless of the selected Bible.
  Reading and searching these editions require no API.Bible calls. Restart
  server processes after replacing the source files to clear the in-memory index.
  Both exports follow Dutch Statenvertaling numbering, including numbered Psalm
  superscriptions. Bible Study uses the existing Dutch-to-Hebrew mapping for
  differences in Hosea, Joel, Malachi and other books. Citation targets use the
  same mapping, preserve verse ranges, and leave chapter-only references readable
  without guessing a verse.

The app reads these files locally, so displaying the Statenvertaling does not require an API.Bible request and does not consume API quota. The source is CrossWire's public-domain `DutSVVA` SWORD module.

## OpenVertaling word links

`openvertaling/woordkoppelingen/` contains 66 compressed files, one per canonical
book. They contain the Dutch `text2026`/`textHerzien` verse text and the
publisher's `woordnummers` links, review status and provenance. The files do not
copy the upstream ground-text, dictionary, HSV or NBG fields.

- **Author and source:** [William Carey Missions, Open Vertaling chapter data](https://github.com/William-Carey-Missions/website-open-bijbelvertaling/tree/4c81705660adeec2b9150a89c003fe87f76ea69c/data).
- **Revision:** `4c81705660adeec2b9150a89c003fe87f76ea69c`. Each compressed book
  also records the SHA-256 of every upstream chapter used.
- **License:** [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/)
  for the OpenVertaling text and the project's own word links, as explicitly
  stated in the [upstream README](https://github.com/William-Carey-Missions/website-open-bijbelvertaling/blob/4c81705660adeec2b9150a89c003fe87f76ea69c/README.md).
  Other sources and software in the upstream repository are not automatically
  CC0; see its [source and license information](https://opengodsword.com/bronnen.html).
- **Source data:** 66 books, 1,189 chapters, 31,175 verses and 427,516 word-link
  records at the pinned revision. These counts describe the source, not the
  number of links usable by this site. Upstream notes that its corpus has not
  been fully checked; a review status is not a guarantee of correctness.

The importer extracts only the relevant CC0 fields from a clean checkout at the
specified revision. For example, with the canonical `data/<book>/` directories
checked out:

```sh
python openvertaling/import_word_alignments.py /path/to/website-open-bijbelvertaling
```

Changing the upstream revision requires reviewing its licensing, source schema
and data before changing the importer's pin. Regenerate all 66 files together.
Restart the website and invalidate its alignment caches after updating the data.
The website's original-language texts remain sourced separately from STEPBible
under its own CC BY 4.0 terms.

`openvertaling/woordkoppelingen/_usage.json.gz` is a derived, text-free
Strong-number concordance for the Dutch word explorer and Strong details.
It counts individual publisher-linked words separately from Statenvertaling and
stores unique OpenVertaling verse references in its Dutch source numbering.
It includes only manually reviewed or automatically high-confidence links with
one Strong number and a valid unambiguous token position, when the source verse
matches the bundled local text (allowing the JAHWEH/YHWH display variant).
These publisher links are not independently verified by the site.

After updating the word links or local OpenVertaling text, regenerate from the
website directory and deploy the resulting file with this submodule:

```sh
python manage.py build_openvertaling_usage
```

Restart website processes and clear the original-text cache after updating the
index. A missing or invalid index is logged and shown as unavailable.

## File format

Each `<Book>.json.gz` is UTF-8 JSON with this structure:

```json
{
  "book": "Genesis",
  "source": "Statenvertaling met Strong-nummers",
  "chapters": {
    "1": {
      "1": "In den beginne schiep God den hemel en de aarde."
    }
  }
}
```

Chapter and verse keys are strings. Text has OSIS markup, notes and headings removed. Only canonical books supported by the app are exported.

## Relationship to tagged Bible data

The matching Strong's tags and Dutch gloss/concordance data are in the separate `data/tagged_bibles/svv/` submodule. The datasets are generated from the same CrossWire module so their verse text and word alignments correspond. In short:

- `data/local_bibles/statenvertaling/` provides the readable verse text.
- `data/tagged_bibles/svv/` provides word-level Strong's links, Dutch word renderings and occurrence references.

The Bible Study Strong's panel uses both: the selected Bible shows its verse text, while the tagged data links each Hebrew/Greek token to its Statenvertaling wording and usage counts.

## Regenerating

From `walkasjesus_website/`, install the optional generation dependency and run:

```bash
pip install pysword
python manage.py build_tagged_strongs_index svv
```

The command downloads CrossWire's `DutSVVA` module and writes both the tagged submodule data and this local verse-text export. To use an already extracted module:

```bash
python manage.py build_tagged_strongs_index svv --module-path /path/to/DutSVVA
```

## Source and attribution

- **Source module:** [CrossWire `DutSVVA` SWORD module ZIP](https://www.crosswire.org/ftpmirror/pub/sword/packages/rawzip/DutSVVA.zip), version 1.0.
- **Module catalogue:** [CrossWire raw SWORD packages](https://www.crosswire.org/ftpmirror/pub/sword/packages/rawzip/).
- **Module metadata:** `DistributionLicense=Public Domain`. The module's `About` field describes the Statenvertaling commissioned by the States-General and translated from the original languages following the Synod of Dordrecht (1618-1619).
- **Generator:** the parent project's `build_tagged_strongs_index` management command uses [pysword](https://github.com/fruiz500/pysword) to read the module and export plain verse text.

This export removes OSIS markup, study notes and headings, and packages the canonical verse text as compressed JSON. Preserve this provenance and public-domain declaration when republishing or regenerating the files. For the paired word-level Strong's data, see [`../tagged_bibles/README.md`](../tagged_bibles/README.md).
