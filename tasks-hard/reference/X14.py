import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import gen_reading
json.dump(gen_reading.x14()[1], open("result.json", "w"))
