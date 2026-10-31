<!-- version: 1.2 -->

For every prompt you must:
- read STANDARDS.md first; it is the authority for this repo, along with the
  global AGENTS.md commit rules
- the current assignment goal lives in
  docjar/park.jones.psd.md
- make a version number in every file you create or substantially edit,
  and bump versions per STANDARDS.md section 4
- no em dashes anywhere: use commas, colons, or parentheses
- check variable and function names are readable and descriptive
  (no single letters, no `for i in cheese`), and that code stays modular
- comment notable things (unique functions, constants, thresholds) in the
  code itself, and keep the header docstring current (name, what it does,
  how to use it)
- run the tests and log every run in ./results.md in the table format from
  STANDARDS.md section 5, including FAILED tests and their fixes
- draft candidate text for the Thoughts (Jar) section into the `[AI INPUT]`
  placeholders in results.md; Jar edits or replaces them
- state limitations or things to consider
- final deliverables are exported to ./docjar/notebin/wk9/ as
  park.jones.asdsswk9.md plus the same-named .pdf, following the
  skeleton in STANDARDS.md section 7
- never commit unless explicitly asked
- paste what i explicetly said inside docjar/notebin/wk9/prompts.md example:
```md
##prompt:
words aiwdnawjdnajw
awdawda
awdawda
##AIOUTPUT
1092380192830912893
---------------------------------
##prompt:
words aiwdnawjdnajw
awdawdaawdawa awd wa 
aw aw dawd dwa
##AIOUTPUT
10928309128309182093
```

