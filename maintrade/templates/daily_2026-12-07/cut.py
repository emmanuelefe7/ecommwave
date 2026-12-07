import sys
from rembg import remove, new_session
from PIL import Image
s=new_session('isnet-general-use')
pairs=[('src/bella_0.png','bella_front'),('src/bella_1.png','bella_back'),('src/bella_2.png','bella_front_blk'),('src/bella_3.png','bella_back_blk'),
('src/gildan-unisex-heavy-blend-hood__RoyalBlue.png','hood_royal'),('src/crew3__CardinalRed.png','crew_cardinal'),
('src/gildan-unisex-softstyle-t-shir__HeatherNavy.png','soft_hnavy'),('src/team-365-mens-zone-performance__SportBurntOrange.png','zone_orange'),
('src/core365-mens-origin-performanc__White.png','polo_white'),('src/valucap-foam-trucker__White-Royal.png','trucker_wr'),
('src/next-level-unisex-cvc-t-shirt-__Royal.png','cvc_royal'),('src/wv4__Raspberry.png','wv_rasp')]
for a,b in pairs:
    im=Image.open(a).convert('RGB'); o=remove(im,session=s); o.save('work/cut/'+b+'.png'); print(b,o.size)
