# Stage: flaw fixes

## USER
Flaws found:
1. Timeline (critical): today is Dec 1; the window is Dec 7-10 (roadmap.md:4). M2-M8 are all unchecked and M1 is unfinished. The "week 1 / week 2" targets no longer fit; roughly 6 days remain.
2. M0 concept approval still open (roadmap.md:9-15) and the spec itself calls it blocking (product-spec.md:26). Building before approval violates the project's own gate.
3. Category tab drift: FR-5b says tabs are Music, Games, Books, Movies, Shows, Custom (product-spec.md:75), but integrations.md maps Movies, TV, Games, Books, Music, Archive (integrations.md:21-28). "Shows" vs "TV" disagree, "Custom" has no provider mapping anywhere, and "Archive" is absent from the spec's tab list.
4. Stale roadmap wording: M2 says "Card amount control changes grid size" (roadmap.md:29), but design.md:43 moved width/height into the Options panel; M3 already reflects that.
5. FR overlap: FR-8c says allow "video, GIF, or file" as non-image manual media (product-spec.md:83), but GIF is already a supported image under FR-8a (line 81).
6. No git repo: .gitignore and commit rules exist, but the directory is not a git repo. No history, no backup, days before submission.

## AI
Verified all six flaws against the docs and confirmed the directory is not a git repository. Asked four questions: concept approval status, acceptable cuts, category tab set, and whether to initialize git.

## USER
- Concept approval: already approved.
- Cuts: all must be implemented. The time provided is enough to finish. Just tweak it.
- Category tabs: 6 provider tabs + Custom (Recommended).
- Git: Init + initial commit (Recommended).

## AI
Updated `docs/roadmap.md`: day-based targets (December 1 scaffold, December 2 grid, December 3 sidebar, December 4 drag/drop plus persistence, December 5 export, December 6 quality and freeze, submit December 7 to 10). Marked M0 done with the approval recorded December 1. Fixed the stale "card amount control" line to reference Options Width and Height. Reframed the deadline risk as reordering, not cutting.

Updated `docs/product-spec.md`: FR-2 now points at Options Width and Height. FR-5b standardized to Movies, TV, Games, Books, Music, Archive, Custom, with Custom documented as manual and imported items only. FR-8c corrected to "video or other non-image file", noting GIFs are images under FR-8a. Marked concept approval resolved in the client brief implications and removed the stale open question.

Updated `docs/integrations.md`: added Custom to the category mapping table as providerless, and tidied the manual entry note.

Updated `docs/design.md`: Add items panel tabs now match the standardized set, with the Custom note.

Initialized git, staged all files, and created the initial commit `tierlist: docs + rules + logs`.
