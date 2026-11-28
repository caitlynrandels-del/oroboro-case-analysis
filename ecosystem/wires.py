"""Player-trace / wire models: every person or object is a polyline of waypoints (place, time interval, evidence node ids).
Modelled on the 'wire' / player-trace idea in oroboro-os (Avalanche wireframes: node classes skeletal / audio / seat-observer / landmark;
temporal velocity = previous->current state->delta->rate) and Oroboro/research/magnetic-launch (Ondulatory wireframe tree).
Each waypoint carries a flag: 'stated' (a source gives the place and time), 'window' (place stated, time only a window),
'inferred' (placed by me from the layout; marked on figures). Unobserved gaps are NOT filled with waypoints: they stay gaps."""
import numpy as np
from datetime import datetime
def RT(day, hh, mm=0): return (day - 25) * 1440 + hh * 60 + mm          # Ramsey minutes since 25 Dec 1996 00:00 (Denver)
NIGHT = (RT(25, 22, 0), RT(26, 5, 45))
def WP(track, kind, place, t0, t1, flag, nodes, note): return dict(track=track, kind=kind, place=place, t0=t0, t1=t1, flag=flag, nodes=nodes, note=note)
def ramsey_wires():
    W = []
    a = W.append
    # ---- persons ----
    a(WP("JonBenet", "person", "s_jb_room", RT(25, 22, 0), RT(25, 22, 30), "stated", ["T.last"], "last seen alive, in bed (about 22:00-22:30)"))
    a(WP("JonBenet", "person", "b_cellar_A", RT(26, 12, 55), RT(26, 13, 5), "stated", ["T.found", "P.latch"], "found in the cellar room (about 13:00)"))
    a(WP("JonBenet", "person", "m_living", RT(26, 13, 5), RT(26, 13, 30), "stated", ["T.handled", "T.rigor"], "carried to the living room; rigor/livor noted about 13:05"))
    a(WP("Patsy", "person", "t_master", RT(25, 22, 30), RT(26, 5, 40), "window", ["P.heard"], "parents report hearing nothing overnight"))
    a(WP("Patsy", "person", "s_jb_room", RT(26, 5, 40), RT(26, 5, 45), "stated", ["T.note"], "finds JonBenet's room empty"))
    a(WP("Patsy", "person", "m_spiral_B", RT(26, 5, 44), RT(26, 5, 46), "stated", ["T.note", "S.read"], "finds the note at the bottom of the back spiral stair (about 05:45)"))
    a(WP("Patsy", "person", "m_phone_desk", RT(26, 5, 50), RT(26, 5, 53), "stated", ["T.911"], "911 call at 05:52 (kitchen phone)"))
    a(WP("John", "person", "t_master", RT(25, 22, 30), RT(26, 5, 45), "window", ["P.heard"], "parents report hearing nothing overnight"))
    a(WP("John", "person", "m_centroid", RT(26, 6, 0), RT(26, 8, 0), "window", ["P.locked"], "told Arndt he checked every door and window that morning (no times)"))
    a(WP("John", "person", "s_burke_room", RT(26, 6, 0), RT(26, 6, 40), "window", ["T.burke", "S.burke"], "wakes Burke after police arrive (no time given)"))
    a(WP("John", "person", "b_windowE", RT(26, 9, 45), RT(26, 10, 15), "stated", ["T.j10", "P.win"], "about 10:00 basement search; window partly open, suitcase beneath"))
    a(WP("John", "person", "b_cellar_A", RT(26, 12, 55), RT(26, 13, 5), "stated", ["T.found"], "about 13:00 opens the cellar door, finds her"))
    a(WP("John", "person", "m_living", RT(26, 13, 5), RT(26, 13, 30), "stated", ["T.handled"], "carries her upstairs to the living room"))
    a(WP("Burke", "person", "s_burke_room", RT(25, 22, 30), RT(26, 6, 0), "window", ["S.burke"], "parents say he slept until his father woke him"))
    a(WP("Burke", "person", "offsite", RT(26, 6, 40), RT(26, 8, 10), "window", ["T.burke"], "taken to friends before Arndt arrives (about 08:10)"))
    a(WP("Officer French", "person", "m_front_door", RT(26, 5, 55), RT(26, 6, 0), "stated", ["T.911"], "French and Veitch at the house about 05:55"))
    a(WP("Officer French", "person", "b_cellar_doorB", RT(26, 6, 0), RT(26, 6, 40), "window", ["T.french", "P.latch"], "tries the basement/cellar door; latched from above; not opened"))
    a(WP("Officer French", "person", "m_rear_door", RT(26, 6, 0), RT(26, 6, 40), "window", ["P.noforce", "T.noteloc"], "no forced entry found; note seen west of the kitchen (window)"))
    a(WP("Friend White", "person", "b_cellar_doorB", RT(26, 6, 15), RT(26, 7, 28), "window", ["T.white", "P.latch"], "searches basement within ~15 min of arriving (06:15 court record / 07:13 CrimeTimelines)"))
    a(WP("Friend White", "person", "b_cellar_A", RT(26, 12, 55), RT(26, 13, 5), "window", ["T.found"], "searches with John at Arndt's request (about 13:00)"))
    # ---- objects ----
    a(WP("Ransom note", "object", "m_spiral_B", RT(26, 5, 44), RT(26, 5, 46), "stated", ["T.note", "L.text"], "found at spiral stair bottom (Patsy, about 05:45)"))
    a(WP("Ransom note", "object", "m_rear_door", RT(26, 5, 55), RT(26, 6, 40), "window", ["T.noteloc"], "French: lay on the floor just west of the kitchen (uncertain who moved it)"))
    a(WP("Notepad + pen", "object", "m_hall_pads_C", RT(26, 5, 55), RT(26, 13, 0), "window", ["O.pad", "O.false"], "writing pads marked C on the plan (observed Dec 26)"))
    a(WP("Notepad + pen", "object", "m_phone_desk", RT(26, 5, 55), RT(26, 13, 0), "window", ["O.pen"], "pen found replaced in its usual place by the phone"))
    a(WP("Flashlight", "object", "m_flash_D", RT(26, 5, 55), RT(26, 13, 0), "window", ["O.flash"], "on the kitchen counter, marked D"))
    a(WP("Pineapple bowl", "object", "m_kitchen_table", RT(26, 5, 55), RT(26, 13, 0), "window", ["O.bowl", "O.bowlprint", "S.pine"], "on the kitchen table in scene photographs (Dec 26)"))
    a(WP("Kitchen light", "object", "m_kitchen", RT(26, 0, 0), RT(26, 0, 30), "window", ["T.scream"], "a neighbour saw the kitchen lit about midnight"))
    a(WP("Paint tote / brush", "object", "b_tote", RT(26, 5, 55), RT(27, 0, 0), "window", ["O.brush"], "bristle end in the paint tote; handle on the garrote"))
    a(WP("Garrote", "object", "b_cellar_A", RT(26, 12, 55), RT(26, 13, 5), "stated", ["O.cord", "O.brush", "O.tapecord"], "cord and brush handle on the neck when found"))
    a(WP("Suitcase + window", "object", "b_windowE", RT(26, 9, 45), RT(26, 10, 15), "stated", ["P.win", "P.well", "P.web"], "broken pane open, suitcase beneath, shard; grate and web outside"))
    a(WP("Garland", "object", "m_spiral_B", RT(26, 5, 55), RT(26, 13, 0), "window", ["O.garland"], "garland on the spiral staircase"))
    a(WP("Garland", "object", "b_cellar_A", RT(26, 12, 55), RT(26, 13, 5), "stated", ["O.garland"], "garland strand tangled in her hair"))
    a(WP("Blanket + gown", "object", "b_cellar_A", RT(26, 12, 55), RT(26, 13, 5), "stated", ["O.blanket", "O.gown", "O.shoe"], "white blanket over her; nightgown and a partial shoeprint nearby"))
    a(WP("Cellar door", "object", "b_cellar_doorB", RT(26, 5, 55), RT(26, 13, 5), "window", ["P.latch", "O.palm"], "hook latch at top; palm print on the door"))
    a(WP("Rear door jamb", "object", "m_rear_door", RT(29, 0, 0), RT(29, 23, 59), "window", ["P.pry"], "less-weathered pry mark noted by Whitson (29 Dec warrant)"))
    a(WP("Butler door / lights", "object", "m_butler", RT(26, 6, 10), RT(26, 6, 20), "stated", ["P.light"], "butler door ajar and basement lights on about 06:15"))
    a(WP("Porch door", "object", "s_porch_door", RT(26, 5, 55), RT(26, 8, 0), "window", ["P.porch"], "door from JonBenet's room to the porch locked, undamaged (French)"))
    a(WP("Guest-room sack / bat", "object", "s_guest_melinda", RT(26, 12, 0), RT(29, 23, 59), "inferred", ["O.items"], "rope in a brown paper sack in the guest room (civil record); room taken as Melinda's"))
    a(WP("JonBenet's bed", "object", "s_jb_room", RT(26, 10, 30), RT(26, 13, 0), "window", ["T.open", "O.bed"], "bedroom sealed about 10:30; fibres consistent with the cord reported on the bed"))
    return W

def peterson_wires(topo):
    P = topo
    D = lambda s: datetime.fromisoformat(s).timestamp() / 86400.0          # days since epoch (US/Pacific date, no hour)
    W = []; a = W.append
    a(WP("Scott Peterson", "person", "berkeley_marina", D("2002-12-24") + 0.53, D("2002-12-24") + 0.54, "stated", ["T.fishing_story", "V.boat_towed"], "Dec 24 marina parking receipt, 12:54 pm"))
    a(WP("Scott Peterson", "person", "modesto", D("2002-12-24") + 0.75, D("2002-12-25"), "window", ["TA.truck_dec24", "V.boat_storage"], "Dec 24 evening: takes Det. Brocchini to the warehouse; truck seen with umbrellas and a tarp"))
    a(WP("Scott Peterson", "person", "berkeley_marina", D("2003-01-05"), D("2003-01-27"), "window", ["T.marina_trips", "V.jan_vehicles"], "at least five January trips (Jan 5, 6, 9, 26, 27)"))
    a(WP("Laci Peterson", "person", "modesto", D("2002-12-20"), D("2002-12-20") + 1, "stated", ["V.boat_storage"], "Dec 20 visit to the warehouse"))
    a(WP("Laci Peterson", "person", "modesto", D("2002-12-24"), D("2002-12-25"), "window", ["T.no_forced", "T.burglary_def"], "reported missing Dec 24; police found no forced entry at the house (no hour used)"))
    a(WP("Laci Peterson", "person", "point_isabel", D("2003-04-14"), D("2003-04-15"), "stated", ["T.bodies", "T.clothing"], "remains found Apr 14, 2003 at Point Isabel"))
    a(WP("Conner Peterson", "person", "conner_mark", D("2003-04-13"), D("2003-04-14"), "window", ["T.bodies"], "remains found Apr 13, 2003 about a mile from Brooks Island's southern tip (point approximate)"))
    a(WP("Boat (14-ft aluminum)", "object", "modesto", D("2002-12-09"), D("2002-12-25"), "window", ["T.boat_buy", "V.boat_storage", "T.anchor"], "bought Dec 9; stored at the Modesto warehouse; homemade concrete anchor seen Dec 24"))
    a(WP("Boat (14-ft aluminum)", "object", "berkeley_marina", D("2002-12-24"), D("2002-12-25"), "window", ["V.boat_towed", "T.fishing_story"], "trial evidence: he said he went to the marina to fish with the boat (Dec 24)"))
    a(WP("Truck / umbrellas / tarp", "object", "modesto", D("2002-12-24") + 0.75, D("2002-12-25"), "stated", ["TA.truck_dec24", "V.truck"], "Dec 24 evening: umbrellas and a tarp in the truck bed"))
    a(WP("Truck / umbrellas / tarp", "object", "modesto", D("2002-12-27"), D("2002-12-28"), "stated", ["TA.moved", "TA.cover_gas"], "Dec 27 warrants: umbrellas in the back yard; cover under a gas blower; tarp"))
    a(WP("Scent dogs (Trimble, T.J.)", "object", "berkeley_marina", D("2002-12-28"), D("2002-12-29"), "stated", ["T.dog_marina", "T.dog_defense", "T.dog_limits"], "Dec 28 marina dog work (one alert along a path to the water; one no trail)"))
    a(WP("Boat cover (concrete debris)", "object", "modesto", D("2002-12-24"), D("2002-12-28"), "window", ["T.cement", "T.cement_trailer", "T.cement_workbench", "V.concrete_defense"], "concrete in the cover; trailer/workbench debris (Order)"))
    a(WP("Cheng drift model", "object", "cheng_anchor", D("2002-12-24"), D("2002-12-25"), "inferred", ["T.cheng", "P.cheng_decl"], "Cheng: anchor point 'between Brooks Island and the marina' (model point; schematic)"))
    a(WP("Feagin drift model", "object", "albany_bulb", D("2002-12-24"), D("2002-12-25"), "inferred", ["P.feagin", "P.feagin15"], "Feagin: most probable origin around Albany Bulb (model point; schematic)"))
    return W
