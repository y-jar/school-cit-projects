my thoughts
- over all goal, i want to use a flask interface
- needing account DEL, but i need to apply it to the current arch, adding delete_acc( acc_num) to AccountStore class as it is filebacked.
  - and it flagged that this would add a bogus GUI radio button and let a transaction call masquerade as a deletion.
- INTER: i want to adjsut the lookup to also have a del option so i can quickly try it out.
- after that i would add a new module that eexports balence will plan it in a prompt
- add an alias for nix to auto test for me(easy)
- now sense the web app is implimented with a simple interface
  - update account is missing, seems it should be implimented, i know it isnt in the details of assignment, but he did say something along the lines of bare minimum, didnt say maximum >:)
  - reloader leak is still persistant
  - lets theme it. probily utilise the gruvbox theme
  - account type is still cosmetic, not sure what to do with it yet.

noticeing:
- the model chose to duplicate TIMESTAMP_FORMAT rather than import it from bank_store, specifically to avoid a circular import.
- same style as wk6 section 6: no CSRF/auth on the web routes
