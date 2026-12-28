import unittest
from pathlib import Path
import server

class MenuDataTests(unittest.TestCase):
    def test_prices(self):
        prices = [
            360,390,400,420,320,260,300,315,360,180,200,260,300,315,360,380,340,
            240,275,285,240,270,310,360,370,440,195,220,330,380,320,390,
            130,170,140,150,150,165,180,340,490,395,395,375,320,300,
            160,180,160,180,120,140,170,180,60
        ]
        expected = dict(enumerate(prices, 1))
        expected.update({57:50,58:40,59:0,60:30,61:20,62:30,63:70,64:200,65:0,66:0,67:20,
                         68:30,69:30,70:30,71:30,72:30})
        self.assertEqual(set(server.ITEMS), set(expected))
        for id, price in expected.items():
            self.assertEqual(server.ITEMS[id]["price"], price, id)

    def test_weights(self):
        weights = {1:"280 г",2:"300 г",3:"320 г",4:"330 г",5:"300 г",6:"370 г",7:"420 г",
            8:"340 г",9:"390 г",10:"300 г",11:"300 г",12:"370 г",13:"420 г",14:"340 г",15:"390 г",
            16:"350 г",17:"380 г",18:"240 г",19:"260 г",20:"260 г",21:"260 г",22:"380 г",23:"380 г",
            24:"400 г",25:"400 г",26:"400 г",27:"220 г",28:"240 г",29:"360 г",30:"350 г",
            31:"290 г",32:"280 г",33:"100 г",34:"150 г",35:"3 шт.",36:"100 г",37:"8 шт.",38:"4 шт.",
            39:"3 шт.",40:"6 шт.",41:"9 шт.",47:"170 мл",48:"340 мл",49:"170 мл",50:"340 мл",
            51:"170 мл",52:"340 мл",53:"340 мл",54:"340 мл",55:"340 мл",63:"40 г",57:"1 шт."}
        for id, weight in weights.items():
            self.assertEqual(server.ITEMS[id]["weight"], weight, id)

    def test_photos(self):
        for group in server.MENU:
            for item in group["items"]:
                if item["image"]:
                    self.assertTrue((server.ROOT / "assets" / "food" / (item["image"] + ".jpg")).is_file(), item["id"])
        for name in ("gallery-5082.jpg","gallery-5083.jpg","gallery-5084.jpg","burger-cutout.png"):
            self.assertTrue((server.ROOT / "assets" / "food" / name).is_file())

if __name__ == "__main__":
    unittest.main()
