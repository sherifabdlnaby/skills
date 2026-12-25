# Data on screen

Covers: locale, numbers, money, unknown values, dates and times, date pickers, truncation, tables, checklist.

The data keeps its exact value; the screen gets the shortest true form for that place. Every value goes through the project's formatting helper, or through `Intl` when it has none. String
concatenation is never a formatter.

## Locale

- `DA1` **One locale per request**, decided once (the person's setting, then the account, then `Accept-Language`) and passed to every formatter. A bare `toLocaleString()` or `new Intl.NumberFormat()`
  formats with the server's locale on the first paint and the browser's after hydration, and the text flips ([`frontend.md`](frontend.md#hydration)).
- `DA2` **Keep the full tag** (`en-GB`, `de-CH`); the region changes the format.
- `DA3` **Build a formatter once** per locale and options, and reuse it. `toLocaleString(locale, options)` builds a new one on each call.

## Numbers

- `DA4` **Short where people glance, exact where people compare.** A tile, a badge, or an axis shows at most 3 significant digits (`notation: "compact"`): 1.2K, 48.2K, 1.2M, with the exact value one
  hover or one click away. A table cell shows the full value. Never hard-code "K" and "M"; the locale decides.
- `DA5` **No more precision than the data has.** A survey of 48 people is "23%", not "22.917%".
- `DA6` **A percent takes a ratio** (`style: "percent"`, 0.123 in), with one decimal at most. A change carries a sign on every value except zero (`signDisplay: "exceptZero"`), so never "-0%". A value
  under the display precision reads "<0.1%", not "0%".
- `DA7` **Plurals come from the i18n library or `Intl.PluralRules`**, never `count !== 1 ? "s" : ""` and never "file(s)". Zero gets its own message ("No files").
- `DA8` **Durations show their two largest units** ("2h 3m"). Byte sizes use one base and label it right: 1000 with kB and MB, or 1024 with KiB and MiB.

## Money

- `DA9` **The currency belongs to the amount**, never to the locale. A price in dollars stays in dollars for a German reader: "1.234,50 $".
- `DA10` **`Intl.NumberFormat` with `style: "currency"` and the currency code from the data.** It places the symbol and picks the decimals (JPY has none). Never `"$" + n.toFixed(2)`.
- `DA11` **Amounts are integers in minor units** in code; convert at the formatter.

## Unknown values

- `DA12` **Unknown is not zero.** `value ?? 0` before a formatter turns "we do not know" into "nothing". A real zero prints "0" or "$0.00". A percent of a zero total is unknown, and a value over 100%
  prints as it is while its bar stops at the end.
- `DA13` **In a table or a tile, an unknown value is "—"** in the muted color, with accessible text ("No value"). In a form or a detail view, use words ("Not set"). Never "null", "undefined", "NaN",
  "N/A", or a blank cell.
- `DA14` The glyph is a data mark, not prose: the **coding** skill's rule on dashes still holds for sentences, labels, and errors.
- `DA15` **Avatar initials are whole characters** (`Intl.Segmenter`), or an emoji and an accent break; with no letter, show the person icon.

## Dates and times

- `DA16` **A plain date is not an instant.** A due date or a birthday is a calendar day: store "2026-12-24" and never run time zone math on it. An instant (created at, expires at) is stored in UTC
  and shown in a zone.
- `DA17` **Never `new Date("2026-12-24")` for a plain date.** It parses as UTC midnight, which is Dec 23 in New York. Never take "today" from `toISOString()`. Build the date from its parts, or use
  `Temporal.PlainDate` or the project's date library.
- `DA18` **Date math runs on the calendar**: Jan 31 plus one month is the last day of February, and a day is not always 86,400,000 ms. Use the date library.
- `DA19` **The month is a word**: "Mar 4", not 03/04 (`month: "short"`, or `dateStyle: "medium"`). Show the year only when it is not the current one. Numeric dates are for machines and exports.
- `DA20` **A range goes through `formatRange`**, which writes the shared month and year once ("Dec 14 – 20, 2026"). Its separator is locale output: leave it as printed, and never join two formatted
  dates by hand.
- `DA21` **Relative time has limits and a source.** "Just now", minutes, hours, "yesterday", then the date after about a week (`Intl.RelativeTimeFormat` with `numeric: "auto"`). Every relative time is
  a `<time datetime="…">` with the exact value reachable.
- `DA22` **A time that other people read carries its zone** ("3:00 PM GMT+3"). The locale picks 12 or 24 hours.

## Date pickers

- `DA23` **From the primitive library**, with the field also accepting typed input.
- `DA24` **Every month is six weeks tall** (react-day-picker: `fixedWeeks`), so the popover never changes height; the week starts on the locale's first day.
- `DA25` **Range presets end today and are inclusive.** An API that wants an exclusive end gets it converted at the call, not in the UI.

## Truncation

- `DA26` **A number, an amount, a date, and an error are never cut.** They get the room, or a shorter true form.
- `DA27` **Prose, titles, and people's names cut at the end**, in CSS (`text-overflow: ellipsis`, `line-clamp`).
- `DA28` **File names, paths, emails, and IDs cut in the middle**, so the start and the end that people compare both stay: "q4-revenue…approved.csv", "inv_8f3a…c91e". Keep the extension whole.
- `DA29` **The full value stays reachable**: on hover and on focus, only when the text is in fact cut (`scrollWidth > clientWidth`), and always for screen readers and for copy. Never the native
  `title`.

## Tables

- `DA30` **The data never sets a width.** `table-layout: fixed` with a width per column; one column takes the slack. (why: columns sized by content shift when the data loads, sorts, and pages.)
- `DA31` **Number columns line up**: end-aligned (`text-align: end`), `font-variant-numeric: tabular-nums`, one count of decimals per column, the unit in the header.
- `DA32` **A sticky header is opaque**, sits above the rows, and sticks below the app bar, not at the same `top`.
- `DA33` **Sort is state, not DOM order.** Keep the key and the direction in state and in the URL, sort by value and not by label (`Intl.Collator` with `numeric: true` for text), and apply it to every
  new page of data. The header label is a `<button>` in the `<th>`, with `aria-sort` on the sorted column.
- `DA34` **With server data, the server sorts, filters, and selects.** "Select all" then says its scope in words: "Select all 2,000". The selection model is in [`keyboard.md`](keyboard.md#selection).
- `DA35` **A row click does not swallow its contents.** One handler opens the row and skips clicks on links, buttons, and inputs, and a click that ends a text selection. The main cell holds a real
  `<a>`, so a modified click opens a new tab.
- `DA36` **A row that opens says so at rest**: a chevron, or a main cell that looks like a link. A pointer cursor and a hover background are not enough.
- `DA37` **Row actions stay reachable**: visible on touch and on keyboard focus ([`accessibility.md`](accessibility.md#hover-and-targets)), with their column width reserved.
- `DA38` **States live inside the frame.** The header stays; loading, empty, and error are rows under it, and a refetch keeps the rows ([`states.md`](states.md#waiting)).
- `DA39` **A list that is one section of a page shows its first few items and "Show more"**; the full list has its own view.
- `DA40` **Paginate where people look things up or come back** (the URL holds the page); scroll without end only where people browse a stream. Never both.

## Checklist

- [ ] No bare `toLocaleString()`, `toFixed()`, or string concatenation formats a value on screen. (DA1)
- [ ] Each amount shows its own currency; an unknown value shows as unknown, not as zero. (DA9, DA12)
- [ ] A plain date shows the same day in every time zone (check with the system zone set west of UTC). (DA16)
- [ ] No numeric-only date on screen; a relative time has its exact value behind it. (DA19, DA21)
- [ ] Counts read right at 0, 1, and 2. (DA7)
- [ ] Number columns are end-aligned with equal-width digits; a truncated cell shows its full value on hover and focus. (DA31, DA29)
- [ ] A sort survives a refetch and a reload, and the header says its direction to a screen reader. (DA33)
- [ ] A click on a control inside a row, or a text selection, does not open the row. (DA35)
