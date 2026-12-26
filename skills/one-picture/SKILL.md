---
name: one-picture
description: "Make one striking illustrated infographic page from a dataset, where a thing from the subject's own world is the chart. Use when data should become a magazine-style spread, one-page infographic or poster with strong visual character. Not for dashboards or plain charts."
---

# One picture

## Make the page

1. **One big picture.** Find one thing from the subject's own world that can be the chart, so its size, length or number is
   the data. A stranger should get the point in one second, from across a room. Give it most of the page.
2. **Bring one thing forward.** Before drawing, choose the few items that carry the point. Draw all the data pale and quiet first, then give
   strong colour and size only to those few, and let the headline say what they show. The rest is context: pale, small, or left out.
3. **Keep the rest quiet.** At most two small supports, each answering a question the big picture cannot. If the page feels thin, make the
   picture bigger or better drawn. Never add a panel.
4. **Exact values stay easy to find** for the items brought forward, beside what they measure. The others can go unlabelled.
5. **Look again.** Render, view it small, then at full size. Fix the worst thing. Do this three times.
6. **Facts.** Draw from the data file in code. Print only numbers in it or plainly derived from it. Give the source.

## Before you hand it over

- **Claims.** A headline, note or group label is true for every case it covers, tested in code. Do not list only the cases that fit. Work out every highest,
  lowest and rank in code; never type one in by eye.
- **Proportion.** If an object holds a share (a phone, a glass, a jar), the full object is exactly 100%. If size is the data, say whether
  to read height, distance or area.
- **Labels.** Run the label tool and fix what is a real fault. It can raise false alarms, and it checks rotated text
  less fully.

The page is one self-contained `page.html`, 1540 x 950 CSS px, unless another size is asked for. Give both tools full paths, here from this skill's folder:

```bash
bash scripts/render.sh /full/path/page.html /full/path/page.png
python3 -B scripts/labels.py /full/path/page.html
```

Both need Google Chrome on a Mac; the label tool also needs playwright, numpy and Pillow, and assumes the default size. `render.sh` opens the
page in Chrome, so any web address in it is loaded, and it leaves a temporary folder behind.
