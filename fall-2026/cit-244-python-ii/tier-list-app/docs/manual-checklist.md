# Manual test checklist

Run this by hand before calling a milestone done. Automated coverage lives in
`tests/`; these are the checks a machine cannot judge. Screenshots taken
during these checks go in `images-from-tests/`, named for their stage.

## Launch

- `./run.sh` opens the app with the charcoal and amber theme.
- The window opens on a fresh 4 by 5 grid of `+` placeholders.
- No credentials, logins, or setup are required.

## Grid

- Single click a filled card expands it; the description shows; only one card
  is expanded at a time; clicking again collapses it.
- Double click a filled card opens the editor; title, year, and description
  prefill; saving applies them; blank year is rejected with a message.
- The delete widget (hover, top-right) clears a card back to `+`.
- Width, height, gap, background color, show titles, and show numbers in the
  Options panel all update the preview immediately.
- Tab cycles cards in row order; Enter or Space toggles the focused card;
  Delete clears it. The focused card shows an amber border.

## Search and import

- Each category tab (Movies, TV, Games, Books, Music, Archive) returns
  results with thumbnails, with zero credentials.
- A nonsense query shows the no-results state and a prominent Import image
  button.
- Import image accepts a PNG, JPG, WebP, or GIF and shows it in the Custom
  tab; an unsupported or unreadable file shows a message and changes nothing.

## Drag, drop, and carry

- Drag a result onto an empty card: it places and clears the carry.
- Drag a result onto a filled card: it swaps; the displaced card's full
  content, notes included, appears in the carry strip and can be re-dragged.
- Drag a filled card onto an empty card: it moves, and the source clears.
- Drag a filled card onto a filled card: they swap, notes intact.
- Drop outside any card keeps the carry; a card drag outside stays put.
- Esc cancels the carry.

## Settings and project

- Settings: output directory and filename template persist across restart;
  the token buttons and live preview work; the font sample updates.
- Project New, Save, and Open round-trip cards, notes, overrides, options,
  and manual imports.

## Export

- HTML, PDF, and PNG all export to the configured directory using the
  template; repeated exports collide to `_1`, `_2`, and so on.
- HTML opens `index.html` in the browser; PDF and PNG open the file manager.
- HTML index shows the grid, a statistics section, and an all-cards table
  with descriptions; card pages show title, year, source, description, and a
  working image.
- **Offline check**: with networking off, open the exported `index.html` and
  every card page from a local folder. Every image, link, and script resolves;
  particles run and pause under reduced motion; the attribution footer shows.
- PDF renders the grid page plus listing pages with wrapped descriptions.
- PNG renders the grid with a statistics line.
- The presentation font applies to all three; a missing font falls back with
  a notice.
