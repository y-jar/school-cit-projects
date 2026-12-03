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

Noticeing:
- the model chose to duplicate TIMESTAMP_FORMAT rather than import it from bank_store, specifically to avoid a circular import.
  - sent a prompt for it, it will visualise the output to verify. it identified a duplicated constant with no enforced single source, traced the import graph to find the one module both files could safely depend on, fixed it
- same style as wk6 section 6: no CSRF/auth on the web routes

Ai notes:
- I had a second AI audit the first AI’s plan(localmodel and a forgain model), then verified the implementation against both
- models i used: Deepseek V4 pro & flash. flash was for plan reviewing. Pro was making the plan and building logic. I used a qwen model locally for the side adjustments and a theme. 
- overall it was nice, but again a issue i found with all this, is even if i review all the code, i find it way harder to review all the code in a quick enough way compared to the model. It also makes inconsistancies like the timespamp thing. So i am for the agentic coding, im just not full solidified on the longevity of it, as i and others overtime will loose what is actually there.. rn i am kinda getting it, it is hard to catch up with these models. 
- the logic building is quick and complex, which is nice, tech is growing alot.

test required from teacher:
- Searching “Reyes” (last name only, not full name) returns both matching accounts ranked together rather than stopping at the first hit proving the search returns every match, not just the best one. overall seems pretty clean.

What i'd do diffrently:
- be better at catching pre in test and looking at before code before hand with constants like timestamp, or functions.
-
