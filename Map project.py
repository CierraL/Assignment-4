import schemdraw
from schemdraw import flow

'''with schemdraw.Drawing() as d:
    flow.Start().label('START')
    flow.Arrow().down(d.unit/3)
    h = flow.Decision(w=5.5, h=4, S='YES').label('Hey, wait,\nthis flowchart\nis a trap!')
    flow.Line().down(d.unit/4)
    flow.Wire('c', k=3.5, arrow='->').to(h.E)

class CreateMap:
    def __init__(self, choiceone, choicetwo):
        self.choiceone = choiceone
        self.choicetwo = choicetwo
        self.enrolled = []
        self.waitlist = []'''

def createbranch():
    choiceone = input("Enter first choice:")
    choicetwo = input("Enter second choice:")
    branch = input("Enter branching event:")
    d1 = flow.Decision(w=5, h=3.9, E=choiceone, S=choicetwo).label(branch)
    flow.Arrow().length(d.unit/2)
    newevent = input("Does choice one lead to another branch? Y/N")
    if newevent == "Y":
        createbranch()
    else:
        event = input("Enter event: ")
        flow.Arrow().right(d.unit/2).at(d1.E)
        flow.Box(w=2, h=1).anchor('W').label(event)
    newevent2 = input("Does choice two lead to another branch? Y/N")
    if newevent2 == "Y":
        createbranch()
    else:
        event = input("Enter event: ")
        flow.Arrow().down(d.unit/2).at(d1.S)
        flow.Box(w=2, h=1).label(event)

with schemdraw.Drawing() as d:
    flow.Start().label('START')
    flow.Arrow().down(d.unit/3)
    createbranch()