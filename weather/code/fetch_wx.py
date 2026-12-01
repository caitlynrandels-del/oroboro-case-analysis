import sys, os, json
sys.path.insert(0, os.path.dirname(__file__)); import launcher as L
R = L.ROOT; M = json.load(open(R + "/code/wx_manifest.json")); phase = sys.argv[1]
if phase == "1": print(L.launch_everyday(M, workers=5, only={"ghcn_meta", "asos", "afd", "cli", "hrrr_sfc", "nws_obs"}))
if phase == "2": print(L.launch_everyday(M, workers=5, only={"ghcn", "ncei_access"}))
