"""Hand-authored rearward gait and braking poses for the right-facing mage."""

# Soles are expressed in body-local pixels. The supporting boot progresses
# right three pixels per frame as the actor travels left over the ground.
# The opposite foot lifts and reaches rearward to start its next contact.
_NEAR = [
    ((13,27),(9,31)), ((16,27),(12,31)), ((18,27),(15,31)),
    ((20,27),(18,31)), ((19,25),(15,28)), ((15,25),(11,28)),
]
_FAR = [
    ((19,27),(18,31)), ((18,25),(15,28)), ((14,25),(11,28)),
    ((12,27),(9,31)), ((15,27),(12,31)), ((17,27),(15,31)),
]

POSES = {
    "walk_backwards": [
        # The shoulders sit left of the hips as he retreats facing right.
        dict(head=(hx,hy),neck=(tx,hy+9),bend=3,
             farleg=_FAR[i],nearleg=_NEAR[i],free_arm=arm,
             staff_arm=((18,20),(24,23)))
        for i,(hx,hy,tx,arm) in enumerate([
            (4,7,12,((10,20),(12,22))),
            (5,8,13,((11,21),(12,23))),
            (5,7,13,((10,20),(9,22))),
            (4,7,12,((9,19),(8,21))),
            (4,8,12,((9,21),(10,23))),
            (4,7,12,((10,20),(11,22))),
        ])
    ],
    "stop": [
        dict(head=(11,9),neck=(18,18),bend=-2,
             nearleg=((21,27),(21,31)),farleg=((13,27),(10,31)),
             free_arm=((13,21),(11,22)),staff_arm=((22,21),(24,23))),
        dict(head=(10,7),neck=(17,16),bend=-1,
             nearleg=((18,27),(18,31)),farleg=((14,27),(12,31)),
             free_arm=((12,20),(11,22)),staff_arm=((21,20),(24,23))),
    ],
}

def apply_pose(action,i,params):
    if action in POSES:params.update(POSES[action][i])
    return params

# Backing up keeps the cloth close to the spine, behind the belt and boots.
# On braking from a forward walk, the front corner swings past the body.
CLOAK = {
    "walk_backwards": [
        ((8,21),(8,27),(14,27)), ((9,22),(9,28),(15,28)),
        ((9,21),(10,28),(15,27)), ((8,21),(9,27),(15,26)),
        ((8,22),(8,27),(14,27)), ((8,21),(7,26),(14,27)),
    ],
    "stop": [((13,22),(13,28),(27,24)), ((11,21),(8,28),(20,28))],
}

# Only the braking overshoot brings the cloth into the foreground.
_WRAP = {
    "stop": [
        ((12,24),(14,28),(21,28),(27,24)),
        ((9,24),(10,27),(16,29),(21,27)),
    ],
}

def draw_wrap(c,action,i):
    if action not in _WRAP:return
    (x,y),lower,mid,tip=_WRAP[action][i]
    # Upper and lower edges converge toward the loose, lifted point.
    upper=(mid[0]-1,mid[1]-3)
    c.poly("i",(x,y),upper,tip,(tip[0]-1,tip[1]+2),mid,lower)
    c.poly("s",(x+1,y+1),upper,(tip[0]-1,tip[1]+1),mid,(lower[0]+1,lower[1]-1))
    c.poly("p",(x+1,y+1),upper,(tip[0]-2,tip[1]+1),(mid[0]-1,mid[1]-1))
    c.ln("h",(upper[0]+1,upper[1]+1),(tip[0]-2,tip[1]+1))
    c.ln("g",(lower[0]+1,lower[1]-1),(mid[0],mid[1]-1),(tip[0]-1,tip[1]+1))
    c.dot("G",mid[0]+1,mid[1]-1)

wrap_hem=draw_wrap
