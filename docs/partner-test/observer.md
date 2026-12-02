# Partner test: the observer's sheet

For the developer, not the partner. The partner gets [brief.md](brief.md) and nothing else.

## Before the partner arrives

- [ ] `git pull` on `assignment-13-2`. `twist/stat-unit` is **not** merged: the partner's stats must be saved
      before the unit change exists (Part 6 needs a "before").
- [ ] Partner access: added as staff to the store if the plan allows it, otherwise your laptop, signed in.
- [ ] Your three photos in a folder the partner can reach (or already uploaded under Content, Files). Nothing else
      in that folder.
- [ ] Empty the home page **in the editor** (remove both Trail-ready sections, Save). Never by editing
      `templates/index.json`. Then `git pull`, so Shopify's "empty" commit is in the history before the run.
- [ ] Theme editor open on **trailhead-gear-theme/assignment-13-2** (#190906040553), not `main` and not the live
      Horizon theme.
- [ ] A timer, and this sheet's log table open to fill in.

## During the run

Watch and don't speak. If they ask something, write it down and say only "use the brief". Log an entry each time
they:

- **get stuck** (no progress for about 20 seconds, or they say so),
- **pick the wrong thing** (wrong block, wrong scheme, wrong setting, then undo it),
- **ask you** anything,
- **finish a step a way you didn't expect** (a workaround is a finding too).

| # | Time | Brief step | Trying to do | What happened | What I'll change (fill in afterwards) |
| --- | --- | --- | --- | --- | --- |
| 1 | | | | | |

Also note: total time, whether they finished every step, and anything they said out loud.

## After the run

1. They click Save. Wait for Shopify's commit on `assignment-13-2` (about ten seconds), then `git pull`.
2. Check the page against the brief: dark section with the heading and three stats in a row, the gear pick (Trek
   Pack 45 L, with its badges), a button to `/collections/camping`; the light section with a photo, a paragraph,
   its button to `/collections/footwear` **hidden**; light section first.
3. Check that the saved stats are what's shown: save the home page's HTML from the connected theme's preview
   (signed in through the storefront password), then
   `python -I tools/check_home.py <saved file>`.
4. Copy the log into the README, **Partner test, First run**.
5. Turn each log row into a code change (never a template change), commit as one "fix what the first run found"
   commit, push, and run Theme Check.
6. Second run: empty the page in the editor again, same partner, same brief. The second log should be shorter.
7. Screenshots of the finished page, desktop and phone, after the second run.

## What I designed in that the partner might trip on

Written before the run so the log can be compared with it. These are guesses, not hints for the partner.

- A **Stat** can't be added straight into the section, only into a group. The section's Add block list has no
  Stat; the **Stats row** group preset (under Layout) has three.
- The scheme picker may show swatches rather than the names Trail light and Night camp: "dark" and "light" then
  have to be read from the colours. (Check what the picker shows before the run.)
- "Beside" the stats needs **Layout: Split** with the stats row first and the gear pick second; "below" works in
  Stacked.
- The button's link is a URL picker: Camping and Footwear are collections to search for.
- Hiding is the eye icon on the block; moving a section is drag-and-drop in the left sidebar.
