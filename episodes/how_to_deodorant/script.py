"""Just Needy Instagram/Shorts: "How to Apply Deodorant" (vertical, ~24 s).

The owner's remake request (Dec 2026): the reference stick-figure "How to apply deodorant" Reel, retold in OUR look
(the "How to Answer a Phone Call" video: Just Needy in his blue hoodie, the lit room with the window, sofa, wooden
floor and the yellow TO DO note) and OUR voice (Fenrir), more energetic. Same flow and the same eight steps; the
mirror with the two watchers is dropped. Two small gags added inside the flow: the stick comes out way too far
("Not that much!") and he raises the same arm again ("The OTHER arm."). Callback: the TO DO note says
"SMELL OKAY", ticked at the end; the green stink lines and the fly of the opening are gone by then.
"""

TITLE = "How to Apply Deodorant"

LINES = [
    ("hook",  "How to apply deodorant."),
    ("one",   "Step one: take off the cap."),
    ("two",   "Step two: twist the bottom until some comes out."),
    ("much",  "Not that much!"),
    ("three", "Step three: raise one arm."),
    ("four",  "Step four: two or three swipes."),
    ("five",  "Step five: lower the arm."),
    ("six",   "Step six: raise the other arm."),
    ("other", "The OTHER arm."),
    ("seven", "Step seven: two or three swipes."),
    ("eight", "Step eight: put the cap back on."),
    ("end",   "Congratulations! You smell acceptable."),
]
TEXT = dict(LINES)
SCRIPT = " ".join(t for _, t in LINES)

# the small badge at the top (as in "How to Answer a Phone Call")
STEP = {"one": 1, "two": 2, "much": 2, "three": 3, "four": 4, "five": 5, "six": 6, "other": 6, "seven": 7, "eight": 8}
