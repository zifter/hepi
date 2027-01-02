# A page where a beginner reads the first cuneiform signs

- **Date:** 2027-01-02
- **Who:** @zifter, with an AI agent
- **Kind:** process
- **Track:** all
- **Result against comparison:** none, only a page was added
- **Verdict:** none
- **Next step:** a specialist in cuneiform reads the page

[docs/cuneiform.html](../docs/cuneiform.html) is for a reader who knows nothing about cuneiform. It starts with a photo and a question: which number is this? Then come the numbers, nine signs, three tasks "find it on the tablet" and the first three lines of a receipt. After that: how people wrote, nine languages and proto-Elamite on one timeline, 16 excavations on a map, and how the script was read again. The page works without scripts and with the keyboard, in English and Russian. With its 17 photos it weighs about 1 MB.

**Signs.** The numbers and signs come from six objects of the Metropolitan Museum of Art: 57.16.2, 11.217.21, 11.217.19, 59.2, 1988.380.2 and 1988.433.1. We took a sign only if CDLI gives a reading of this very object, and its place in the line fits. The shape was compared by eye with the published hand copy (the two receipts) or with a font of older sign forms. The drawings are ours, made over the photos. The least sure one is the sign for "king": the photo of the seal impression is small and soft, so its thin strokes are approximate. The page says so. Nobody who reads cuneiform has checked this yet.

**Facts.** Each date links to the page where we read it. Where the sources disagree, the page gives a range or says so: when writing began, when the signs were turned, how many tablets a city gave.

**Second check.** A second AI agent, which did not write the page, compared it with the sources. All signs, answers, the receipt and the picture licences held. Eleven places were wrong or unclear and are corrected. The main ones: the page called the start of the main digs "the first dig", though others had dug before in about half of the cities; it gave Grotefend the guess "king" that Münter had made and dropped; it drew the sign for sun from a round disk, while a newer book sees the sun between two mountains; and the lines of the time scale stood beside their labels.

**How many tablets.** After that we looked for a second source for each of the 16 numbers. Ten changed.

| City | Before | Now | Why |
| --- | --- | --- | --- |
| Persepolis | 30,000 | 15,000 ? | separate documents; 30,000 counts every piece |
| Nineveh | 32,000 | 30,000 | two counts: 30,232 and 32,000 |
| Girsu | 30,000 | 40,000 | 30,000 was one find of 1894-95 |
| Susa | none | 4,500 ? | records in the CDLI catalogue; another estimate is 3,165 |
| Nippur | 17,000 | 30,000 ? | 17,000 came from two houses; counts go up to 60,000 |
| Babylon | 5,225 | 11,000 ? | 5,225 is one expedition only |
| Assur | 16,000 | 10,000 ? | the two counts are far apart |
| Uruk | 5,000 | 19,000 ? | 5,000 is only the earliest texts |
| Ur | none | 12,000 | two counts: 11,758 and 11,279 |
| Ugarit | 2,000 | 4,500 ? | 2,000 is only the texts in Ugaritic |

Sippar stays at 60,000, now marked as an estimate: counts go from 32,000 to 70,000. Amarna, Hattusa, Kanesh, Mari and Ebla stay as they were. "?" and a dashed circle mean that the sources disagree or that only one counts everything. Two sources that agree may still rest on the same older book, and the numbers still mix whole tablets and pieces.

**Pictures.** All are CC0: 14 from the museum, three from Wikimedia Commons. We found no free photo of a tablet from Ugarit or Ebla; the letters of Ugarit are drawn by us, and Ebla has no picture.

**For the maintainer.** This change adds 17 lines to [docs/media.json](../docs/media.json), which only the maintainer may do, and lets `tools/check_repo.py` accept pictures in `docs/cuneiform/`. The check now also looks at pictures inside SVG drawings: each must be in the list. Please open the licences before merging.

Works and sources: [LITERATURE.md](../LITERATURE.md#cuneiform-for-beginners-the-page), [SOURCES.md](../SOURCES.md#pictures-on-our-page).
