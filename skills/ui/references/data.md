# Data on screen

Covers: locale, numbers, money, unknown values, dates and times, date pickers, truncation, tables, checklist.

The data keeps its exact value; the screen gets the shortest true form for that place. Every value goes through the project's formatting helper, or through `Intl` when it has none. String
concatenation is never a formatter.

## Locale

- **One locale per request**, decided once (the person's setting, then the account, then `Accept-Language`) and passed to every formatter. A bare `toLocaleString()` or `new Intl.NumberFormat()`
  formats with the server's locale on the first paint and the browser's after hydration, and the text flips ([`frontend.md`](frontend.md#hydration)).
- **Keep the full tag** (`en-GB`, `de-CH`); the region changes the format.
- **Build a formatter once** per locale and options, and reuse it. `toLocaleString(locale, options)` builds a new one on each call.

## Numbers

- **Short where people glance, exact where people compare.** A tile, a badge, or an axis shows at most 3 significant digits (`notation: "compact"`): 1.2K, 48.2K, 1.2M, with the exact value one
  hover or one click away. A table cell shows the full value. Never hard-code "K" and "M"; the locale decides.
- **No more precision than the data has.** A survey of 48 people is "23%", not "22.917%".
- **A percent takes a ratio** (`style: "percent"`, 0.123 in), with one decimal at most. A change carries a sign on every value except zero (`signDisplay: "exceptZero"`), so never "-0%". A value
  under the display precision reads "<0.1%", not "0%".
- **Plurals come from the i18n library or `Intl.PluralRules`**, never `count !== 1 ? "s" : ""` and never "file(s)". Zero gets its own message ("No files").
- **Durations show their two largest units** ("2h 3m"). Byte sizes use one base and label it right: 1000 with kB and MB, or 1024 with KiB and MiB.

## Money

- **The currency belongs to the amount**, never to the locale. A price in dollars stays in dollars for a German reader: "1.234,50 $".
- **`Intl.NumberFormat` with `style: "currency"` and the currency code from the data.** It places the symbol and picks the decimals (JPY has none). Never `"$" + n.toFixed(2)`.
- **Amounts are integers in minor units** in code; convert at the formatter.

## Unknown values

- **Unknown is not zero.** `value ?? 0` before a formatter turns "we do not know" into "nothing". A real zero prints "0" or "$0.00".
- **In a table or a tile, an unknown value is "—"** in the muted color, with accessible text ("No value"). In a form or a detail view, use words ("Not set"). Never "null", "undefined", "NaN",
  "N/A", or a blank cell.
- The glyph is a data mark, not prose: the **coding** skill's rule on dashes still holds for sentences, labels, and errors.

## Dates and times

- **A plain date is not an instant.** A due date or a birthday is a calendar day: store "2026-12-24" and never run time zone math on it. An instant (created at, expires at) is stored in UTC
  and shown in a zone.
- **Never `new Date("2026-12-24")` for a plain date.** It parses as UTC midnight, which is Dec 23 in New York. Never take "today" from `toISOString()`. Build the date from its parts, or use
  `Temporal.PlainDate` or the project's date library.
- **Date math runs on the calendar**: Jan 31 plus one month is the last day of February, and a day is not always 86,400,000 ms. Use the date library.
- **The month is a word**: "Mar 4", not 03/04 (`month: "short"`, or `dateStyle: "medium"`). Show the year only when it is not the current one. Numeric dates are for machines and exports.
- **A range goes through `formatRange`**, which writes the shared month and year once ("Dec 14 – 20, 2026"). Its separator is locale output: leave it as printed, and never join two formatted
  dates by hand.
- **Relative time has limits and a source.** "Just now", minutes, hours, "yesterday", then the date after about a week (`Intl.RelativeTimeFormat` with `numeric: "auto"`). Every relative time is a
  `<time datetime="…">` with the exact value reachable.
- **A time that other people read carries its zone** ("3:00 PM GMT+3"). The locale picks 12 or 24 hours.

## Date pickers

- **From the primitive library**, with the field also accepting typed input.
- **Every month is six weeks tall** (react-day-picker: `fixedWeeks`), so the popover never changes height; the week starts on the locale's first day.
- **Range presets end today and are inclusive.** An API that wants an exclusive end gets it converted at the call, not in the UI.

## Truncation

- **Prose, titles, and people's names cut at the end**, in CSS (`text-overflow: ellipsis`, `line-clamp`).
- **File names, paths, emails, and IDs cut in the middle**, so the start and the end that people compare both stay: "q4-revenue…approved.csv", "inv_8f3a…c91e". Keep the extension whole.
- **The full value stays reachable**: on hover and on focus, only when the text is in fact cut (`scrollWidth > clientWidth`), and always for screen readers and for copy. Never the native `title`.

## Tables

- **The data never sets a width.** `table-layout: fixed` with a width per column; one column takes the slack. (why: columns sized by content shift when the data loads, sorts, and pages.)
- **Number columns line up**: end-aligned (`text-align: end`), `font-variant-numeric: tabular-nums`, one count of decimals per column, the unit in the header.
- **A sticky header is opaque** and sits above the rows.
- **Sort is state, not DOM order.** Keep the key and the direction in state and in the URL, sort by value and not by label (`Intl.Collator` with `numeric: true` for text), and apply it to every
  new page of data. The header label is a `<button>` in the `<th>`, with `aria-sort` on the sorted column.
- **With server data, the server sorts, filters, and selects.** "Select all" then says its scope in words: "Select all 2,000". The selection model is in [`keyboard.md`](keyboard.md#selection).
- **A row click does not swallow its contents.** One handler opens the row and skips clicks on links, buttons, and inputs, and a click that ends a text selection. The main cell holds a real
  `<a>`, so a modified click opens a new tab.
- **A row that opens says so at rest**: a chevron, or a main cell that looks like a link. A pointer cursor and a hover background are not enough.
- **Row actions stay reachable**: visible on touch and on keyboard focus ([`accessibility.md`](accessibility.md#hover-and-targets)), with their column width reserved.
- **States live inside the frame.** The header stays; loading, empty, and error are rows under it, and a refetch keeps the rows ([`states.md`](states.md#waiting)).
- **A list that is one section of a page shows its first few items and "Show more"**; the full list has its own view.
- **Paginate where people look things up or come back** (the URL holds the page); scroll without end only where people browse a stream. Never both.

## Checklist

- [ ] No bare `toLocaleString()`, `toFixed()`, or string concatenation formats a value on screen.
- [ ] Each amount shows its own currency; an unknown value shows as unknown, not as zero.
- [ ] A plain date shows the same day in every time zone (check with the system zone set west of UTC).
- [ ] No numeric-only date on screen; a relative time has its exact value behind it.
- [ ] Counts read right at 0, 1, and 2.
- [ ] Number columns are end-aligned with equal-width digits; a truncated cell shows its full value on hover and focus.
- [ ] A sort survives a refetch and a reload, and the header says its direction to a screen reader.
- [ ] A click on a control inside a row, or a text selection, does not open the row.
