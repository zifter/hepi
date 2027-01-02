# A page where a beginner reads the first cuneiform signs

- **Date:** 2027-01-02
- **Who:** @zifter, with an AI agent
- **Kind:** process
- **Track:** all
- **Result against comparison:** none, only a page was added
- **Verdict:** none
- **Next step:** a second person checks every sign on the photos again; a specialist in cuneiform reads the page

[docs/cuneiform.html](../docs/cuneiform.html) is for a reader who knows nothing about cuneiform. It starts with a photo and a question: which number is this? Then come the numbers, nine signs, three tasks "find it on the tablet" and the first three lines of a receipt. After that: how people wrote, nine languages and proto-Elamite on one timeline, 16 excavations on a map, and how the script was read again. The page works without scripts and with the keyboard, in English and Russian. With its 17 photos it weighs about 1 MB.

**Signs.** The numbers and signs come from six objects of the Metropolitan Museum of Art: 57.16.2, 11.217.21, 11.217.19, 59.2, 1988.380.2 and 1988.433.1. We took a sign only if CDLI gives a reading of this very object, and its place in the line fits. The shape was compared by eye with the published hand copy (the two receipts) or with a font of older sign forms. The drawings are ours, made over the photos. The least sure one is the sign for "king": the photo of the seal impression is small and soft, so its thin strokes are approximate. Nobody who reads cuneiform has checked this yet.

**Facts.** Each date links to the page where we read it. Where the sources disagree, the page gives a range or says so: when writing began, when the signs were turned, how many tablets a city gave. The counts of tablets mix whole tablets and pieces, so they can be compared only roughly.

**Pictures.** All are CC0: 14 from the museum, three from Wikimedia Commons. We found no free photo of a tablet from Ugarit or Ebla; the letters of Ugarit are drawn by us, and Ebla has no picture.

**For the maintainer.** This change adds 17 lines to [docs/media.json](../docs/media.json), which only the maintainer may do, and lets `tools/check_repo.py` accept pictures in `docs/cuneiform/`. The check now also looks at pictures inside SVG drawings: each must be in the list. Please open the licences before merging.

Works and sources: [LITERATURE.md](../LITERATURE.md#cuneiform-for-beginners-the-page), [SOURCES.md](../SOURCES.md#pictures-on-our-page).
