Take your "orderly" bank code and using the following prompt,
feed it to your favorite AI:


How would you re-write this code with the idea of improving
    test-ability?  Give details on the differences between the
    input code and the output, more testable, code.


Note the differences between what you gave the AI (which was
    AI generated) and what the AI gave you back.  Hopefully you
    see the importance of specifying test-ability in your prompts from now on.


The AI will probably offer to help you write a pytest file
    for the modified code.  Say yes.  Or, you could add this to
    the original prompt.


At this point your should have:
    The modified banking py file
    The pytest file

--------------------------------------------------------------

Assignment:  Take your "orderly" banking app .py file and feed
    it back to your AI, using a prompt that requests the script be
    optimized for testing, etc. like I did in the video above.  The
    trick is in writing a good prompt.  That's the main point to this
    assignment (plus getting a better idea of good program design).
    Take your results and actually run the pytest process, like I did in the video.


Note I forgot to ask for the pytest file to include edge
    cases (if you are new to this concept, ask your AI to
    indicate those tests for your information).


You should probably also specify input limits - is somebody
    really going to deposit $10,000?  BTW, a $10,000 dollar
    transaction triggers a reporting process.  Think about
    reasonable input limits and add those to the prompt that
    produces the test-optimized script so that logic is included
    and can be tested.


You need to record all these steps.  I recommend putting
    it all in CherryTree so you can keep all your work together
    for future reference.  In particular, record the prompt
    (or prompts, if you make further refinements), record the
    test-optimized version of the script, and record the results
    (complete) of the tests.


Further note:  The real point of this exercise is not to
    produce a banking app.  The point is to learn about using
    AI in general, testing in general, pytest in particular,
    using PyCharm (hopefully), etc.  Don't lose site of the
    fact you need to learn at every step.  And record everything
    so you can refer back to it, and reflect on what happened.


After doing the above and recording it all, upload that
    into BlackBoard.  If using CherryTree, you can export a
    node structure as a pdf.  Put your name and some
    indication of the assignment in the filename.
