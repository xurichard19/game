"""The twelve bays of St Orra, in pairs from the stair to the shrine.
Each gesture gives the wrist position, direction down the fingers, and
palm orientation. X is outward on each side. All dimensions are metres.
"""
from mathutils import Vector as V, Matrix
from Footsteps import angles, hinge, SIDES

PRAYER = ((.043,-.381,1.695),(-.046,-.095,1),(-1,0,0))
HEART = ((.112,-.293,1.733),(-.89,.05,.48),(0,1,0))
REST = ((.321,-.153,1.285),(.02,-.14,-1),(-1,.24,0))
FOLD = ((.116,-.298,1.494),(-.98,.19,-.20),(0,1,0))
CRADLE = ((.171,-.389,1.421),(-.84,-.53,.22),(0,-.17,1))
GIFT = ((.248,-.475,1.553),(-.31,-.93,.04),(-.24,0,1))
LOW = ((.296,-.266,1.323),(-.41,-.36,-.86),(-.58,.72,.06))
BOW = ((.070,-.388,1.43),(-.13,-.55,-.81),(-1,.24,0))
VEIL = ((.161,-.298,1.867),(-.45,.43,.86),(-.53,.84,0))
BLESS = ((.321,-.342,1.716),(-.21,-.23,.95),(-.51,-.9,0))
OPEN = ((.434,-.371,1.452),(.51,-.7,-.47),(-.23,-.63,1))
CROSS = ((.032,-.297,1.69),(-.82,.21,.55),(0,1,0))
OVER = ((.025,-.384,1.696),(-.87,.46,.52),(0,1,0))

# Right and left hands, head inclination, lateral tilt, gaze, torso bow,
# wing fold and elbow flaring. No pursuing sculpt is used at the landing.
BAYS = [
    ('Prayer', PRAYER, PRAYER, 12, -2, 0, 2, -5, .62),
    ('Vow', HEART, REST, 4, 4, -10, 0, 4, .46),
    ('Penitence', BOW, BOW, 19, 1, 4, 5, -7, .42),
    ('Offering', GIFT, GIFT, 1, -4, 8, 0, 7, .38),
    ('Repose', REST, LOW, 6, -7, -15, 0, -3, .34),
    ('Mercy', FOLD, HEART, 10, 8, 9, 2, 2, .67),
    ('Vigil', CRADLE, CRADLE, 14, 2, -5, 3, 6, .55),
    ('Benediction', BLESS, FOLD, -4, -3, 11, 0, -4, .55),
    ('Consolation', VEIL, LOW, 9, -7, -12, 3, 5, .67),
    ('Welcome', OPEN, OPEN, -5, 3, -6, 0, 8, .4),
    ('Silence', REST, FOLD, 5, 5, 16, 1, -5, .34),
    ('Absolution', CROSS, OVER, 7, -4, -1, 2, 1, .74),
]

def frame(axis,normal):
    y=axis.normalized()
    x=y.cross(normal).normalized()
    return Matrix((x,y,x.cross(y))).transposed().to_quaternion()

def carving(actor,index,local):
    _,right,left,nod,tilt,gaze,bow,fold,flaring=BAYS[(index-1)%len(BAYS)]
    awake=index>len(BAYS)
    if awake:
        nod,tilt,gaze,bow= -1.,tilt*.35,-gaze*.34,bow+1.7
    chest=local['Chest']=angles(bow,0,-gaze*.27)
    local['Head']=angles(nod,tilt,gaze)
    for s,end in SIDES:
        wrist,fingers,palm=right if s<0 else left
        def mirror(v):
            return V((s*v[0],v[1],v[2]))
        upper,lower=actor.offset['Elbow'+end],actor.offset['Hand'+end]
        arm,fore=hinge(upper,lower,mirror(wrist)-actor.joints['Arm'+end],V((s*flaring,.28,-1.)))
        local['Arm'+end]=arm
        local['Elbow'+end]=arm.inverted()@fore
        rest=frame(mirror((.68,-.465,-.58)),mirror((-.06,-.53,.96)))
        goal=frame(mirror(fingers),mirror(palm))
        local['Hand'+end]=fore.inverted()@goal@rest.inverted()
        local['Drape'+end]=(chest@fore).inverted()
        local['Wing'+end]=angles(-bow*.6,s*fold*.72,s*fold*.54)

