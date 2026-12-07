# Trailhead Gear theme

Trailhead Gear's Shopify theme. It is built on Shopify's [Skeleton theme](https://github.com/Shopify/skeleton-theme)
release v1.0.0 (MIT, see [LICENSE.md](LICENSE.md)). Skeleton is the first commit in this repo, unchanged.

## Run it

You need:

- **Shopify CLI 5.0.1**, pinned, with auto-upgrade off (5.0.2 and 5.1.0 are newer than two weeks):
  ```bash
  npm install -g @shopify/cli@5.0.1
  shopify config autoupgrade off
  shopify version            # 5.0.1
  ```
- **Node 22.12 or newer** (developed on Node 24).
- **VS Code** with the **Shopify Liquid** extension.
- Access to the dev store, which is on the Plus plan.

Start a preview against the store from your working branch:

```bash
git switch assignment-13-1
git pull                     # the theme editor commits to main; see Theme decisions, question 7
shopify theme dev --store <your-store>.myshopify.com --store-password "<storefront password>"
```

A dev store is always password-protected. The storefront password is set under **Online Store, Preferences**.
It is never written in this repo or its pull requests. Ask the store owner for it privately.

`shopify theme dev` prints a local URL (`http://127.0.0.1:9292`) and a share link. The audit page is at
`/collections/all?view=audit`.

Lint before every push:

```bash
shopify theme check          # must report no offenses; nothing is turned off in .theme-check.yml
```

### Where the products come from

The store starts empty: it was created from the Dev Dashboard with **Generate test data** left unticked. Then:

1. The store currency was set to South African rand (ZAR) **before** any product was added (Settings, General,
   Store defaults, the ⋯ menu, Change store currency).
2. The 30 products were imported from `trailhead-gear-products.csv`, from the course instructor (Products, Import).
   All 30 are active. The CSV isn't in this repo; ask the instructor for it.
3. Three collections were added by hand (Products, Collections, Add collection):
   - **Camping**: the product tag is `camping` (smart collection).
   - **Footwear**: the product type is `Boots` (smart collection).
   - **Coming soon**: manual, with no products.
4. **Not done yet:** two products are meant to have a photo taken by the store owner, with alt text, and the other 28
   none, so the card's placeholder can be seen. For now all 30 have no image (see [Still open](#still-open)).

### Branches and themes

| Git branch | Shopify theme | Who writes to it |
| --- | --- | --- |
| `main` | **trailhead-gear-theme/main**, connected through Online Store, Themes, Add theme, Connect from GitHub. Unpublished. | Merged pull requests, and Shopify itself whenever someone saves in the theme editor |
| `assignment-13-1` | A development theme made by `shopify theme dev` | The developer |
| `assignment-13-2` | **trailhead-gear-theme/assignment-13-2**, a second theme connected to this branch (Connect from GitHub). Unpublished. | The developer, and Shopify whenever someone saves in that theme's editor (the partner's home page) |

## Theme decisions

Written before any Liquid. A reviewer checks the theme against these answers.

### 1. Which variant does a card describe?

**One variant: `product.selected_or_first_available_variant`.** On a collection page no variant is selected, so
this is **the first variant that is available**, in the product's variant order. If every variant is sold out, it is
the first variant. The card takes its price, compare-at price, Sale badge and stock badge from that one variant only.
`product.price`, `product.compare_at_price_max` and `product.available` are never read on the card, because
they mix variants.

- **Summit Down Jacket** (S: 0 left, M: 2, L: 9, all R 2 499,00, tracked, deny). Small is sold out, so the card
  describes **M**: R 2 499,00 and **Only 2 left**. It doesn't say Sold out, because the jacket can still be bought in M,
  and it doesn't say 9 left, because that's L's stock. If all three sizes sold out, it would describe S and say Sold out.
- **Fynbos Fleece** (S and M: R 999,00; L: R 799,00, compare-at R 999,00). Every size is in stock, so the card
  describes **S**: **R 999,00, nothing struck through and no Sale badge**. Only L is on sale, and L isn't the variant the
  card describes. Reading `product.compare_at_price_max` would have put Sale on this card.

The audit page lists the variant each card uses, by title, so this can be checked for every product.

### 2. The stock table

`tracked` means the variant's `inventory_management` is not blank (Shopify tracks its quantity). `deny` and
`continue` are its `inventory_policy`. `available` is the variant's `available`.

| Case | Variant state | Card shows | Trailhead Gear products (the variant the card describes) |
| --- | --- | --- | --- |
| Tracked, 1 left | tracked, deny, qty 1, available | **Only 1 left** | Bivvy Shelter; Otter Approach Shoe (size 8, because 7 is sold out) |
| Tracked, 4 left | tracked, deny, qty 4, available | **Only 4 left** | Hydration Pack 10 L |
| Tracked, 2 or 3 left | tracked, deny, qty 2–3 | **Only 2 left**, **Only 3 left** | Summit Down Jacket (M), Amatola Hiking Boot (7) |
| Tracked, 5 left | tracked, deny, qty 5, available | nothing (5 is not under 5) | Drakensberg Insulated Vest (5 of each size), Sleeping Mat |
| Tracked, 0 left | tracked, deny, qty 0, not available | **Sold out** (image greyed) | Karoo Windbreaker (every size), Trekking Poles |
| Not tracked | `inventory_management` blank, always available | nothing: `inventory_quantity` is the number sold, not the number left | Ultralight Trail Tent (made to order), Camp Slide, Sleeping Bag -5 C |
| 0 left, still for sale (back-ordered) | tracked, continue, qty ≤ 0, available | **Ships on back-order**, never "Only N left" and never Sold out | Family Cabin Tent |
| Tracked, continue, 1 to 4 left | tracked, continue, qty 1–4, available | nothing: it can't run out, so a scarcity badge would be untrue | none in the CSV |
| On sale and low at once | compare-at > price, tracked, deny, qty 1–4 | **Only N left**, then **Sale** | Basecamp Dome Tent (2-person: 4 left), Trek Pack 45 L (45 L: 3 left), Camp Stove (2 left) |
| On sale and back-ordered | compare-at > price, tracked, continue, qty ≤ 0 | **Ships on back-order**, then **Sale** | Expedition Pack 65 L |
| On sale and sold out | compare-at > price, not available | **Sold out**, then **Sale**. The Sale badge follows the variant's own prices, as the brief's badge table says, so it never disagrees with the struck-through price beside it. | none in the CSV |
| On sale, otherwise nothing | compare-at > price | **Sale** | Trail Runner (every size on sale, 8 left) |
| Compare-at **equal** to price | compare-at = price | nothing: the test is "above", so nothing is struck through either | Coastal Softshell (R 1 299,00 and R 1 299,00) |
| Everything else | tracked, deny, 6 or more | nothing | the other 12 products |

**Yes, a card can show two badges, never more.** The order is: first the stock badge (Sold out, Only N left or Ships
on back-order, at most one), then Sale. Stock comes first because it decides whether the shopper gets the item
before their trip; the price is already on the card.

The audit page (`/collections/all?view=audit`) shows every product's variant state next to the badges the snippet
renders for it, so this table can be checked row by row.

### 3. Where "under 5" lives

In one line of one file: `snippets/stock-badges.liquid`, `assign low_stock_below = 5`, next to the only comparison
that uses it. The card, the product page and the audit page all render that snippet, and no other file looks at
stock. Making it "under 3" changes **one file**.

In the threshold twist ("5 or under" instead of "under 5"), two products in the CSV have exactly 5 of the card's
variant, so both must change on the audit page: the **Drakensberg Insulated Vest** and the **Sleeping Mat** go from
nothing to **Only 5 left**. Nothing else changes.

### 4. Every word a shopper reads, and its key

All keys are in `locales/en.default.json`. No shopper-facing word is written in the markup.

| Where | Words | Key | Count or values |
| --- | --- | --- | --- |
| Badge | Sale | `products.badges.sale` | – |
| Badge | Only 1 left / Only 4 left | `products.badges.only_left` | **count** (`one`, `other`) |
| Badge | Sold out | `products.badges.sold_out` | – |
| Badge | Ships on back-order | `products.badges.backorder` | – |
| Card, product page | Price, Sale price, Regular price (read by screen readers before each amount) | `products.price.price`, `.sale_price`, `.regular_price` | – |
| Card | Jacket, Tent, Boots, Pack, Accessory | `products.category.jacket` … `products.category.accessory` | – |
| Grid | Showing 13–24 of 30 | `collections.showing` | **values** `from`, `to`, `total` |
| Grid | Pages (the nav's label), Previous, Next | `collections.pagination.label`, `.previous`, `.next` | – |
| Grid | Page 2 (screen-reader label of a page link) | `collections.pagination.page` | **values** `number` |
| Grid | There are no products in this collection yet. | `collections.empty` | – |
| Product page | Also in this collection | `products.product.also_in_collection` | – |
| Product page | Options, Quantity, Add to cart, Sold out (button) | `products.product.variant`, `.quantity`, `.add_to_cart`, `.sold_out` | – |
| Audit page (staff only) | Column headings, Yes, No | `audit.*` | – |

"Only 1 left" and "Only 3 left" are the same key with a `count`, so a language with different plural forms can
translate it properly. The collection and product titles, descriptions and variant titles come from the store's data
and are escaped.

### 5. Images

The grid has 2 columns on a phone (under 750px), 3 on a tablet (750–989px) and 4 on a laptop (990px and up),
with 16px gaps, inside the page margin (20px a side by default). The page is 90rem wide, or 110rem if the merchant
picks Wide.

| Screen | Card width |
| --- | --- |
| Phone, 360–430px wide | about 150–190px |
| Tablet, 750–989px | about 220–300px |
| Laptop, 1280px | about 300px; at most about 420px on the widest page |

- `image_url: width: 840`: the largest file, enough for a 420px card on a 2x screen.
- `widths: '165, 240, 330, 420, 600, 840'`: so a phone (2 × 190px) picks 420 or less, not 840.
- `sizes` is worked out in the card from the merchant's own **page width** and **page margin** settings, so it stays
  true when they change them in the theme editor. With the defaults (90rem, 20px) it is
  `(min-width: 1440px) 338px, (min-width: 990px) calc((100vw - 88px) / 4), (min-width: 750px) calc((100vw - 72px) / 3), calc((100vw - 56px) / 2)`:
  the page margins plus the gaps, divided by the number of columns, and a fixed width once the page stops growing.
  "Also in this collection" uses the same 2, 3 and 4 columns, so the same `sizes` is true there too.
- The product page's photo is one column below 990px and half the page above it, worked out the same way
  (`image_url: width: 1440`, `widths: '360, 540, 720, 960, 1200, 1440'`), eager for the first photo only.
- **Eager for the first 4 cards on every page, lazy after.** 4 is the widest row (laptop), so the first row is never
  lazy on any screen. On a phone that also makes the second row eager, which costs two small images. The grid works
  this out from `forloop.index` and passes `eager` to the card, because `forloop` doesn't reach inside a rendered
  snippet. "Also in this collection" is below the fold, so its cards are all lazy.
- The image sits in a square box (`aspect-ratio: 1`, `object-fit: cover`), so the grid doesn't shift as images
  load, whatever the photo's shape.
- **No photo:** `placeholder_svg_tag` (`product-1`) in the same square box, never a broken `<img>`.

### 6. Files added or changed, and why there

| File | Folder's job | Why it's there |
| --- | --- | --- |
| `snippets/stock-badges.liquid` (new) | Snippet: a reusable piece, given values, that outputs HTML | The only file that decides badges, given a variant. Card, product page and audit page all render it. |
| `snippets/price.liquid` (new) | snippet | One variant's price with `money`, and its compare-at struck through when it's on sale. Card and product page share it. |
| `snippets/product-card.liquid` (new) | snippet | The card: documented, given a product (and whether its image is eager). Used by the grid and "Also in this collection". |
| `snippets/pagination.liquid` (new) | snippet | The page links in a labelled `nav`, only when there's more than one page. The grid and the audit page both page. |
| `sections/collection.liquid` (changed) | Section: what a template is made of, editable in the theme editor | The grid: 12 a page, the "Showing" line, the page links, the empty message. |
| `sections/product.liquid` (changed) | section | The product page: badges beside the price, and "Also in this collection". |
| `sections/collection-audit.liquid` (new) | section | The audit table. |
| `templates/collection.audit.json` (new) | Template: which sections a page type shows | An alternate collection template that shows only the audit section. |
| `locales/en.default.json` (changed) | Locale: the words | Every word above. |
| `locales/en.default.schema.json` (changed) | Locale for the theme editor | The audit section's name in the editor. |
| `assets/critical.css` (changed) | Asset: a static file every page loads | One `.visually-hidden` class, for words only screen readers need ("Sale price"). |
| `layout/theme.liquid` | Layout: the page shell | **Not changed.** The head, header and footer need nothing new. |
| `config/settings_data.json` | Config | **Never changed on a branch.** It belongs to the merchant (see question 7). |

**Why the audit page is an alternate template, not a change to the collection template:** the shoppers' collection
page stays exactly what shoppers see. The audit is a different view of the same collection object, so it gets its own
template (`collection.audit.json`), opened with `?view=audit` on any collection, with no admin setting. It renders
the same badge snippet as the card, so it shows the real logic, not a copy of it. Nothing on the shoppers' page has to
check whether it is "in audit mode".

### 7. Git flow

- `main` is connected to the unpublished **trailhead-gear-theme/main** theme. Shopify commits to `main` whenever
  someone saves in the theme editor (batched about ten seconds apart), so `main` moves without me.
- I work on `assignment-13-1`, with `shopify theme dev` running from it (a development theme, not the connected one).
  I never use `--theme-editor-sync` and never push to `main`.
- **Before I start, every time:** `git fetch origin` and `git merge origin/main` on my branch.
- **Before every push:** `git fetch origin`, `git merge origin/main` if `main` moved, `shopify theme check` (no
  offenses), then push the branch.
- **Before opening the pull request:** merge `origin/main` once more so the merchant's latest editor commit is in my
  branch. I keep their `config/settings_data.json` (I never edit it, so the merge doesn't conflict). Then check
  `git log --oneline --graph`, check the merchant's values are still in `settings_data.json`, and run Theme Check.
- The pull request is merged with a merge commit, never by force-pushing, so Shopify's commit stays in the history.

### 8. What Theme Check can't tell me, and how I check it instead

| Theme Check doesn't check | How I check it |
| --- | --- |
| That a badge matches the stock table | The audit page, row by row against question 2, for all 30 products; and the threshold change to "5 or under". |
| `render` arguments against the doc header: a missing, unknown or wrongly typed one passes in the terminal | **The VS Code Shopify Liquid extension caught it:** a card rendered without its `product` showed *MissingRenderSnippetArguments: Missing required argument 'product' in render tag for snippet 'product-card'* in the Problems panel, while `shopify theme check` said "no offenses". I don't rely on the extension alone either: I read every `render` against the snippet's `@param` list, and open each page in the preview, where a card with no product is an empty placeholder with no title and no price. |
| `image_url` with no width or height | Reading every `image_url`, and checking the `srcset` in DevTools on a phone-sized window. |
| That the right image size downloads | DevTools, Network tab, at phone, tablet and laptop widths. |
| Eager and lazy | DevTools: `loading="eager"` on cards 1–4 only, on each page. |
| Pagination numbers and the last page ("25–30", not "25–36") | Opening pages 1, 2 and 3 of `/collections/all`, Camping, Footwear and Coming soon. |
| A long title breaking the grid | Looking at the trail map's card at 360px wide. (In the CSV the title is `Trail Map: Drakensberg North`, 28 characters; the card wraps any title, even one long unbroken word, with `overflow-wrap: anywhere` and `minmax(0, 1fr)` columns.) |
| That a translation reads right, and that plural forms are complete | Reading the locale file, and the audit page for products with 1 and 4 left. |
| That the merchant's settings survived a merge | `git log --oneline --graph` and `git diff` on `config/settings_data.json` after merging `main`. |

## Editor decisions

Assignment 13.2: the home page is built by the merchant in the theme editor, from a **Trail-ready** section and
theme blocks. Written before any schema. A partner and a reviewer check the section against these answers.

### 1. Every block: its settings, what it needs, and what an empty one shows

"Needs" is the setting without which the block has nothing sensible to show. When it is empty, a shopper sees
**nothing at all** (no empty box, no broken image, no dead button), and the merchant sees, in the editor only
(`request.design_mode`), a dashed note saying what to fill in, so the block can still be found and clicked.

| Block (file) | Settings (id: type, default) | Needs | Empty, as a shopper sees it | Empty, in the editor |
| --- | --- | --- | --- | --- |
| Heading (`blocks/heading.liquid`, new) | `heading`: text, "Built for the trail"; `size`: select large/medium, large; `alignment`: text alignment, left | `heading` | Nothing | Note: "Heading: add a heading, or hide this block" |
| Text (`blocks/text.liquid`, Skeleton's) | `text`: text, "Text"; `text_style`: select, title; `alignment`: text alignment, left. **Unchanged ids.** A second preset, **Paragraph**, starts as normal text. | `text` | Nothing | Note: "Text: add some text" |
| Image (`blocks/image.liquid`, new) | `image`: image picker (no default possible); `aspect_ratio`: select original/landscape/square/portrait, landscape | `image` | Nothing (never a broken `<img>`) | Shopify's landscape placeholder drawing, in the chosen shape, with the note "Image: choose a photo" |
| Button (`blocks/button.liquid`, new) | `label`: text, "Shop now"; `link`: URL, `/collections/all`; `style`: select primary/secondary, primary | `label` **and** `link` | Nothing (a button without both is a dead button) | Note: "Button: add a label and a link" |
| Stat (`blocks/stat.liquid`, new) | `value`: text, "1.6 kg"; `label`: text, "Pack weight" | `value` | Nothing (a label without a number says nothing) | Note: "Stat: add a value, such as 1.6 kg" |
| Gear pick (`blocks/gear-pick.liquid`, new) | `eyebrow`: text, "Gear pick"; `product`: product (Shopify allows no default for a product) | `product` | Nothing | Note: "Gear pick: choose a product" |
| Group (`blocks/group.liquid`, Skeleton's) | `layout_direction`, `alignment`, `padding`: **unchanged ids**; `gap`: range 0–64px, 24 (new) | nothing: it is a container | Its blocks; an empty group takes no space | An empty group shows Shopify's own "add block" target |

The gear pick renders the product card from 13.1 (`snippets/product-card.liquid`), so its badges come from
`snippets/stock-badges.liquid` like every other card. The block passes the product and nothing else; it never reads
stock. Clearing an optional setting (a stat's `label`, the gear pick's `eyebrow`) just leaves that line out.

### 2. Which blocks may go where

| Container | Accepts | Why |
| --- | --- | --- |
| **Trail-ready section** | `heading`, `text`, `image`, `button`, `gear-pick`, `group` (named, not `@theme`) | A list, not `@theme`, so a block added to the theme later doesn't appear here by accident. **No `stat`:** a single stat loose in the section is a big number with no row around it. Stats go in a group. |
| The section's own heading | Static `heading`, id `heading` | Always first (question 6). |
| **Group** (Skeleton's) | `@theme`: every public block, stats included | A group is the general container: a row of stats, a column of text and a button. That is where a stat is at home. Group presets: Column, Row, and a new **Stats row** (a row with three stats in it), so the merchant never builds a row by hand. |
| Private blocks | **None** | Every block here is useful on its own in a group, so none is hidden behind an `_` name. |

### 3. Colour schemes

A `color_scheme_group` (`color_schemes`) in `config/settings_schema.json`, under Colours. Each scheme has four
colours: `background`, `text`, `button`, `button_label`. `snippets/css-variables.liquid` turns every scheme into a
class, `.color-<scheme id>`, that sets `--color-background`, `--color-foreground`, `--color-button` and
`--color-button-label` (and the badge colours, below). That is the only place scheme colours are written. A section
adds the class and nothing else.

| Scheme (id) | Background | Text | Button | Button label | Text on background | Button label on button | Button against background |
| --- | --- | --- | --- | --- | --- | --- | --- |
| **Trail light** (`trail-light`) | `#F5F2EA` | `#1F2A22` | `#2F5D3A` | `#FFFFFF` | **13.29:1** | **7.64:1** | 6.83:1 |
| **Night camp** (`night-camp`) | `#14201A` | `#EEF2EA` | `#E3A64F` | `#14201A` | **14.80:1** | **7.86:1** | 7.86:1 |

(WCAG 2 contrast. 4.5:1 is the floor for text; the button against its background only needs 3:1.)

**The 13.1 card inside a scheme.** The badge and sale colours were typed for a light page (`#9A3412` and friends).
On Night camp they would fail, so each scheme also gets badge colours, chosen in the same one place by the
background's brightness (`color_brightness`): the 13.1 colours on a light scheme (6.5:1 or more on `#F5F2EA`), and
light ones on a dark scheme (`#FDBA74` low stock 9.95:1, `#93C5FD` back-order 9.31:1, `#FCA5A5` sale 8.84:1 on
`#14201A`). That holds for any scheme the merchant makes later, too. The card's image box and placeholder now use
`currentcolor`, not black, for the same reason.

**Skeleton's `background_color` and `foreground_color`: kept.** They colour the page outside the sections (header,
footer, collection and product pages), and the merchant has already saved `#E8EFE5` under `background_color`
(question 7 of Theme decisions). Removing the ids would throw that choice away; replacing them with a scheme would
recolour pages this assignment doesn't touch. The schemes colour sections; the two settings colour the page.

**What a scheme can't promise:** the merchant can edit a scheme's colours in Theme settings. The two schemes as
shipped pass; a scheme they change is checked with the same contrast script (question 8), and the info line on the
setting says so.

**Found while building:** Shopify refuses a scheme group whose background role has no gradient
(`role: background.gradient must refer to a definition with type: color_background`, from the upload, not from Theme
Check). So each scheme also has an optional `background_gradient`, empty in both schemes. It is used, not just
declared: when set, `css-variables.liquid` draws it over the background colour; its info line asks for a gradient
close to that colour so the contrast above still holds.

**Why `config/settings_data.json` changed on this branch:** a scheme's colours are stored there, under
`current.color_schemes` (the schema only describes the fields). The commit only adds `trail-light` and `night-camp`;
the merchant's saved `max_page_width` and `background_color` are kept byte for byte.

### 4. The layout setting

`layout` (select), on the section:

| Option | What it does | Settings that only appear for it (`visible_if`) |
| --- | --- | --- |
| **Stacked** (`stacked`, default) | The heading, then each block below the last, full width | `content_width`: full or narrow (48rem, for reading text) |
| **Split** (`split`) | The heading across the top, then the blocks in **two columns** from 750px wide, in order: block 1 left, block 2 right, block 3 left… On a phone it stacks, whatever is chosen (an info line says so). | `split_ratio`: equal, wider left, wider right; `vertical_alignment`: top or centre |

So "stats beside a gear pick" is Split with the stats row first and the gear pick second; "a photo beside text" is
Split with the image first and a column group second.

The section also has `color_scheme` and, under **Spacing**, `padding_top`, `padding_bottom` (0–160px) and `gap`
(between blocks). Header settings group the sidebar: **Colour**, **Layout**, **Spacing**.

### 5. Presets

| Preset | Starts with | For |
| --- | --- | --- |
| **Trail-ready: stats** | Night camp, Stacked. Heading "Built for the trail"; a Stats row (a group, Row) with 1.6 kg / Pack weight, 20 000 mm / Waterproof rating, 2 years / Warranty; a button "Shop the range" to `/collections/all` | The home page, a "why our gear" band; a collection page's intro |
| **Trail-ready: image and text** | Trail light, Split, equal, centred. Heading "Made for the mountains"; an image; a column group with a paragraph about the shop and a button "Shop now" to `/collections/all` | The home page's "about us" band; a landing page |

Shopify allows no default image or product, so on the first add the image shows the placeholder drawing **in the
editor only** (a shopper sees the rest of the section and no image until one is chosen), and a gear pick has to be
added by the merchant: it isn't in a preset, because a preset that shows nothing to shoppers isn't finished.

### 6. What the merchant can't do, on purpose

| Limit | Why |
| --- | --- |
| The heading is a **static block**: editable and hideable, but it can't be removed or moved, and it is always first | Every Trail-ready band says what it is about before it shows numbers. It is an `h2`, so the page's outline stays right however blocks are moved. Hide it if a band really needs no heading. |
| **At most 8 blocks** directly in a section (`max_blocks`; the heading doesn't count) | A home-page band with more than eight things is a page. Split pairs blocks into rows, and past eight the band is taller than a phone screen several times over. Shopify's own ceiling is 50. |
| **No stat outside a group** | A stat is one of a row. Alone it is a big unexplained number. |
| **No colour pickers on sections or blocks**, only the scheme | Every colour on a section comes from a scheme that has been checked for contrast. |
| **No heading level setting** | The section heading is always `h2`, under the page's own title. |

### 7. Every setting id, and the rule when a design changes

| File | Setting ids |
| --- | --- |
| `config/settings_schema.json` | `color_schemes` (group; each scheme `background`, `background_gradient`, `text`, `button`, `button_label`); scheme ids `trail-light`, `night-camp`; Skeleton's ids unchanged |
| `sections/trail-ready.liquid` | `color_scheme`, `layout`, `content_width`, `split_ratio`, `vertical_alignment`, `padding_top`, `padding_bottom`, `gap` |
| `blocks/heading.liquid` | `heading`, `size`, `alignment` |
| `blocks/text.liquid` | `text`, `text_style`, `alignment` (Skeleton's) |
| `blocks/image.liquid` | `image`, `aspect_ratio` |
| `blocks/button.liquid` | `label`, `link`, `style` |
| `blocks/stat.liquid` | `value`, `label`; `unit` (new in Part 6, optional) |
| `blocks/gear-pick.liquid` | `eyebrow`, `product` |
| `blocks/group.liquid` | `layout_direction`, `alignment`, `padding` (Skeleton's), `gap` |

Block **file names** are ids too: a template stores `"type": "stat"`, so `blocks/stat.liquid` is never renamed.

**The rule, once a merchant may have saved a page with it:**

1. Never rename or remove a setting id, a block file, or a select option's `value`. The editor saved values under
   them in a file I don't own (`templates/*.json`), and Theme Check won't notice (question 8).
2. A new idea gets a **new id**, with a default that leaves every saved page looking as it did, unless the change is
   one the owner asked for on every page.
3. A setting's type only changes to one that reads the same value (text to textarea), never to one that doesn't.
4. Labels, info lines and defaults may change. A default only affects blocks added after it.
5. My commits never touch `templates/index.json`: that is the merchant's page, changed in the editor and committed
   by Shopify.

**The unit twist (Part 6), decided now:** the owner wants "1.6" large and "kg" small **on every stat**, so the saved
stats change **without anyone opening the editor**. `value` stays as it is and is still read. The stat splits it at
its last space when the part before contains a digit and the last word contains none: "1.6 kg" → 1.6 + kg,
"20 000 mm" → 20 000 + mm, "2 years" → 2 + years, while "Free returns" stays whole. A new optional `unit` setting
(default empty) lets a new stat give its unit explicitly. I chose "changes on its own" over "opt in" because the owner
asked for every stat, and an opt-in would leave their own page unchanged until someone edits each block.

### 8. What Theme Check can't tell me, and how I check it instead

| Theme Check doesn't check | How I check it |
| --- | --- |
| A **renamed setting id**: the template still holds the old id, Theme Check reads both files and says nothing about the template, and the block silently shows its default | `tools/check_home.py`: it reads `templates/index.json` and checks that every saved stat value and label appears on the rendered home page. And looking at the page. **Seen for real** ([Checks I've seen fail](#assignment-132)): with `value` renamed to `stat_value`, Theme Check flagged only my own presets (**ValidSettingsKey**). Once those were renamed too, it reported no offenses, while all three of the merchant's stats showed "1.6 kg". `check_home.py` failed on two of them. The first passed only because its saved value happens to equal the default, which is why the page has to be looked at as well. |
| That **a person can build the brief** with the editor | The partner test: someone who has never seen the code, from the brief only, logged ([Partner test](#partner-test)). |
| **Empty states**: what a shopper sees when every field is cleared | Each block with its fields cleared, viewed as a shopper (no `design_mode`) and in the editor; screenshots in the PR. |
| **Contrast** of a scheme | The contrast numbers in question 3, from a script (WCAG formula) run on every scheme's text/background and label/button. |
| That `visible_if` hides the right setting | Switching layout in the editor and watching the sidebar. |
| That every block **can be selected** | Clicking each block in the preview; it opens its settings. Every block here sets `"tag": null`, so Shopify adds no wrapper, and each puts `block.shopify_attributes` on its own root element (and on its editor note when it is empty). |
| That a preset **looks finished** | Adding each preset to an empty page and looking at it, desktop and phone. |
| A **trailing comma** in a schema | The editor refuses the file on upload (`shopify theme dev` reports it); I read the JSON. |
| That my commit **didn't change the merchant's page** | `git show --stat` on every commit: no `templates/index.json`. |

## Custom data decisions

Assignment 13.3. Written before any definition was created. A product's specs live on the product, as metafields
with rules, and size charts live in one shared place that many products point to. The theme reads them, and so does
the Admin API ([graphql/queries.graphql](graphql/queries.graphql)).

### 1. Each spec: metafield or metaobject, which type, which validation, and why

| Spec | Where | Type | Validation | Why |
| --- | --- | --- | --- | --- |
| Weight | Product metafield `custom.weight` | `weight` | Minimum **1 g**, maximum **50 kg** | A weight is a number with a unit, so the merchant picks the unit from a list and can't type "about 2 kilos". Liquid gets a measurement (`value` 1.6, `unit` "kg"), so the theme can do arithmetic on it. The minimum is above zero: 0 g and 0.5 g are refused ("Value has a minimum of 1 g."). 50 kg is far above the heaviest product (the Family Cabin Tent, 9.5 kg) and still refuses a slip of the keyboard such as 1 600 kg (tried with 51 kg: "Value has a maximum of 50 kg."). |
| Waterproof rating | Product metafield `custom.waterproof_rating` | Single line text | **Preset choices**: `Not waterproof`, `Water-resistant`, `Waterproof 10 000 mm`, `Waterproof 20 000 mm` | The merchant picks from a list, so "waterproof 10000mm" and "Waterproof 10 000 mm" can't both exist. Week 14's storefront filters on these exact values. They are words, not a number, because "Water-resistant" has no millimetre figure. The space in "10 000" is an ordinary space, so the API value is typed the same way. |
| Materials | Product metafield `custom.materials` | List of single line text | Each item at most 60 characters | One item per material, so the page can show a list without splitting on commas. Free text, because materials don't come from a fixed set. |
| Size chart | **Metaobject** `size_chart` (Size chart), and a product metafield `custom.size_chart` | Metafield: metaobject reference, **limited to the Size chart definition** | Entries need a title, columns and rows | Many products share one chart (every jacket uses the Jackets chart). Copying it onto 6 jackets would mean 6 places to fix. The reference is limited to Size chart, so a product can't point to some other kind of entry. |

Every definition has **Storefronts access** turned on. Liquid needs it to read the metaobject, and Week 14's headless
storefront needs it for all four.

**Why a weight metafield when every variant has a shipping weight.** The shipping weight is per variant and is for
couriers and shipping rates. It is the parcel, packed, and it is often rounded up. The merchant can change it for a
courier's rules without changing what the shopper reads. The weight spec is for the shopper: the product's own weight,
the number they compare between two tents. It is one value per product, so it doesn't change with size. Mixing the two
would show a shopper the box's weight, or charge shipping on the product without its packaging.

**How the weight reads naturally** ([snippets/weight.liquid](snippets/weight.liquid)). The snippet turns the value
into grams whatever unit the merchant typed it in (kg × 1000, lb and oz converted), then rounds. Under 1 000 g it
shows grams ("420 g"). From 1 000 g up it shows kilograms with one decimal, and drops ".0" ("1.6 kg", "2 kg"). It
rounds before choosing, so 999.6 g reads "1 kg", not "1000 g". The words around the number come from the locale file
(`products.specs.weight_g`, `products.specs.weight_kg`). The product page and the card both use this one snippet.

In the admin: [all four](docs/evidence/13.3/admin-definitions.png), [weight](docs/evidence/13.3/admin-definition-weight.png), [waterproof rating](docs/evidence/13.3/admin-definition-waterproof-rating.png),
[materials](docs/evidence/13.3/admin-definition-materials.png), [size chart](docs/evidence/13.3/admin-definition-size-chart.png).

### 2. The size chart

A **Size chart** metaobject definition, type `size_chart`:

| Field | Key | Type | Required | Example (Jackets) |
| --- | --- | --- | --- | --- |
| Title (the entry's display name) | `title` | Single line text | Yes | Jackets |
| Column headings | `columns` | List of single line text | Yes | Size · Chest (cm) · Waist (cm) · Sleeve (cm) |
| Rows | `rows` | List of single line text, one row each, cells separated by `\|` | Yes | `M \| 96–102 \| 82–88 \| 86` |
| Note | `note` | Multi-line text | No | Measure over a light base layer. |

A table doesn't fit in one metafield type the merchant can edit comfortably. A JSON field would make them edit
brackets and quotes. One line per row, with `|` between cells, is a list they edit row by row in the admin, and the
theme splits each line. The first cell of each row is the row's heading (the size).

Options: **Storefronts access** on, and **Active/Draft status** (publishable) on, so a chart can be prepared as a
draft before shoppers see it. Entries: **Jackets**, **Packs** and **Boots**, made with
`metaobjectCreate`.

In the admin: [the definition](docs/evidence/13.3/admin-definition-size-chart-metaobject.png), [the entries](docs/evidence/13.3/admin-size-chart-entries.png), [Jackets](docs/evidence/13.3/admin-entry-jackets.png),
[Boots](docs/evidence/13.3/admin-entry-boots.png), [Packs](docs/evidence/13.3/admin-entry-packs.png).

**How a product points to one.** The product's `custom.size_chart` metafield holds the entry's id: one reference, not
a copy. The theme reads `product.metafields.custom.size_chart.value`, which *is* the entry. It never loops over all
entries to find one.

**What happens to the products when the entry is:**

- **Edited:** every product pointing to it shows the change on its next page load, with nothing done to the products.
  That is the second twist: one edit to Jackets, two jacket pages updated.
- **Made a draft:** on the storefront a draft entry is `nil`. Every product pointing to it shows **no chart** (no
  empty table: the snippet checks for rows). The products still point to it, so making it active again brings the
  chart back everywhere.
- **Deleted:** Shopify clears `custom.size_chart` on every product that pointed to it, so the page shows no chart, the
  same as a product that never had one. Making the entry again doesn't bring the links back. Draft is the safe way.

Draft, active again and deleted were each tried on a throwaway entry linked to the Gaiters: the chart went, came back
and went, and after the delete the product's metafield read `null`.

### 3. What the product page shows, for every spec, some, and none

The specs sit under the description ([snippets/product-specs.liquid](snippets/product-specs.liquid)). A row appears
only when its spec has a value, and the whole section only when at least one spec has one.

| Product | Its specs | The product page shows |
| --- | --- | --- |
| **Trek Pack 45 L**: every spec | Weight 1.6 kg, Water-resistant, materials (210D ripstop nylon, aluminium frame, recycled mesh back panel), Packs size chart | "Specs": Weight 1.6 kg, Waterproof rating Water-resistant, Materials as a list, then the Packs size chart as a table. The weight stat band below the product, and "1.6 kg" on its card. |
| **Camp Slide**: some | Weight 300 g and materials (EVA foam footbed, rubber outsole), then the Boots size chart linked through the API (Part 3). No waterproof rating. | "Specs": Weight 300 g, Materials, the Boots chart. **No** waterproof rating row, not an empty one. |
| **Trail Map: Drakensberg North**: none | Nothing, until the warehouse weights (Part 4) give it 60 g | **No "Specs" heading, no box, no stat band**, and no weight line on its card. The page looks like any product page with a description. After Part 4 it shows one row: Weight 60 g. |

The first six products given values: Trek Pack 45 L, Camp Slide, Ridgeline Rain Jacket, Summit Down Jacket (both with
the Jackets chart, for the second twist), Amatola Hiking Boot, Basecamp Dome Tent. They were set with one `metafieldsSet` call
([first-six-products.json](graphql/variables/first-six-products.json)), not typed in the admin.

Seen: [Trek Pack 45 L](docs/evidence/13.3/02-trek-pack-every-spec.png), [Camp Slide](docs/evidence/13.3/03-camp-slide-some.png),
the Trail Map with [none](docs/evidence/13.3/04-trail-map-none-full-page.png) and then
[its 60 g](docs/evidence/13.3/09-trail-map-after-weights.png).

### 4. Which specs in Liquid, which through dynamic sources

| Where | How | Why |
| --- | --- | --- |
| The specs list and the size chart (product page) | **Liquid**, in a snippet | The rules are code: a row only when there is a value, no box when there are none, the weight in g or kg, the table built from the rows. A merchant moving these pieces could leave an empty row, so the layout is mine. |
| The weight on the card | **Liquid** | The card is a snippet rendered in loops. Snippets have no settings, so there is nothing to connect. |
| The weight stat (product template) | **Dynamic source**: the 13.2 stat block's `value` setting connected to `product.metafields.custom.weight.value` | It's a highlight the merchant should be able to move, relabel or remove in the theme editor without me. The value is never typed: each product page shows its own product's weight. |

Skeleton's product section takes no blocks, so the stat sits in a 13.2 **Trail-ready** section added to
`templates/product.json`, inside a group. Its heading is left empty, so a product with no weight shows no band at all:
an empty stat outputs nothing, an empty group outputs nothing, and the section hides when it has no heading and no
blocks (13.2's empty rules).

**Which setting types can connect to a weight:** a **text** setting (`text`). The theme editor offers a weight
metafield only to settings that can show it as text. A whole number or single line text can connect to a text setting
too, and multi-line text needs a rich text setting. The stat's `value` is a text setting, so it connects. The editor
shows the weight as Shopify formats it, and the stat's own rule then makes the unit small.

### 5. What each operation costs, and why requested and actual differ

Every operation spends points from one bucket. This store is on Plus, and its responses report a bucket of 20 000 that
refills at 1 000 a second; a standard plan refills at 100. `extensions.cost` gives two numbers. **Requested** is worked
out before the operation runs, from the most it could return. **Actual** is what it really returned, and the difference
goes back to the bucket.

| Operation | Requested | Actual | Why |
| --- | --- | --- | --- |
| `ProductsWithoutWeight`, page 1 | 12 | 12 | A full page: all 20 products came back. |
| `ProductsWithoutWeight`, page 2 | 12 | 7 | 20 were asked for, 10 were left. |
| `SetProductMetafields`, one product | 15 | 15 | A mutation returns one entry per input, so there is nothing to refund. |
| `SetProductMetafields`, 3 ratings | 23 | 23 | The same. Here each extra product added 4. |
| `SetProductMetafields`, 15 weights | 71 | 71 | The same, even when refused. Fifteen single calls would cost 225. |
| `CreateSizeChart` | 12 | 12 | 10 when refused: no entry came back. |
| `UpdateSizeChart` | 11 | 11 | 10 when refused. |
| `SizeChart` | 17 | 7 | It allows for 25 products pointing to the chart; 4 do. |
| `ProductMetafields` | 9 | 4 | It allows for 25 metafields; the product has 4. |
| `DeleteMetafields` | 10 | 10 | The mutation's starting cost. |
| `CreateSizeChartDefinition` | 15 | 15 | 10 when refused. |
| `CreateProductDefinition` | 13 | 13 | 10 when refused. |

### 6. Thirty weights in calls of at most 25

`metafieldsSet` takes 25 metafields at most, and each call saves all of them or none. Thirty weights are **two calls of
15**, split the way the warehouse table is: the left column (jackets, tents, footwear) in
[weights-1.json](graphql/variables/weights-1.json), the right column (packs and accessories) in
[weights-2.json](graphql/variables/weights-2.json). Neither is close to 25. A half-sized second call would make it
harder to see which products a refusal covered.

**When one value is wrong:** that whole call is refused. Its `userErrors` name the bad element by its place in
the list (`field`: `["metafields", "14", "value"]`, counted from 0; `elementIndex` came back `null`) and why, and **none** of its 15 values are saved, not even
the 14 correct ones. The other call is separate and isn't affected: if it succeeded, its 15 values stay. So I fix the one
value in that call's file and run **the same call** again. Nothing is half-done, and no product needs checking one at a
time. Here the wrong value is the Trail Map's −60 g (it weighs 60 g). The message was "Value must be a
non-negative number.", not the definition's "Value has a minimum of 1 g.", so Shopify's own rule for weights seems to have
answered first. The minimum is what refuses 0 g and 0.5 g (question 1).

### 7. How I know a write landed

A refused write still answers **HTTP 200**. So the status code proves nothing, and in each response I check:

1. there is **no top-level `errors`** (with `errors`, the operation didn't run at all);
2. `userErrors` is **an empty list**;
3. the returned `metafields` has **one entry per input**, each with `namespace: "custom"`, the right `key` and the value
   I sent (for `metaobjectCreate`: an `id`, the handle and status ACTIVE).

Then I **read it back** with a separate query: `ProductMetafields` with `namespace: "custom"` for a product,
`SizeChart` for the entry and which products point to it, and `ProductsWithoutWeight` across every page for the
weights. Last, the product page. Every write names `namespace: "custom"`. A write without one goes into the calling
app's own namespace, answers without an error, and the page never shows it (seen on purpose:
[Checks I've seen fail](#assignment-133)).

### 8. What Theme Check and GraphiQL can't tell me, and how I check it instead

| Not checked | How I check it |
| --- | --- |
| That a **metafield exists** on the store, or has the type the Liquid expects (`custom.weight` could be a number, or missing): Theme Check reads only the theme | The product pages in the preview, for the three products in question 3. **Seen for real:** Theme Check passed `templates/product.json` with the stat connected to `custom.weight` before the definition existed. **Shopify refused to upload it**: "Dynamic source 'product.metafields.custom.weight.value' does not exist." The template change was committed after the definitions existed. |
| **Empty states**: a product with no specs, or some | The Trail Map's page (no box), the Camp Slide's (no rating row), and the snippet without its checks, seen on purpose. |
| That the weight **reads naturally** | Looking at "420 g", "1.6 kg" and "9.5 kg" on real pages. |
| That a **draft** size chart disappears from the page | Making a throwaway entry a draft and loading a product that points to it. |
| GraphiQL checks the query **against the schema** as I type (field names, argument types), not **the store's rules**: a rating outside the choices, −60 g, more than 25 metafields | Only the run tells: the `userErrors` in the response, with HTTP 200 (checks seen fail). |
| GraphiQL can't tell that a write **with no namespace** lands somewhere I'm not looking | Reading every namespace with `ProductMetafields` (no `namespace` variable). |
| That a **write landed**, or that **all** products were read | Reading back after every write, and following `endCursor` until `hasNextPage` is false (question 7). |
| That **no real id** is committed | `tools/gql.py` keeps ids in `graphql/local/` (git-ignored); before each commit, `git grep -E "gid://shopify/[A-Za-z]+/[0-9]"` finds nothing. |

## Two APIs

The **Admin API** is the store owner's API: it reads and writes everything the admin can, including products in draft,
inventory, orders, customers and every metafield, and it is how this assignment writes metafields and metaobjects. It
takes an **Admin API access token** (`X-Shopify-Access-Token`), from an installed app (here Shopify's CLI app, with the
products, metaobjects and metaobject definitions scopes). That token can change the store, so it may only run on a **server or a trusted tool**,
never in a browser or a mobile app. The **Storefront API** sees what a shopper may see: published products, prices,
availability, collections, a cart and checkout, and only the metafields and metaobjects with Storefronts access. It
can't see inventory counts, costs, orders of other customers, or anything unpublished, and it can't change the
catalogue. It takes a **Storefront access token** (`X-Shopify-Storefront-Access-Token`), which is public by design and
may run **in the browser** (a private Storefront token is for servers). [mock.shop](https://mock.shop) is a demo
Storefront API that needs no token: [graphql/storefront-mockshop.graphql](graphql/storefront-mockshop.graphql) asks
it for three products. It answered with titles, prices in CAD and availability, and `null` for `custom.weight`,
because mock.shop's products expose no such metafield
([response](docs/evidence/13.3/storefront-mockshop.json); the evidence keeps `data` and `extensions.cost`, and drops
mock.shop's own advertising extension).

## The twists (Assignment 13.3)

**Twenty-five at a time.** Two calls of 15. The first [saved](docs/evidence/13.3/weights-1-saved.json). The second was
[refused as a whole](docs/evidence/13.3/weights-2-refused.json) because of the Trail Map's −60 g, and left 14 of its products with no weight (the fifteenth,
the Trek Pack, already had one): [page 1](docs/evidence/13.3/no-weight-after-refusal-page-1.json),
[page 2](docs/evidence/13.3/no-weight-after-refusal-page-2.json). With 60 g it [saved](docs/evidence/13.3/weights-2-saved.json), and no
product of the 30 has a null weight: [page 1](docs/evidence/13.3/no-weight-final-page-1.json), [page 2](docs/evidence/13.3/no-weight-final-page-2.json).

**Change it once.** [One call](docs/evidence/13.3/trek-pack-weight-change.json) took the Trek Pack from 1.6 kg to 1.5 kg. Every theme file had the same
checksum before and after, and no editor was opened. It was put back to the warehouse's 1.6 kg afterwards.

| | Specs | Stat | Card |
| --- | --- | --- | --- |
| Before | ![1.6 kg](docs/evidence/13.3/05-weight-before-1-specs.png) | ![1.6 kg](docs/evidence/13.3/05-weight-before-2-stat.png) | ![1.6 kg](docs/evidence/13.3/05-weight-before-3-card.png) |
| After | ![1.5 kg](docs/evidence/13.3/06-weight-after-1-specs.png) | ![1.5 kg](docs/evidence/13.3/06-weight-after-2-stat.png) | ![1.5 kg](docs/evidence/13.3/06-weight-after-3-card.png) |

[One edit](docs/evidence/13.3/jackets-edit.json) to the Jackets chart (size L's sleeve, 88 to 89 cm), made with `metaobjectUpdate`:

| | Ridgeline Rain Jacket | Summit Down Jacket |
| --- | --- | --- |
| Before | ![88](docs/evidence/13.3/07-jackets-before-ridgeline-rain-jacket.png) | ![88](docs/evidence/13.3/07-jackets-before-summit-down-jacket.png) |
| After | ![89](docs/evidence/13.3/08-jackets-after-ridgeline-rain-jacket.png) | ![89](docs/evidence/13.3/08-jackets-after-summit-down-jacket.png) |

## Running the Admin API operations (Assignment 13.3)

The operations run in the Shopify GraphiQL App. They were run here with Shopify CLI, against the same Admin API
(2026-10), after the store owner approved its access in the browser:

```bash
shopify store auth --store <your-store>.myshopify.com \
  --scopes read_products,write_products,read_metaobjects,write_metaobjects,read_metaobject_definitions,write_metaobject_definitions
# One operation per file, with its filled variables. Mutations also need --allow-mutations.
shopify store execute --store <your-store>.myshopify.com --version 2026-10 --json \
  --query-file graphql/local/op.graphql --variable-file graphql/local/variables/weights-1.json
```

[definitions.graphql](graphql/definitions.graphql) comes first, then [queries.graphql](graphql/queries.graphql). Real ids never enter the repo:

```bash
python tools/gql.py ids graphql/local/products-1.json graphql/local/products-2.json   # saved responses
python tools/gql.py fill                                  # graphql/local/variables/*.json, with the real ids
python tools/gql.py redact graphql/local/x.json docs/evidence/13.3/x.json             # before committing one
```

`graphql/` is in `.shopifyignore`: it isn't theme code and is never uploaded to a theme.

## The home page in the editor (Part 4)

- `assignment-13-2` is connected to a second theme, **trailhead-gear-theme/assignment-13-2** (#190906040553),
  **unpublished**; Horizon is still live and `main` is unchanged (still `95cb321`). Nothing is merged.
- In that theme's editor, Hello World was removed and both Trail-ready presets were added, then saved. Shopify
  committed it as `ffa1302` ("Update from Shopify for theme trailhead-gear-theme/assignment-13-2"), which changes
  only `templates/index.json`, and it was pulled into the branch (fast-forward).
- The connected theme's preview renders both sections from that template, with no Hello World left on the page.
  Its three stats match the saved values
  ([check output](docs/evidence/13.2/part4-check-home.txt)). The image block has no photo yet, so shoppers see
  nothing there, and the editor shows its "choose a photo" guidance (checked in the editor).

| Desktop, 1920px | Phone, 390px |
| --- | --- |
| ![Part 4, desktop](docs/evidence/13.2/01-part4-home-desktop.png) | ![Part 4, phone](docs/evidence/13.2/02-part4-home-phone.png) |

## The finished page

After Part 4, the brief was built on the same page in the connected theme's editor, keeping both sections:

- the heading changed to "Built for the Drakensberg";
- a gear pick showing the Trek Pack 45 L added below the stats;
- the buttons pointed at the Camping and Footwear collections;
- a photo set on the image block;
- the light section moved above the dark one, and the Footwear button hidden, not deleted.

Shopify committed each save (`3e72f07` to `7b50521`), each changing only `templates/index.json`, and they were
pulled into the branch.

Checked on the connected theme's preview (#190906040553), against the brief:

| Brief | On the page |
| --- | --- |
| Dark scheme, heading "Built for the Drakensberg", three stats in a row | Night camp; the `h2`; 1.6 kg / Pack weight, 20 000 mm / Waterproof rating, 2 years / Warranty, matching the saved values ([check](docs/evidence/13.2/part6-before-check-home.txt)) |
| A gear pick showing the Trek Pack 45 L, below the stats | The 13.1 card: R 2,199.00, R 2,599.00 struck through, **Only 3 left** and **Sale**, from `stock-badges.liquid` |
| A button to the Camping collection | "Shop Camping", `href="/collections/camping"` |
| Second section, light scheme: a photo, a paragraph, a button to Footwear | Trail light; the photo; the paragraph; the Footwear button saved with `"disabled": true` |
| Second section moved above the first, its button hidden | It is first. "Shop Footwear" isn't in the page's HTML at all. |

| Desktop, 1920px | Phone, 390px |
| --- | --- |
| ![Finished page, desktop](docs/evidence/13.2/03-final-desktop-before-unit.png) | ![Finished page, phone](docs/evidence/13.2/04-final-phone-before-unit.png) |

## Empty blocks

A test template ([empty-blocks-template.json](docs/evidence/13.2/empty-blocks-template.json)) holds one Trail-ready
section with every block empty: heading, text, image, button, gear pick, and a group with an empty stat. It was
rendered by `shopify theme dev` and was never in `templates/`.

- **As a shopper:** nothing. The section has no `<img>`, no `<a>`, no `<svg>`, no heading, no editor note and no
  empty band, so the page shows only the header and the footer
  ([HTML](docs/evidence/13.2/empty-blocks-shopper.txt), [desktop](docs/evidence/13.2/05-empty-blocks-shopper-desktop.png),
  [phone](docs/evidence/13.2/06-empty-blocks-shopper-phone.png)).
  This found a bug: an empty group still left a 128px empty band of section padding. It is fixed in
  `blocks/group.liquid`: for shoppers, a group whose blocks render nothing now outputs nothing.
- **In the editor:** the image block's "choose a photo" note was checked by hand in the connected theme's editor
  while its image was empty. **No editor screenshot of the empty blocks was taken**, so the other five notes are
  shown only by the code (`request.design_mode`), not by a screenshot.

  To take them without changing the saved home page: copy the test template to `templates/index.empty-blocks.json`
  (don't commit it), run `shopify theme dev`, and open the **development** theme's editor on
  `previewPath=/?view=empty-blocks`. That edits the development theme only, never the connected theme or
  `templates/index.json`.

## The unit twist (Part 6)

The owner asked for the unit smaller than the number on every stat. The change was written on its own branch,
`twist/stat-unit` (`de69982`). It was merged into `assignment-13-2` (`cc43d06`) only after the finished page above
had been saved and photographed. Between the two screenshots nobody opened the editor: the page changed because the
code changed.

| Before: the stats as saved | After: the same saved stats, with no editor change |
| --- | --- |
| ![stats before](docs/evidence/13.2/09-stats-before.png) | ![stats after](docs/evidence/13.2/10-stats-after.png) |

Whole pages: [before, desktop](docs/evidence/13.2/03-final-desktop-before-unit.png),
[after, desktop](docs/evidence/13.2/07-final-desktop-after-unit.png), [after, phone](docs/evidence/13.2/08-final-phone-after-unit.png).

- **No setting id renamed or removed.** `value` and `label` are read as before; `unit` is new and optional.
- **The saved page still looks right without the editor.** "1.6 kg" now renders as 1.6 with a smaller kg, read from
  the same saved value ([check after](docs/evidence/13.2/part6-after-check-home.txt)). Why this and not an opt-in:
  Editor decisions, question 7.
- **A new stat can use the smaller unit from the editor,** through the Unit field. A stat saved as value "5" and unit
  "kg" renders as 5 with a small kg ([render](docs/evidence/13.2/part6-new-stat-unit.txt)).
- **`templates/index.json` isn't in the change:** see [git show --stat](docs/evidence/13.2/part6-git-show-stat.txt) for
  the commit and for its merge. The template on the branch is byte for byte Shopify's last commit (`7b50521`).
- **The wrong way**, on a throwaway branch: [Checks I've seen fail](#assignment-132), last row.

## Partner test

**Not done.** No partner built the page, so there are **no partner logs**, no fix commit from a first log, and no
second run. The finished page above was built by the developer, who knows the code, so it doesn't show that someone
who has never seen the code could build it from the brief.

What is ready for the test when it runs:

- the handout the partner would get, with only the brief: [docs/partner-test/brief.md](docs/partner-test/brief.md);
- the observer's sheet, with the log table and the steps before and after: [docs/partner-test/observer.md](docs/partner-test/observer.md).

The sheet lists where I expect a partner to get stuck, written before any run. Those are guesses, not findings.

What this leaves unverified: that the labels, info lines, presets and the "stats only in a group" rule are clear to a
merchant (Editor decisions, questions 1, 2, 5 and 6), and question 8's "a person can build the brief".

## Checks I've seen fail

Each rule was broken on purpose, one at a time, and undone before the next. The full output is in
[docs/checks](docs/checks).

| Broken on purpose | What reported it |
| --- | --- |
| A translation key misspelt in the card (`products.category.tnet`) | `shopify theme check`: **TranslationKeyExists** (error) |
| The card pulled in with `include` from a new snippet | `shopify theme check`: **DeprecatedTag** (warning), "Use the 'render' tag instead of 'include'" |
| A variable assigned and never used | `shopify theme check`: **UnusedAssign** (warning) |
| The card rendered without its `product` | `shopify theme check`: **no offenses**. The VS Code Shopify Liquid extension: **MissingRenderSnippetArguments**. See question 8. |

### Assignment 13.2

Full output in [docs/checks/13.2](docs/checks/13.2).

| Broken on purpose | What reported it |
| --- | --- |
| The stats preset's button named `buton`, a block type that doesn't exist | `shopify theme check`: **ValidBlockTarget** (2 errors): "Theme block 'blocks/buton.liquid' does not exist", and it isn't in the section's `blocks` |
| The stat's `t:blocks.stat.value_info` key removed from `en.default.schema.json` | `shopify theme check`: **ValidSchemaTranslations** (error) |
| `blocks/stat.liquid` renamed to `stat-item.liquid` after the home page uses it (the page was saved in the editor by the developer, not a partner) | `shopify theme check`: **JSONMissingBlock** (3 errors), "Theme block 'blocks/stat.liquid' does not exist", one for each stat in `templates/index.json`; plus **ValidBlockTarget** (6 errors) for the stats in my own presets |
| A stat setting id renamed, `value` to `stat_value` (Part 6's wrong way), on a throwaway branch, with the template untouched | Renamed in the block only: Theme Check flagged **my presets** (**ValidSettingsKey**, 6 errors in `group.liquid` and `trail-ready.liquid`) and nothing in `templates/index.json`. Renamed in the presets too: **no offenses**. What caught it was **the page**, where all three saved stats show the default "1.6 kg" ([screenshot](docs/checks/13.2/4-renamed-setting-id-stats.png)), and **`tools/check_home.py`**, which failed on "20 000 mm" and "2 years" ([output](docs/checks/13.2/4-renamed-setting-id-check-home.txt)). Undone, and the throwaway branch deleted. Added to Editor decisions, question 8. |

### Assignment 13.3

Each rule is broken on purpose, one at a time, and undone before the next. Output goes in
[docs/checks/13.3](docs/checks/13.3).

| Broken on purpose | What reported it |
| --- | --- |
| A waterproof rating that isn't one of the choices (`Waterproof 15 000 mm`), in `metafieldsSet` | `userErrors`, **INVALID_VALUE**: "Value does not exist in provided choices", followed by the four choices ([response](docs/checks/13.3/1-rating-not-a-choice.json)). The CLI treated it as a success; it doesn't print the HTTP status. Read back: still Water-resistant. |
| A misspelt field (`productKind`) in a query | Top-level `errors`, **undefinedField**, and no data: "Field 'productKind' doesn't exist on type 'Product'" ([response](docs/checks/13.3/2-misspelt-field.json)). The API gave no suggestion. |
| A weight written with no `namespace` (so it needs `type`) | **Nothing**: [no error](docs/checks/13.3/3a-write-with-no-namespace.json), and the page still said 1.6 kg, not the 1.2 kg written. `ProductMetafields` with no namespace [found it](docs/checks/13.3/3b-found-in-another-namespace.json) in the calling app's own `app--` namespace. [Deleted](docs/checks/13.3/3c-deleted.json), and [gone](docs/checks/13.3/3d-after.json). Without `type` it was refused: "Type can't be blank". |
| The specs snippet without its empty checks (every check replaced by `if true`), on the Trail Map, which has no specs | **Nothing reports the empty box.** Theme Check found one warning, **UnusedAssign** for `has_specs`, which is only a side effect of the edit, and says nothing about what the shopper sees ([output](docs/checks/13.3/4-specs-without-empty-checks-theme-check.txt)). The page renders without an error. The shopper sees a "Specs" heading, the labels Weight, Waterproof rating and Materials with nothing beside them, and a "Size chart" heading over an empty table ([screenshot](docs/checks/13.3/4-specs-without-empty-checks.png), [HTML](docs/checks/13.3/4-specs-without-empty-checks.html)). Undone: with the checks back, the page has no specs section at all ([screenshot](docs/evidence/13.3/01-trail-map-no-specs.png)). |

## After merging: the connected theme

PR #1 was merged into `main` with a merge commit (`8029014`, parents `8310ade` and `d7b5621`). Shopify synced `main` to
the connected **trailhead-gear-theme/main** theme, which stays **unpublished**; Horizon is still the live theme. The connected
theme now shows the grid in the merchant's settings: `--color-background: #E8EFE5` and `--page-width: 110rem` (Wide). Its
page 1 cards are identical to the preview's. Details: [connected-theme-after-merge.txt](docs/evidence/connected-theme-after-merge.txt).

| Before the merge: Skeleton's list, already in the merchant's colours | After the merge: the Trailhead grid, in the merchant's colours and width |
| --- | --- |
| ![before](docs/evidence/12-connected-theme-before-merge-1920.png) | ![after](docs/evidence/13-connected-theme-after-merge-1920.png) |

The audit page and a phone, on the connected theme: [audit](docs/evidence/14-connected-theme-audit.png), [phone](docs/evidence/15-connected-theme-phone.png).

## Still open

| Requirement | Status |
| --- | --- |
| **Two real photos**, taken by the store owner, with alt text, on two products (Part 1) | **Incomplete.** No product has a photo yet, so all 30 cards show the placeholder. |
| A card **with** a photo: `srcset` from the question 5 `widths`, a `sizes` that follows the merchant's page width, eager for cards 1–4 and lazy after (Part 3) | **Not verified on the store.** The Liquid is written, and every card without a photo is checked to show the placeholder. But no `<img>` has been rendered yet, so the image attributes haven't been checked in real HTML. |
| A product page with a real photo (PR evidence) | **Missing**, for the same reason. |

To finish: add two photos with alt text (the Amatola Hiking Boot and the Basecamp Dome Tent are good choices: the first is
card 1 on `/collections/all` and in Footwear, the second is in Camping). Then rerun the storefront checks, which test every
`<img>` for `srcset`, `sizes`, `width`, `height` and eager/lazy, and add the screenshots.

### Assignment 13.2

| Requirement | Status |
| --- | --- |
| **Partner test** (Part 5): two runs by someone who has never seen the code, both logs, and the fix between them | **Not done.** No logs exist. See [Partner test](#partner-test). |
| **Three photos of my own** for the image blocks, with alt text | **One of three verified.** Three photos were uploaded to the store's files. **One** is on the page, in the light section's image block. It first rendered with `alt=""`. After alt text was added to the file in Shopify, it renders `alt="Green cricket field surrounded by trees under a blue sky."`, with `width`, `height` and `sizes`, and all seven `srcset` sizes load ([check](docs/evidence/13.2/homepage-photo-check.txt)). **The other two are not verified.** They aren't used on any page (the home page and all three pages of `/collections/all` have no other `<img>`), and the store's Files list needs an admin sign-in, so their alt text and rendering weren't checked. |
| The photo fits the brief's "a photo" beside text about an outdoor-gear shop | The photo on the page is of a cricket field. It fills the block, but it doesn't show trails or gear. |
| Each block empty **in the editor**, as a screenshot | **Missing.** Checked by hand for the image block only. Taking them needs the theme editor, which needs an admin sign-in; a way to take them without touching the home page is under [Empty blocks](#empty-blocks). |

### Assignment 13.3

The definitions, entries and values are on the store, and every operation has been run. These differ from the brief:

| Requirement | Status |
| --- | --- |
| Six products' values **by hand**, and the Jackets edit **in the admin** | **Done through the Admin API instead.** The data and the pages are the same. |
| The operations in the **GraphiQL App** | **Run with `shopify store execute` instead.** So the no-namespace write landed in the CLI app's namespace, not GraphiQL's, and GraphiQL's spelling suggestion and the HTTP status weren't seen. |

## After merging 13.2: the connected main theme

PR #3 was merged into `main` with a merge commit (`56cb967`, parents `95cb321` and `0dc5462`), so Shopify's editor
commits for the home page are in `main`'s history. `templates/index.json` on `main` is byte for byte Shopify's
`7b50521`, and `config/settings_data.json` keeps the merchant's `110rem` and `#E8EFE5`.

Shopify synced `main` to **trailhead-gear-theme/main** (#190893654249). It is still **unpublished**, as is
**trailhead-gear-theme/assignment-13-2**; Horizon is still live. On that theme's preview:

- The home page is the one built in the editor. The light section comes first, with the photo
  (`alt="Green cricket field surrounded by trees under a blue sky."`) and no Footwear button. The dark section has
  "Built for the Drakensberg", the gear pick (Only 3 left, Sale) and "Shop Camping" to `/collections/camping`.
- The stats show the unit smaller: 1.6 kg, 20 000 mm, 2 years, matching the saved values
  ([check](docs/evidence/13.2/post-merge-check-home.txt)).
- The merchant's settings apply: `--page-width: 110rem` and `--color-background: #E8EFE5`.
- 13.1 still works: `/collections/all` shows "Showing 1–12 of 30", and the audit page lists all 30 products.
- `shopify theme check` on `main`: no offenses.

| Desktop | Phone |
| --- | --- |
| ![main theme, desktop](docs/evidence/13.2/11-main-theme-home-desktop.png) | ![main theme, phone](docs/evidence/13.2/12-main-theme-home-phone.png) |

The partner test, two of the three photos and the editor screenshots of the empty blocks are still incomplete,
as recorded under [Still open](#still-open).

## Legacy

Trailhead Gear's last developer left this badge snippet and the collection page that used it. It is kept here for
reference only. It is **not** in the theme.

```liquid
{% comment %} snippets/badge.liquid, from the old theme {% endcomment %}
{% if current_variant.compare_at_price > current_variant.price %}
  {% assign badge_text = 'SALE!' %}
{% elsif product.available == false %}
  {% assign badge_text = 'Sold out' %}
{% elsif current_variant.inventory_quantity < 5 %}
  {% assign badge_text = 'Low stock' %}
{% endif %}
{% if badge_text %}<span class="badge">{{ badge_text }}</span>{% endif %}

{% comment %} In the old collection page: {% endcomment %}
{% for product in collection.products %}
  {% assign current_variant = product.selected_or_first_available_variant %}
  {% include 'badge' %}
  …
{% endfor %}
```

### What's wrong with it

| # | Problem | Product it gets wrong | What a shopper sees |
| --- | --- | --- | --- |
| 1 | **The badge leaks from one product to the next.** `badge_text` is assigned only when a condition is true and never cleared. `include` shares the collection page's variables, so the value lives on through the loop: a product with no badge of its own shows the last one. It only shows up after the first product with a badge, and the Sale case after the first product on sale. | On the store's `/collections/all` (alphabetical): after the **Camp Stove** (on sale), **Coastal Softshell**, **Daypack 25 L**, **Drakensberg Insulated Vest** and **Dry Bag Set**; after the **Family Cabin Tent**, **First Aid Kit**, **Fynbos Fleece** and **Gaiters** | **"SALE!"** on four products at full price, the Coastal Softshell included, whose compare-at price only *equals* its price. **"Low stock"** on a fleece with 7 of the size the card describes. Each is the previous product's badge. In all, 13 of the 30 cards show a badge that belongs to another product. |
| 2 | **Low stock on untracked stock.** For an untracked variant, `inventory_quantity` is the number sold (0 on a new store), so `< 5` is true. | **Ultralight Trail Tent** (made to order, not tracked); also Camp Slide and Sleeping Bag -5 C | **"Low stock"** on a tent that is made to order and can't run out. The shopper goes to a rival shop. |
| 3 | **Low stock on a back-ordered variant.** 0 left with `continue` is still `available`, and `0 < 5`. | **Family Cabin Tent** (0 left, still for sale) | **"Low stock"** when there are none and it ships later. It should say it ships on back-order. |
| 4 | **Sale hides everything else.** There's only one badge, and Sale is tested first, so a sale item never says it's nearly gone, and a back-ordered sale item never says it ships later. | **Basecamp Dome Tent** (2-person: 4 left), **Camp Stove** (2 left), **Trek Pack 45 L** (3 left); **Expedition Pack 65 L** (0 left, back-ordered) | **"SALE!"** only. No warning that there are 2 stoves left, and nothing to say the Expedition Pack won't ship for weeks. |
| 5 | **"Low stock" has no number, and the threshold and words are typed into the markup.** | **Bivvy Shelter** (the last one) | **"Low stock"**, not "Only 1 left": the shopper can't tell the last one from four. In English only, whatever the store's language. |
| 6 | **It mixes the product and the variant.** Sold out tests `product.available`, but sale and stock test `current_variant`. | **Summit Down Jacket** with size S selected on a product page (`?variant=`); also Otter Approach Shoe size 7 | `product.available` is true (M and L are in stock), so it skips Sold out and says **"Low stock"** (S has 0, and 0 < 5) about a size that can't be bought. |
| 7 | **It depends on names it was never given.** `include` silently relies on `product` and `current_variant` existing in the caller with exactly those names. | Any page that names its loop variable differently, such as "Also in this collection" | No badge at all, silently: the snippet reads variables that aren't there. |

These rows were worked out by running the old snippet's rules over `trailhead-gear-products.csv`, in the order the
store's `/collections/all` lists the products (alphabetical), read from the theme dev preview.

### What `include` allowed that `render` won't

`include` runs the snippet **inside the caller's scope**. It reads the caller's variables (`product`,
`current_variant`) without being given them, and its `assign` writes back into the caller (`badge_text`), so a
value survives into the next loop iteration. That is how problem 1 happens.

`render` gives the snippet its **own scope**. It sees only what it is passed, and nothing it assigns comes back
out. So the replacement must be **passed the variant explicitly**:
`{% render 'stock-badges', variant: product.selected_or_first_available_variant %}`. Every badge starts empty
for every product, because each render is a fresh scope. That is also why the badge snippet outputs the badges itself:
a rendered snippet can't hand a value back.
