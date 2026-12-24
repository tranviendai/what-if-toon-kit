"""The example film. Every moment hangs on a spoken word through T('line', 'word'),
so a new voice moves the pictures too."""
begin('dusk'); tint((1, 1, 1), 0)

# ── the place and the cast ──
cafe = use('cafe')
hide(part(cafe, 'cup_l'), 0); hide(part(cafe, 'cup_r'), 0)      # we bring our own cup
TOP = .615                                                      # height of the table
hero = use('hero', at=(-.70, .02, .02), turn=38, shadow=False)
robot = use('robot', at=(-2.6, 2.3, 0), turn=40)
SPOT = (.28, .20, TOP)                                          # the coffee is served here
cup = use('cup', at=SPOT, size=1.9, shadow=False)
mug, saucer = part(cup, 'mug'), part(cup, 'saucer')
plate = tube(r=.13, height=.012, color=WHITE, at=(-.22, -.17, TOP + .006), r2=.15, line=.004)
donut = use('donut', at=(-.22, -.17, TOP + .012), size=.42, shadow=False)

# ── moments ──
SERVE = T('a2', 'made') + .9                                    # the cup touches the table
GRAB = T('a4', 'it') + .05
DRINK = T('a4', 'DRANK')
DOWN = DRINK + 2.0                                              # the empty cup is back
STARE = T('a6', 'my')
GONE = T('a6', 'donut') + 1.15

# ── 1: "I ordered a coffee." ──
pose(hero, 0, 'sit'); face(hero, 0, 'neutral'); blink(hero, .35)
face(hero, T('a1', 'coffee'), 'happy'); squash(hero, T('a1', 'coffee'), .06); look(hero, .1, -14, 4); look(hero, T('a1', 'ordered') + .3, 8, 0)
sfx(T('a1', 'coffee'), 'sparkle', .35)

# ── 2: "A robot made it." ──
pose(robot, 0, 'hold_cup', 0); face(robot, 0, 'neutral')
walk(robot, T('a1', 'coffee') + .75, T('a2', 'made') + .25, (.28, .74, 0), carry=True); turn(robot, T('a2', 'made') + .25, T('a2', 'made') + .5, 0)
hold(mug, robot, 0, SERVE, at=(0, 0, -.07)); hide(saucer, 0); show(saucer, SERVE - .02)
pose(robot, SERVE, 'grab', .35); face(robot, SERVE, 'happy'); pose(robot, SERVE + .7, 'idle', .3)
look(hero, T('a2'), 42, 6); face(hero, SERVE + .1, 'happy'); sfx(SERVE, 'ding', .6); dust(SERVE, (SPOT[0], SPOT[1], TOP), .16, 7)

# ── 3: "It looked at it... too long." ──
look(robot, T('a3', 'looked'), -4, -20, .35); face(robot, T('a3', 'looked'), 'neutral')
look(hero, T('a3') + .1, 34, 4); face(hero, T('a3', 'too'), 'smirk'); face(hero, T('a3', 'long') + .5, 'neutral'); blink(hero, T('a3', 'too') + .2, T('a3', 'long') + .7)
blink(robot, T('a3', 'long') + .3)
gauge(T('a3', 'looked') + .3, T('a4') - .25, 1., label='AWKWARD')
for i in range(4): sfx(T('a3', 'looked') + .4 + i * .55, 'tick', .5)

# ── 4: "Then it DRANK it." ──
pose(robot, GRAB, 'grab', .22); hold(mug, robot, GRAB, DOWN, at=(0, 0, -.07)); face(robot, GRAB, 'smirk'); sfx(GRAB, 'swipe', .8)
pose(robot, DRINK, 'drink', .24); face(robot, DRINK, 'blink')
turn(mug, DRINK - .05, DRINK + .3, -48, axis=0); turn(mug, DOWN - .55, DOWN - .15, 0, axis=0)      # the cup really tips
for i in range(3):
    g = DRINK + .3 + i * .36; squash(robot, g, .07, .26); sfx(g, 'gulp', 1)
pose(robot, DOWN, 'grab', .45); sfx(DOWN, 'thud', .7); pose(robot, DOWN + .5, 'idle', .3)
face(hero, DRINK + .1, 'surprised', .05); pose(hero, DRINK + 1.25, 'sit_cheer', .2); squash(hero, DRINK + 1.25, .12)
shake(DRINK + .02, .05, .4); speed_lines(DRINK - .1, DRINK + 1.0, n=70, inner=.36); flash(DRINK, .14, power=.45); sfx(DRINK, 'riser', .4)
shockwave(DRINK + .04, (.27, .95, 1.09), 2.3, facing=True); shockwave(DRINK + .5, (.27, .95, 1.09), 2.3, rings=1, facing=True)      # behind the robot, turned to the camera
dust(DRINK + .04, (.27, .32, .84), .34, line=.02)

# ── 5: "It said: you're welcome." ──
face(robot, DOWN + .1, 'neutral'); look(robot, T('a5', 'said'), -42, -8, .3); talk(robot, [w for w in words('a5') if w[0].lower().startswith(('you', 'wel'))])
pose(hero, T('a5') + .1, 'sit', .4); face(hero, T('a5') + .1, 'sad'); look(hero, T('a5') + .35, 38, 6); blink(robot, T('a5', 'welcome') + .9)
sfx(T('a5', 'welcome') + .45, 'ding', .4)

# ── 6: "Then it looked at my donut." ──
face(hero, T('a6') - .1, 'neutral'); face(robot, T('a6'), 'neutral'); look(robot, STARE, -38, -30, .5); focus_ring(STARE + .1, T('a6', 'donut') + .55, donut, r=.17); sfx(STARE + .1, 'pop', .6)
look(hero, STARE + .1, 6, -14, .3); face(hero, T('a6', 'donut') + .3, 'surprised')
hide(donut, GONE); dust(GONE, (-.22, -.17, TOP + .04), .16, 8, '#FF9CC4'); debris(GONE, (-.22, -.17, TOP + .02), .10, 9, '#E2A860'); sfx(GONE, 'crunch', 1); sfx(GONE - .12, 'whoosh', .6)
look(robot, GONE + .15, 24, 14, .12); face(robot, GONE + .15, 'smirk'); squash(robot, GONE + .55, .06); sfx(GONE + .55, 'gulp', .9)
look(hero, GONE + .9, 0, 0, .35); face(hero, GONE + .9, 'neutral'); blink(hero, GONE + 1.25); sfx(GONE + .95, 'wahwah', .5)

# ── camera: go to whatever is being talked about ──
shot(0, T('a1', 'coffee') + .1, (.55, -2.9, 1.25), (-.35, 0, .92), (.35, -2.6, 1.2), (-.42, 0, .95), 40)
shot(T('a1', 'coffee') + .1, T('a2') - .1, (.1, -2.0, 1.15), (-.62, 0, 1.0), (.0, -1.75, 1.12), (-.62, 0, 1.03), 40)
shot(T('a2') - .1, SERVE - .35, (.9, -3.7, 1.5), (-.3, .6, .95), (.6, -3.2, 1.4), (-.05, .5, .95), 34, whip=True)
shot(SERVE - .35, T('a3') - .1, (.35, -2.2, 1.35), (.10, .3, .93), (.3, -1.95, 1.25), (.14, .3, .93), 36)
shot(T('a3') - .1, T('a3', 'too') - .1, (.1, -2.9, 1.2), (-.12, .3, .95), (.12, -2.5, 1.15), (-.05, .3, .95), 38)
shot(T('a3', 'too') - .1, T('a4') - .1, (.32, -1.5, 1.05), (.28, .5, 1.05), (.3, -.75, 1.12), (.28, .5, 1.12), 38)
shot(T('a4') - .1, DRINK - .08, (.2, -2.8, 1.2), (-.05, .3, .92), (.2, -2.3, 1.15), (.05, .3, .95), 38)
shot(DRINK - .08, DRINK + 1.05, (.75, -1.55, .92), (.26, .4, 1.10), (.62, -1.15, .95), (.26, .4, 1.13), 36)
shot(DRINK + 1.05, T('a5') - .1, (.35, -3.0, 1.2), (-.2, .2, .98), (.3, -2.7, 1.15), (-.2, .2, .98), 38, whip=True)
shot(T('a5') - .1, T('a5', 'welcome') + .55, (-.25, -1.15, 1.18), (.26, .6, 1.16), (-.2, -.85, 1.18), (.26, .6, 1.17), 36)
shot(T('a5', 'welcome') + .55, T('a6') - .1, (.35, -1.75, 1.1), (-.62, 0, 1.02), (.22, -1.5, 1.08), (-.64, 0, 1.04), 40)
shot(T('a6') - .1, STARE, (.3, -2.7, 1.25), (-.1, .25, .95), (.2, -2.3, 1.2), (-.05, .25, .92), 38)
shot(STARE, GONE - .15, (.10, -2.0, 1.32), (.0, .2, .93), (.02, -1.6, 1.22), (-.04, .15, .90), 36)
shot(GONE - .15, GONE + .85, (.1, -2.5, 1.2), (-.12, .2, .92), (.08, -2.3, 1.15), (-.12, .2, .92), 38)
shot(GONE + .85, EP['length'], (-.1, -2.1, 1.12), (-.42, 0, .95), (-.05, -1.75, 1.1), (-.40, .05, .97), 38)

for id, hot, color in (('a1', 'coffee', YELLOW), ('a2', 'robot', BLUE), ('a3', 'too long', RED), ('a4', 'drank', RED), ('a5', "you're welcome", BLUE), ('a6', 'donut', YELLOW)): captions(words(id), hot=hot, color=color)
