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

## Checks I've seen fail

Each rule was broken on purpose, one at a time, and undone before the next. The full output is in
[docs/checks](docs/checks).

| Broken on purpose | What reported it |
| --- | --- |
| A translation key misspelt in the card (`products.category.tnet`) | `shopify theme check`: **TranslationKeyExists** (error) |
| The card pulled in with `include` from a new snippet | `shopify theme check`: **DeprecatedTag** (warning), "Use the 'render' tag instead of 'include'" |
| A variable assigned and never used | `shopify theme check`: **UnusedAssign** (warning) |
| The card rendered without its `product` | `shopify theme check`: **no offenses**. The VS Code Shopify Liquid extension: **MissingRenderSnippetArguments**. See question 8. |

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
