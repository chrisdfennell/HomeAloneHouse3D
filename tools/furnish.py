"""Where everything stands. Writes data/props.json and the lamps that belong to furniture into data/lamps.json.
  python tools/furnish.py ../ChristmasHouse-props        then python tools/pack.py ../ChristmasHouse-props
Game coordinates: x to the right, z toward the street, y up. rot 0 looks at the street, 90 to the right, 180 to the back, -90 to the left."""
import json, math, os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PACK = {p['file'].removesuffix('.glb'): p for p in json.load(open(os.path.join(sys.argv[1], 'catalog.json'), encoding='utf-8'))['props']}
ROOMS = {}
for r in json.load(open(os.path.join(ROOT, 'data', 'rooms.json')))['rooms']:
    ROOMS[r['name']] = r['box']                 # the hall's second box is the whole hall
F1, A, B, G = 3.06, 6.11, -2.55, -.53
props, lamps, room, base = [], [], '', 0.

# lumens, kelvin, reach and shadow of the lamps that come with a piece
LIGHT = dict(lamp_red=(230, 2600, 4, True), lamp_green=(230, 2600, 4, True), lamp_brass=(190, 2500, 4, True), lamp_gold_red=(170, 2350, 4, True), banker_lamp=(170, 2700, 3, True),
             floor_lamp=(420, 2650, 5.5, True), sconce_green=(70, 2500, 3.5, False), china_cabinet=(14, 0, 2.6, False), terrarium=(40, 2900, 1.5, False), attic_stove=(60, 1800, 2.5, False), centerpiece=(35, 1900, 2, False))


def size(n):
    p = PACK.get(n.removeprefix('kit_')) if n[:3] in ('ph_', 'kit') else None
    return p and p['size_m']


def in_room(name, floor):
    global room, base
    room, base = name, floor


def p(name, x, z, rot=0, y=0, id=None, col=None, s=1, over=False, rx=0):
    """x, z on the floor, y above it. over: may touch its neighbours (a chair under a table)."""
    if name in PACK:
        name = name if name[:3] == 'ph_' else 'kit_' + name
    sz = size(name)
    if col is None:
        col = 'none' if y > 0 or not sz and name in SOFT or (sz and sz['height'] < .12) else 'box'
    e = dict(name=name, pos=[round(x, 3), round(base + y, 3), round(z, 3)], rot=rot, col=col)
    if s != 1:
        e['s'] = s                          # a number, or [width, height, depth]
    k = s if isinstance(s, tuple) else (s,) * 3
    s = k[1]
    if id:
        e['id'] = id
    if rx:
        e['rx'] = rx
    props.append(e)
    if sz and y == 0 and sz['height'] > .12 and not over:
        FOOT.append((room, name, x, z, rot, sz['width'] * k[0], sz['depth'] * k[2]))
    q = PACK.get(name.removeprefix('kit_'), {})
    if name.removeprefix('kit_') in LIGHT and 'light_origin' in q:
        lm, k, reach, shadow = LIGHT[name.removeprefix('kit_')]
        a, (ox, oy, oz) = math.radians(rot), q['light_origin']
        l = dict(name=f'{room}_{name[4:]}_{len(lamps)}', pos=[round(x + s * (ox * math.cos(a) + oz * math.sin(a)), 3), round(base + y + oy * s, 3), round(z + s * (oz * math.cos(a) - ox * math.sin(a)), 3)],
                 lm=lm, k=k, size=.10, range=reach, shadow=shadow, floor={0.: 0, F1: 1, A: 2, B: -1, G: 9}[base], spec=0, prop=True)
        if not k:
            l['k'], l['color'] = 6500, q['light_color']
        lamps.append(l)


FOOT = []
SOFT = ('mail tickets school colorpencils slippers sneakers backpack dishes sweater_floor sweater_green_floor jeans_floor shirt_chair coat_heap towel_floor towels_hung curtain_bath quilt_four quilt_dark quilt_bunk quilt_bunk_green fridge_front '
        'poster_space poster_mountains poster_moon poster_dinosaur poster_rainbow poster_night child_house child_family child_spider child_snowman').split()


OWN = dict(vanity=.56, kit_own_sink=.629)                        # depth of the house's own pieces that stand at a wall; paper has none


def wall(side, name, at, y=0, off=0., rot=0, **k):
    """With its back to a wall of the room: N back, S street, W left, E right. at = the other coordinate."""
    x0, x1, _, _, z0, z1 = ROOMS[room]
    sz = size(name if name[:3] == 'ph_' else 'kit_' + name) if name[:3] == 'ph_' or name in PACK else dict(depth=OWN.get(name, 0))
    d = sz['depth'] / 2 * k.get('s', 1) + .006 + off
    x, z, r = dict(N=(at, z0 + d, 0), S=(at, z1 - d, 180), W=(x0 + d, at, 90), E=(x1 - d, at, -90))[side]
    p(name, x, z, r + rot, y, **k)


# ---------------------------------------------------------------- first floor
in_room('hall', 0.)
p('rug_hall', 0, -2.6, col='none')
p('kit_half_round_table', 1.505, -4.95, -90)
p('telephone', 1.5, -4.72, -90, .785, id='phone')
p('kit_oval_mirror', 1.708, -4.95, -90, 1.22)
for z in (-4.33, -5.57):
    p('kit_sconce_ivory', 1.65, z, -90, 1.42)
for z in (-3.92, -5.92):
    p('kit_hall_chair', 1.44, z, -90)
for s in (-1, 1):
    p('ph_side_table_tall_01', s * 1.36, -1.72)
    p('kit_flowers_white', s * 1.36, -1.72, s * 54.4, .75)
p('ph_potted_plant_02', 1.27, -8.12, 30)
p('toy_cars', -.35, -2.95, 70)
p('ph_vintage_suitcase_1', 1.42, -6.62, -84)
p('ph_vintage_suitcase_2', 1.10, -7.24, -64)

p('door_knob_hot', -.428, -.10, 0, .962, id='knob')
p('wreath', 0, -.095, 0, 1.28, id='wreath', s=.58)
for s in (-1, 1):
    p('paint_can_rope', s * 1.40, -8.35, s * 20, 4.20)
in_room('living', 0.)
TREE = (-5.40, -7.20)
p('christmas_tree', *TREE, 40, s=1.16, col='post', over=True)
p('toy_train', *TREE, id='train', col='none')
for n, x, z, r, y in ((1, -6.12, -5.92, 15, 0), (6, -6.1, -5.95, -20, .26), (2, -5.66, -5.86, -10, 0), (3, -5.10, -5.98, 24, 0), (4, -5.12, -6.0, 50, .15), (5, -5.52, -5.42, 35, 0)):
    p(f'present_{n}', x, z, r, y, over=True)
p('rug_red', -3.95, -5.95, 90, s=1.05)
p('ph_sofa_02_green', -3.95, -4.95, 180)
p('ph_throw_pillows_01_1_red', -4.52, -5.0, 165, .40)
p('ph_throw_pillows_01_2_green', -3.40, -5.0, 195, .40)
p('sofa_table', -3.95, -4.31)
p('lamp_red', -4.72, -4.31, 0, .76)
p('lamp_red', -3.18, -4.31, 0, .76)
for i, x in enumerate((-4.32, -3.95, -3.58)):
    p(f'nutcracker_{i + 1}', x, -4.31, (12, 0, -14)[i], .76)
p('ph_coffeetable_01_mahogany', -3.9, -6.12)
p('cookies', -3.72, -6.1, 0, .52, col='none')
p('flowers_red', -4.32, -6.12, 8, .52, s=.7)
p('ph_armchair_01_flowers', -2.52, -7.02, -65)
p('ph_ottoman_01_flowers', -3.26, -6.96, -65, s=.9)
wall('E', 'ph_vintage_cabinet_01', -5.62, s=.94)
wall('W', 'ph_side_table_01', -4.35)
p('lamp_red', -6.14, -4.35, 90, .55)
wall('W', 'landscape_gold_1', -4.75, 1.42)
p('ph_side_table_tall_01', -2.78, -4.80)
p('music_box', -2.78, -4.80, 180, .76, id='music')
p('grand_piano', -5.50, -1.22, 90, id='piano')
p('piano_bench', -4.36, -1.22, 90)
p('wing_chair', -2.50, -1.02, -145)
p('ph_side_table_tall_01', -3.30, -.62)
p('lamp_gold_red', -3.30, -.62, 180, .76)
p('floor_lamp', -2.22, -8.22)
p('landscape_gold_3', -4.21, -8.565, 0, 1.50)
p('ph_mantel_clock_01', -4.21, -8.47, 0, 1.215)
for s in (-1, 1):
    p('ph_brass_candleholders_3', -4.21 + s * .80, -8.47, 0, 1.215)
    p(f'photo_frame_{3 if s < 0 else 1}' if False else ('ph_standing_picture_frame_01' if s < 0 else 'ph_standing_picture_frame_02'), -4.21 + s * .47, -8.47, s * -12, 1.215)
for i in range(7):
    p(f'stocking_{i + 1}', -4.21 + (i - 3) * .262, -8.312, (0, 3, -2, 0, 2, -3, 1)[i], .665, s=.80)
p('glass_ornaments', -2.95, -8.22, 4)
p('flowers_red', -6.12, -8.34, 0, 0, s=1.2)

in_room('den', 0.)
wall('N', 'den_shelves', -8.38)
p('television_set', -8.38, -7.60, 0, .80 - .47 * .735, id='tv', col='none', s=.735)
p('board_games', -9.52, -7.50, 14, .80)
p('ph_vintage_video_camera', -7.20, -7.48, -20, .80)
p('rug_second', -8.38, -5.75, 90, s=1.15)
p('armchair', -8.38, -4.45, 180)
p('ph_side_table_tall_01', -7.68, -4.50)
p('ice_cream', -7.68, -4.52, 30, .76)
wall('W', 'ph_sofa_02_oxblood', -3.75, off=.20)
p('ph_throw_pillows_01_1_green', -9.70, -3.20, 80, .40)
wall('W', 'ph_side_table_01', -5.35, off=.15)
p('lamp_green', -9.76, -5.35, 90, .55)
p('desk_den', -8.35, -1.55)
p('ph_dining_chair_02', -8.35, -2.12, 12, over=True)
p('banker_lamp', -8.75, -1.42, 180, .78)
p('ph_binder_notebook_1', -8.38, -1.62, 170, .78)
p('ph_magnifying_glass_01', -8.02, -1.45, 60, .78) if False else None
wall('E', 'landscape_gold_2', -4.75, 1.45)
wall('E', 'landscape_gold_1', -5.95, 1.40)
wall('W', 'photo_frame_1', -6.10, 1.50)
p('ph_potted_plant_01', -9.68, -1.62, 90, s=.75)
p('remote', -7.60, -4.36, 10, .76)

in_room('dining', 0.)
p('rug_red', 4.14, -3.60, s=1.2)
p('dining_table_long', 4.14, -3.60)
for i, x in enumerate((3.32, 4.14, 4.96)):
    p('kit_hall_chair', x, -2.92, 180 + (4, 0, -5)[i], over=True)
    p('kit_hall_chair', x, -4.28, (0, -3, 4)[i], over=True)
p('kit_hall_chair', 2.62, -3.60, 90, over=True)
p('kit_hall_chair', 5.66, -3.60, -90, over=True)
p('centerpiece', 4.14, -3.60, 0, .76)
for x in (3.42, 4.86):
    p('ph_brass_candleholders_2', x, -3.60, 0, .76)
wall('N', 'china_cabinet', 4.18)
wall('E', 'sideboard', -4.68)
for z in (-5.32, -4.04):
    p('lamp_red', 6.16, z, -90, .95)
p('flowers_red', 6.14, -4.68, 0, .95)
wall('E', 'ph_fancy_picture_frame_02', -4.68, 1.52)
wall('S', 'ph_vintage_grandfather_clock_01', 4.19, id='clock')
p('ph_potted_plant_02', 2.28, -.66, 20)
p('flowers_red', 6.05, -.62, 0, 0, s=1.3)
wall('W', 'landscape_gold_2', -4.75, 1.42)
p('feathers', 2.35, -5.0, 30, over=True, col='none')
p('fan_old', 2.15, -5.55, 35)

in_room('sunroom', 0.)
p('rug_second', 8.55, -3.75, 90)
wall('E', 'ph_sofa_03', -3.55, off=.20)
p('ph_coffee_table_round_01_walnut', 8.25, -3.65)
p('ph_chess_set', 8.25, -3.65, 25, .49)
p('ph_rockingchair_01', 7.05, -5.85, 75)
p('ph_mid_century_lounge_chair', 9.38, -6.15, -40)
wall('N', 'bookshelf', 8.35)
wall('N', 'bookshelf', 9.40)
p('ph_potted_plant_01', 7.14, -7.30, 70, s=.9)
p('ph_side_table_01', 9.72, -1.55, -90)
p('lamp_brass', 9.72, -1.55, -90, .55)
p('ph_potted_plant_02', 7.10, -1.55, 100)
wall('W', 'ph_hanging_picture_frame_02', -5.6, 1.45)

in_room('breakfast', 0.)
p('breakfast_table', 4.72, -8.85, 90)
for z in (-9.28, -8.42):
    p('breakfast_chair', 3.98, z, 90, over=True)
    p('breakfast_chair', 5.46, z, -90, over=True)
p('breakfast_chair', 4.72, -10.02, 0, over=True)
p('breakfast_chair', 4.72, -7.68, 180, over=True)
p('scene_breakfast', 4.55, -9.2, 80, .76)
p('ph_wooden_bowl_01', 4.76, -8.72, 0, .76)
for i, (x, z) in enumerate(((4.71, -8.70), (4.83, -8.74), (4.75, -8.80))):
    p('ph_food_apple_01', x, z, i * 80, .79)
p('mug', 5.10, -8.75, 140, .76)
p('school', 4.70, -8.16, 185, .76)
p('shirt_chair', 5.665, -8.42, -90)
p('coat_heap', 3.55, -11.22, 20, .50)
p('backpack', 4.42, -11.15, 10, .50)
p('sneakers', 3.35, -10.70, 160)
p('ph_wicker_basket_02_1', 5.95, -11.2, 20)
p('ph_book_encyclopedia_set_01_1', 4.35, -9.62, 80, .76) if False else None
wall('S', 'dish_cupboard', 4.18)
for n, z, y in (('child_family', -8.25, 1.62), ('child_snowman', -8.62, 1.50), ('child_house', -9.02, 1.66), ('child_spider', -9.36, 1.48)):
    p(n, 2.965, z, 90, y)
p('landscape_gold_3', 2.99, -10.05, 90, 1.45)
p('window_seat', 3.93, -11.27, 0)
p('chandelier_white', 4.72, -8.85, 0, 2.15)
wall('E', 'ph_wall_clock', -7.05, 1.75)
wall('E', 'chest_white', -7.05)
p('flowers_red', 6.18, -7.05, 0, .83)

in_room('kitchen', 0.)
E_ = 10.207
wall('E', 'fridge_black', -8.50)
RUN = [-9.36, -10.26, -11.16, -12.06, -12.96, -13.86, -14.76]
for z in RUN:
    wall('E', 'kit_own_sink' if z == -11.16 else 'cabinet_base', z)
for z in (-9.36, -10.10):
    wall('E', 'cabinet_wall', z, 1.45) if z == -9.36 else None
wall('E', 'cabinet_wall', -12.20, 1.45)
wall('E', 'cabinet_wall', -14.42, 1.45)
WX = 5.32
for z in (-12.02, -12.92, -13.82, -14.72):
    p('cabinet_base', WX + .32, z, 90)
for z in (-12.02, -12.92):
    p('cabinet_wall', WX + .195, z, 90, 1.45)
for z in (-10.75, -12.59):
    p('kitchen_island', 8.12, z, 90)
for i, z in enumerate((-10.35, -11.25, -12.15, -13.05)):
    p('spindle_stool', 7.34, z, 90 + (8, -12, 5, 20)[i], over=True)
p('pan_rack', 8.12, -11.67, -90, 1.80, s=1.02)
C = .92
p('microwave_white', 9.92, -9.42, -90, C)
p('coffee_maker', 9.95, -9.92, -80, C)
p('dishes', 9.86, -10.42, -90, C)
p('ph_all_purpose_cleaner', 10.02, -11.72, -70, C)
p('ph_lemon', 9.75, -12.62, 20, C)
p('ph_lemon', 9.70, -12.72, 110, C)
p('ph_wooden_spoon', 9.72, -13.25, 40, C)
p('dish_rack', 9.93, -12.05, -90, C)
p('ph_electric_stove', 9.3, -13, 0) if False else None
p('pots_red', 9.92, -12.95, -60, C)
p('cookie_plate', 9.80, -13.75, 0, C)
p('ph_wicker_basket_01', 9.90, -14.70, -80, C)
p('ph_bananas_1', 9.90, -14.62, -40, C + .03)
p('fridge_front', 9.44, -8.50, -90)
p('mail', 8.22, -10.12, 80, C)
p('party_red', 8.05, -10.75, 80, C)
p('tickets', 8.0, -12.18, 100, C)
p('camera', 8.30, -12.30, 60, C) if 'camera' in PACK else p('ph_camera_01', 8.34, -12.32, 60, C)
p('ph_jug_01', 8.33, -11.35, 40, C)
p('ph_tea_set_01_2', 7.92, -11.30, 10, C)
p('ph_tea_set_01_7', 8.30, -12.85, 130, C)
p('backpack', 7.95, -15.08, 14)
p('backpack', 8.36, -14.98, -24)
p('sneakers', 7.32, -14.62, 24)
p('ph_rubber_boots_1', 6.22, -15.18, 40, col='none')
p('slippers', 7.0, -9.2, 120)
wall('S', 'child_house', 7.35, 1.55)
wall('S', 'child_family', 7.80, 1.42)
wall('S', 'child_spider', 7.38, 1.18)
p('marble_tools', 8.16, -11.75, 75, C)
p('spider_book', 8.0, -12.55, 105, C)
p('ph_carrot_cake', 8.2, -13.10, 0, C)
p('junk_drawer', 5.62, -12.10, 90, C)
p('ph_vintage_electric_kettle', 5.58, -13.0, 60, C)
p('ph_wooden_cutting_board', 5.70, -13.85, 85, C)
p('ph_wine_bottles_01_2', 5.52, -14.6, 0, C)
p('ph_wine_bottles_01_4', 5.60, -14.75, 0, C)
p('ph_metal_trash_can_1', 9.0, -15.02, 0, s=.8)
p('ph_wooden_broom', 7.42, -15.27, 0)

in_room('powder', 0.)
p('toilet', -1.36, -9.33, 90)
p('washbasin', 1.50, -9.38, -90)

# ---------------------------------------------------------------- second floor
in_room('uphall', F1)
p('rug_hall', 0, -3.5, 90, col='none')
p('rug_hall', -4.2, -3.5, 90, col='none')
p('rug_hall', 4.2, -3.5, 90, col='none')
p('ph_side_table_tall_01', -4.30, -3.88)
p('flowers_red', -4.30, -3.88, 0, .76)
p('ph_side_table_tall_01', 5.15, -3.88)
p('lamp_red', 5.15, -3.88, 0, .76)
for x in (-1.9, 2.05, 4.6):
    wall('S', 'sconce_green', x, 1.62)
for n, x in ((1, -4.75), (3, -.55), (2, 5.45)):
    wall('S', f'photo_frame_{n}', x, 1.55)
wall('N', 'landscape_gold_2', -4.30, 1.62)
p('string_ball', 1.0, -3.45, 40)

in_room('brother', F1)
p('bed_dark', -2.93, -.84, -90)
p('ph_classicnightstand_01_mahogany', -2.12, -1.72, -90)
p('ph_alarm_clock_01', -2.12, -1.60, -70, .70)
p('ph_desk_lamp_arm_01', -2.15, -1.90, -90, .70, s=.7)
wall('W', 'photo_frame_6', -.8, 1.5)
wall('S', 'dresser', -4.85, off=.16)
p('quilt_dark', -2.93, -.84, -90)
wall('N', 'poster_night', -5.42, 1.62)
wall('W', 'poster_moon', -.62, 1.62) if False else None
wall('E', 'poster_space', -1.55, 1.70)
p('sweater_green_floor', -3.75, -1.95, 40)
p('jeans_floor', -5.25, -1.65, -65)
p('sneakers', -3.55, -2.50, 80)
p('ph_portable_cassette_player_1', -4.35, -.66, 200, .81)
p('ph_cassette_player', -4.52, -.55, 165, .81)
p('ph_wine_bottles_01_1', -5.6, -.5, 0, .81) if False else None
p('school', -3.55, -.75, 100, .60)
p('ph_boombox', -5.05, -.62, 170, .81)
p('rug_second', -4.4, -1.75)
wall('E', 'photo_frame_3', -2.35, 1.45)
wall('N', 'bookshelf', -4.55)
in_room('brotherwing', F1)
wall('N', 'shelves_crowded', -8.45, .42)
wall('N', 'hoop_small', -7.25, 1.95)
wall('N', 'trunk', -8.45)
p('ph_metal_office_desk', -8.45, -1.72, 180, s=.85)
p('ph_schoolchair_01', -8.30, -2.36, 10, over=True)
wall('W', 'chest_white', -3.75, off=.14)
p('terrarium', -9.83, -3.75, 90, .83)
p('telescope', -9.75, -1.55, -140)
p('ph_american_football', -7.05, -4.2, 40, over=True)
p('ph_baseball_bat', -6.75, -4.45, 0)
p('ph_classic_laptop', -8.75, -1.62, 0, .67, s=.8) if False else None
p('school', -8.62, -1.76, 184, .67)
p('ph_desk_lamp_arm_01', -7.95, -1.52, 200, .67, s=.7)
wall('N', 'poster_mountains', -9.75, 1.55)
wall('N', 'poster_moon', -7.35, 1.32) if False else None
wall('E', 'poster_moon', -4.05, 1.55)
p('backpack', -9.62, -2.45, 60)
p('jeans_floor', -8.0, -3.15, 20)
p('ph_ukulele_01', -9.98, -4.38, 45)
p('ph_baseball_01', -7.32, -3.72, 0)
p('paper_basket', -7.18, -1.45)
p('ph_book_encyclopedia_set_01_3', -9.4, -4.05, 0) if False else None

in_room('bath', F1)
wall('S', 'bathtub', -.88)
p('curtain_bath', -.88, -1.02, 180, .02)
wall('E', 'vanity', -1.15)
wall('E', 'bath_mirror', -1.15, 1.10)
wall('W', 'toilet', -2.30)
wall('W', 'towels_hung', -1.55, .38)
p('towel_floor', .55, -1.35, 30)
p('slippers', .62, -2.05, 70)
wall('E', 'ph_fancy_picture_frame_01', -2.3, 1.45, s=.6)

in_room('boys', F1)
p('bunk_bed', 5.88, -1.36, 180)
wall('S', 'dresser', 3.22, off=.16)
p('ph_football_1', 2.75, -.60, 0, .81)
p('toy_truck_green', 3.30, -.66, 200, .81)
p('writing_desk', 2.18, -1.55, 90)
p('plan_crayons', 2.20, -1.50, 90, .76)
p('lamp_green', 2.06, -1.98, 90, .76)
p('ph_painted_wooden_chair_01', 2.62, -1.50, -80, over=True)
wall('N', 'trunk', 4.45)
p('ph_chess_set', 4.45, -2.58, 0, .50, s=.75)
wall('N', 'ph_dartboard', 4.92, 1.55)
p('quilt_bunk', 5.88, -1.36, 180, .52)
p('quilt_bunk_green', 5.88, -1.36, 180, 1.36)
wall('N', 'poster_dinosaur', 4.08, 1.58)
wall('W', 'child_spider', -2.12, 1.52)
wall('W', 'child_snowman', -.86, 1.55)
p('colorpencils', 3.35, -2.2, 30)
p('sweater_floor', 3.85, -1.05, 60)
p('sneakers', 4.98, -2.42, 130)
p('backpack', 2.16, -2.52, 110)
p('toy_bricks', 4.35, -1.35, 30)
p('toy_cars', 4.55, -1.75, -20)
p('rug_second', 4.2, -1.45, s=.85)

in_room('parents', F1)
p('four_poster', 8.95, -3.02, -90)
p('rug_red', 7.75, -3.05, 90, s=.85)
p('quilt_four', 8.95, -3.02, -90)
p('suitcase_open', 8.52, -3.30, -66, .71)
p('ph_vintage_suitcase_1', 7.42, -1.72, 20)
p('slippers', 7.55, -2.12, 250)
p('coat_heap', 7.01, -4.66, 40, .46)
p('sweater_floor', 7.95, -4.45, 80) if False else None
p('ph_round_spectacles', 9.72, -1.58, -70, .70)
p('ph_classicnightstand_01_mahogany', 9.86, -1.72, -90)
p('ph_classicnightstand_01_mahogany', 9.86, -4.34, -90)
p('lamp_green', 9.88, -1.72, -90, .70)
p('lamp_green', 9.88, -4.40, -90, .70)
p('telephone_green', 9.72, -4.16, -90, .70)
wall('N', 'wardrobe', 8.80)
wall('W', 'sewing_table', -2.20)
p('dress_form', 6.86, -1.30, 40)
wall('S', 'wrapping_table', 8.55, off=.16)
p('present_3', 7.55, -1.40, 20, 0, over=True)
p('present_5', 7.52, -1.42, 45, .15)
p('ph_armchair_01_green', 7.02, -4.66, 40, s=.84)
wall('W', 'ph_fancy_picture_frame_01', -2.2, 1.45)
wall('N', 'landscape_gold_3', 8.80, 2.15) if False else None

in_room('parentsbath', F1)
wall('N', 'bathtub', 8.28)
p('curtain_bath', 8.28, -7.03, 0, .02)
wall('E', 'toilet', -7.38)
wall('S', 'vanity', 9.18)
wall('S', 'bath_mirror', 9.18, 1.10)
wall('E', 'towels_hung', -6.35, .38)
p('towel_floor', 8.35, -6.35, 110)
p('slippers', 7.75, -5.75, 200)
wall('W', 'photo_frame_6', -6.0, 1.45)

in_room('girlsright', F1)
p('bed_double', 5.40, -7.42)
p('ph_painted_wooden_nightstand', 4.42, -8.28)
p('lamp_brass', 4.42, -8.28, 0, .62)
wall('E', 'chest_white', -5.45)
p('music_box', 6.17, -5.45, -90, .83, s=.8)
p('ph_painted_wooden_chair_01', 4.25, -6.55, 60)
wall('E', 'poster_rainbow', -6.65, 1.55)
wall('W', 'poster_mountains', -7.35, 1.62)
wall('W', 'child_house', -6.60, 1.62)
p('sweater_floor', 5.05, -5.75, 25)
p('colorpencils', 4.75, -5.05, 60)
p('coat_heap', 5.75, -7.0, 70, .60)
p('slippers', 4.32, -7.55, 100)
p('backpack', 6.16, -6.12, -70)
p('ph_horse_statue_01', 6.22, -5.15, -60, .83)
p('ph_ceramic_vase_03', 6.24, -5.78, 0, .83)
p('sneakers', 5.55, -4.55, 200)
p('rug_second', 5.1, -5.6, s=.85)
wall('S', 'ph_hanging_picture_frame_02', 5.2, 1.45)
in_room('girlsleft', F1)
p('bed_double', -4.2, -7.45)
p('ph_classicnightstand_01_mahogany', -3.15, -8.32)
p('lamp_gold_red', -3.15, -8.32, 0, .70)
p('ph_rockingchair_01', -5.90, -8.02, 40)
wall('W', 'poster_space', -6.55, 1.60) if False else None
wall('W', 'poster_night', -8.10, 1.60) if False else None
wall('E', 'poster_rainbow', -7.30, 1.62)
wall('E', 'poster_mountains', -6.55, 1.60)
wall('W', 'child_family', -6.35, 1.55)
p('sweater_green_floor', -3.15, -6.35, 70)
p('jeans_floor', -5.25, -6.55, 30) if False else None
p('coat_heap', -4.55, -6.95, 15, .60)
p('suitcase_open', -2.72, -8.02, -12)
p('slippers', -5.2, -7.45, 60)
p('sneakers', -4.7, -5.55, 150)
p('school', -4.0, -7.35, 20, .605)
p('ph_ukulele_01', -6.22, -5.52, 40)
p('ph_antique_ceramic_vase_01', -2.10, -7.42, 0, .83, s=.7)
wall('W', 'ph_painted_wooden_shelves', -7.35)
wall('E', 'chest_white', -7.15)
p('ph_standing_picture_frame_02', -2.12, -7.0, -90, .83)
p('rug_red', -4.1, -6.1, s=.8)
wall('S', 'photo_frame_5', -4.4, 1.45)

# ---------------------------------------------------------------- attic
in_room('attic', A)
p('sofa_bed_covered', 3.45, -6.42)
p('attic_stove', 4.02, -4.30, -90)
p('attic_stovepipe', 4.17, -4.30, 0, .92, s=.75)
p('crib', -3.95, -2.35, 90)
p('dresser', 0, -2.10, 180)
p('model_boat', -.30, -2.10, 185, .81)
p('ph_standing_picture_frame_01', .38, -2.08, 160, .81)
p('rocking_horse', .55, -5.95, 35)
p('trunk', 1.05, -6.70, 5)
p('fan_old', 1.05, -6.68, 10, .50)
p('rug_second', 1.4, -4.35)
p('ph_vintage_suitcase_1', 4.42, -3.32, -80)
p('sheet_armchair', -3.62, -5.88, 30)
p('sheet_table', -2.05, -2.45, 180)
p('sheet_mirror', 1.42, -2.12, 184)
p('ph_vintage_wooden_drawer_01', 2.95, -2.42, 180)
p('scene_ornament_box', 2.55, -2.45, 170, 1.09)
p('ph_marble_bust_01', 3.35, -2.30, 200, 1.09, s=.8)
p('scene_light_tangle', -.62, -5.95, 40)
p('ph_vintage_suitcase_2', 1.75, -3.02, 160)
p('trunk', -.15, -3.05, 188)
p('ph_vintage_oil_lamp', -.35, -3.02, 0, .50, s=.6)
p('ph_filmstrip_projector_8mm', .10, -3.05, 200, .50)
p('ph_book_encyclopedia_set_01_1', 2.02, -5.55, 90) if False else None
p('ph_wooden_crate_01_b', 1.95, -7.02, 4) if False else None
p('ph_wicker_basket_02_1', 3.45, -3.25, 30)
p('ph_cardboard_box_01_b', -.62, -6.62, 24)
p('ph_cardboard_box_01_c', -.60, -6.64, 60, .34)
p('ph_ornate_mirror_01', 4.62, -6.1, -60) if False else None
for x, z, r, y, n in ((-4.40, -6.55, 10, 0, ''), (-4.55, -6.08, 74, 0, '_b'), (-4.40, -6.52, 40, .34, '_c'), (-3.85, -6.78, -8, 0, '_b'), (4.35, -2.45, 20, 0, ''), (4.30, -2.95, 95, 0, '_c')):
    p('ph_cardboard_box_01' + n, x, z, r, y, over=True)
p('ph_wooden_crate_01', -3.05, -6.75, 0)
p('floor_lamp', 4.15, -5.45)

# ---------------------------------------------------------------- basement
in_room('basement', B)
p('furnace', 4.75, -5.05, 180, s=(1.16, .94, 1.16), id='furnace')
wall('W', 'pinball', -3.15)
wall('S', 'washer', 7.90)
wall('S', 'dryer', 8.62)
wall('S', 'laundry_tub', 7.15)
p('laundry_basket', 6.85, -7.55, 10, col='none')
p('computer_station', 9.84, -7.20, -90, id='pc')
p('ph_schoolchair_01', 9.0, -7.35, 75, col='none')
p('workbench', 9.75, -9.45, -90)
p('ph_metal_toolbox', 9.8, -10.3, -90)
p('sawhorse', 8.35, -9.55, 80)
p('sawhorse', 7.55, -9.65, 95)
wall('E', 'ph_steel_frame_shelves_01', -5.2)
for y, n, z in ((.20, 'ph_cardboard_box_01', -5.35), (.75, 'ph_plastic_crate_01', -5.0), (1.30, 'paint_cans', -5.3), (1.30, 'ph_wooden_bucket_01', -4.95)):
    p(n, 9.93, z, -90, y, s=.8)
p('clothes_iron', 7.42, -7.25, 50, col='none')
p('laundry_line', 6.75, -12.35, 78, 1.08, col='none')
p('sweater_green_floor', 7.05, -8.05, 20)
p('towel_floor', 7.55, -3.35, 70)
wall('E', 'ph_wooden_ladder', -3.55)
p('dress_form', 3.75, -2.85, 30)
p('flowerpots', 9.85, -2.75, 40, 0)
in_room('basementback', B)
wall('E', 'ph_worn_metal_rack', -13.4)
p('ph_wine_barrel_01', 5.85, -14.75)
wall('W', 'ph_drawer_cabinet', -13.2)
p('ph_wooden_crate_02', 9.75, -12.2, 5)
p('ph_wooden_crate_01', 9.72, -12.2, 80, .46)
p('ph_metal_trash_can_2', 9.7, -14.85, 0, s=.85)
p('tar_nail', 7.5, -14.3, 0)

# ---------------------------------------------------------------- garage
in_room('garage', G)
p('car_wagon', -15.95, -20.27)
p('car_sedan', -12.705, -20.27)
for x in (-15.995, -12.705):
    p('garage_door_tracks', x, -18.62, 0, 1.95)
    for i in range(4):
        p('garage_door_windows' if i == 0 else 'garage_door_section', x, -19.52 + i * .53, 0, 2.27, rx=90)
wall('N', 'workbench_wall', -13.75)
wall('N', 'kettle_grill', -12.1)
wall('N', 'paint_cans', -11.35, col='none')
wall('W', 'garden_tools', -21.8, .55)
p('bike_red', -17.44, -18.9, 2)
p('bike_green', -10.42, -21.6, -4, y=-.55)
p('sled', -11.20, -22.7, 0, col='none')
p('snow_shovel_red', -11.0, -21.2, -90, col='none')
p('snow_shovel_green', -11.0, -20.6, -90, col='none')

# ---------------------------------------------------------------- tree house
in_room('garage', G)
D = 3.3                                     # the deck
p('coiled_rope', -3.35, -30.45, 20, D)
p('th_planks', -5.55, -32.75, 85, D)
p('ph_wooden_crate_01', -3.55, -32.70, 6, D)
p('th_lantern', -3.55, -32.70, 20, D + .46)
p('open_book', -4.45, -32.55, 30, D + .01)

# ================================================================ checks
def corners(f):
    _, _, x, z, r, w, d = f
    a = math.radians(r)
    return [(x + sx * w / 2 * math.cos(a) + sz * d / 2 * math.sin(a), z + sz * d / 2 * math.cos(a) - sx * w / 2 * math.sin(a)) for sx, sz in ((-1, -1), (1, -1), (1, 1), (-1, 1))]


def apart(p1, p2):
    for P in (p1, p2):
        for i in range(4):
            nx, nz = P[i][1] - P[(i + 1) % 4][1], P[(i + 1) % 4][0] - P[i][0]
            q1, q2 = [x * nx + z * nz for x, z in p1], [x * nx + z * nz for x, z in p2]
            k = math.hypot(nx, nz) * .02
            if max(q1) <= min(q2) + k or max(q2) <= min(q1) + k:
                return True
    return False


for i, f in enumerate(FOOT):
    x0, x1, _, _, z0, z1 = ROOMS[f[0]]
    out = [c for c in corners(f) if not (x0 - .02 < c[0] < x1 + .02 and z0 - .02 < c[1] < z1 + .02)]
    if out and f[0] not in ('brother', 'kitchen'):
        print(f'{f[0]}: {f[1]} sticks through a wall by {max(max(x0 - c[0], c[0] - x1, z0 - c[1], c[1] - z1) for c in out):.2f} m')
    for g in FOOT[:i]:
        if g[0] == f[0] and not apart(corners(f), corners(g)):
            print(f'{f[0]}: {f[1]} and {g[1]} overlap')
json.dump(dict(props=props), open(os.path.join(ROOT, 'data', 'props.json'), 'w', newline='\n'), indent=0)
file = os.path.join(ROOT, 'data', 'lamps.json')
L = json.load(open(file))
L['lamps'] = [l for l in L['lamps'] if not l.get('prop')] + lamps
json.dump(L, open(file, 'w', newline='\n'), indent=0)
print(len(props), 'pieces,', len(lamps), 'lamps')
