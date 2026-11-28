"""Ramsey house coordinates. SCHEMATIC, read off Paula Woodward's public floor plans (paulawoodward.net/maps-gallery, 4 plan images:
Basement / Main / Second / Third floor). Positions are plan-image pixels (the 1024-px-wide display frame in which the plans were read), converted to metres with ONE stated
scale (0.04 m/px, an order-of-magnitude estimate from a ~51 ft main-block width; NOT measured; the plans carry no scale bar).
Floors are registered to the main-floor frame by one landmark each:
  second floor  <- spiral staircase (plan2 (490,150) == main (450,128))                       offset (-40,-22)
  third floor   <- JonBenet-side stair (plan3 (545,255) == second-floor stair (520,210))      offset (-25,-45) then second's
  basement      <- broken window E (basement (440,278)) == window-well grate A (main (455,362)) offset (+15,+84)
These registrations are approximate (+/- ~150 px = +/- 6 m at this scale in the worst case, the basement). Nothing here is surveyed."""
import numpy as np
M_PER_PX = 0.04; FLOOR_M = 3.0
PLAN_IMG_W = 1024  # coordinates below are in the 1024-px display frame in which the plans were read
FRAME = {  # floor -> (dx, dy, level)
    "B": (15, 84, -1), "M": (0, 0, 0), "S": (-40, -22, 1), "T": (-65, -67, 2)}
# (floor, x, y) in each plan's own pixel frame
ROOM = {
 # basement
 "b_stair_bottom": ("B", 850, 205), "b_hall": ("B", 840, 300), "b_train": ("B", 700, 330), "b_windowE": ("B", 440, 278), "b_suitcase": ("B", 465, 312),
 "b_boiler": ("B", 860, 400), "b_cellar_doorB": ("B", 790, 478), "b_cellar_A": ("B", 845, 520), "b_tote": ("B", 815, 440), "b_duct_C": ("B", 922, 375),
 # main
 "m_front_door": ("M", 810, 320), "m_living": ("M", 690, 410), "m_dining": ("M", 570, 510), "m_kitchen": ("M", 540, 275), "m_kitchen_table": ("M", 585, 300),
 "m_flash_D": ("M", 550, 272), "m_phone_desk": ("M", 490, 262), "m_hall_pads_C": ("M", 478, 205), "m_spiral_B": ("M", 437, 145), "m_butler": ("M", 570, 190),
 "m_basement_door": ("M", 655, 245), "m_grate_A": ("M", 455, 362), "m_rear_door": ("M", 462, 190), "m_front_stairs": ("M", 700, 300), "m_centroid": ("M", 560, 330),
 "m_garage": ("M", 300, 130),
 # second
 "s_jb_room": ("S", 320, 235), "s_burke_room": ("S", 880, 470), "s_guest_melinda": ("S", 710, 445), "s_playroom": ("S", 545, 300), "s_spiral_top": ("S", 490, 150),
 "s_porch_door": ("S", 300, 345), "s_stair3_a": ("S", 520, 210), "s_stair3_b": ("S", 835, 300),
 # third
 "t_master": ("T", 780, 480), "t_stair_a": ("T", 545, 255),
 # off-map
 "offsite": ("M", 1150, 330),
}
# flags for rooms whose placement is inferred rather than labelled on the plans
INFERRED = {"b_tote": "paint tote not marked on plans; placed on the corridor between train room and cellar (Clutch map lists it in the basement)",
            "s_guest_melinda": "'guest room' of the civil record taken as Melinda's room (second floor east wing); not labelled 'guest'",
            "m_phone_desk": "kitchen desk with wall phone (Woodward video index); plan shows no marker",
            "m_kitchen_table": "plan does not mark the table", "m_basement_door": "read from the video index ('hallway east of the Butler's Pantry')",
            "m_rear_door": "rear kitchen door jamb (Whitson 29 Dec) placed at the hall exterior door",
            "offsite": "Burke was taken to friends; place unknown, drawn off-plan", "m_centroid": "whole-house claims placed at the main-floor centre"}
def xyz(name):
    fl, x, y = ROOM[name]; dx, dy, lv = FRAME[fl]
    return np.array([(x + dx) * M_PER_PX, -(y + dy) * M_PER_PX, lv * FLOOR_M])   # y flipped so north-ish is up in plots
LEVEL = {k: FRAME[v[0]][2] for k, v in ROOM.items()}
# walking graph (doors/stairs); edge length = straight 3-D distance, stairs get +4 m run
LINKS = [("b_stair_bottom", "b_hall"), ("b_hall", "b_train"), ("b_hall", "b_boiler"), ("b_boiler", "b_cellar_doorB"), ("b_cellar_doorB", "b_cellar_A"), ("b_boiler", "b_duct_C"),
         ("b_train", "b_windowE"), ("b_windowE", "b_suitcase"), ("b_boiler", "b_tote"), ("b_stair_bottom", "m_basement_door"),
         ("m_basement_door", "m_kitchen"), ("m_kitchen", "m_kitchen_table"), ("m_kitchen", "m_flash_D"), ("m_kitchen", "m_phone_desk"), ("m_phone_desk", "m_hall_pads_C"),
         ("m_hall_pads_C", "m_spiral_B"), ("m_hall_pads_C", "m_rear_door"), ("m_kitchen", "m_butler"), ("m_kitchen", "m_front_stairs"), ("m_front_stairs", "m_front_door"),
         ("m_kitchen", "m_living"), ("m_living", "m_dining"), ("m_living", "m_front_door"), ("m_dining", "m_grate_A"), ("m_kitchen", "m_centroid"), ("m_kitchen", "m_garage"),
         ("m_spiral_B", "s_spiral_top"), ("m_front_stairs", "s_playroom"), ("s_spiral_top", "s_playroom"), ("s_playroom", "s_jb_room"), ("s_jb_room", "s_porch_door"),
         ("s_playroom", "s_guest_melinda"), ("s_guest_melinda", "s_burke_room"), ("s_playroom", "s_stair3_a"), ("s_guest_melinda", "s_stair3_b"),
         ("s_stair3_a", "t_stair_a"), ("t_stair_a", "t_master"), ("s_stair3_b", "t_master"), ("m_front_door", "offsite")]
STAIR = {frozenset(p) for p in [("m_spiral_B", "s_spiral_top"), ("m_front_stairs", "s_playroom"), ("s_stair3_a", "t_stair_a"), ("s_stair3_b", "t_master"), ("b_stair_bottom", "m_basement_door")]}
def walk_graph():
    import networkx as nx
    G = nx.Graph()
    for a, b in LINKS:
        d = float(np.linalg.norm(xyz(a) - xyz(b))); d += 4.0 if frozenset((a, b)) in STAIR else 0.0
        if "offsite" in (a, b): d = 40.0
        G.add_edge(a, b, w=d)
    return G
