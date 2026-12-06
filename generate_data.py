"""Creates the sample Excel sources (synthetic data, fixed seed)."""
import random
from datetime import date, timedelta
from openpyxl import Workbook

random.seed(42)
PRODUCTS = [("P01","Laptop","Electronics",900),("P02","Smartphone","Electronics",600),
    ("P03","Monitor","Electronics",250),("P04","Office Chair","Furniture",150),
    ("P05","Desk","Furniture",220),("P06","Printer","Office",180),
    ("P07","Headset","Accessories",60),("P08","Keyboard","Accessories",40)]
# region: (currency, units of local currency per 1 USD, sample rate; country list; weight)
REGIONS = {"North America":("USD",1.0,["USA","Canada"],1.3),
    "Europe":("EUR",0.92,["Germany","France","Italy"],1.1),
    "Middle East":("EGP",50.0,["Egypt"],0.8),
    "Asia Pacific":("JPY",150.0,["Japan"],1.0)}

wb = Workbook(); wb.remove(wb.active)
ws = wb.create_sheet("Products"); ws.append(["product_id","product","category","list_price_usd"])
for p in PRODUCTS: ws.append(list(p))
ws = wb.create_sheet("Rates"); ws.append(["currency","per_usd"])
for c,r,_,_ in REGIONS.values(): ws.append([c,r])
oid = 1000
for region,(cur,rate,countries,w) in REGIONS.items():
    ws = wb.create_sheet(region)
    ws.append(["order_id","order_date","country","product_id","quantity","unit_price_local","currency"])
    for day in range(730):                      # 2024-01-01 .. 2025-12-30
        d = date(2024,1,1)+timedelta(day)
        growth = 1 + 0.25*day/730
        season = 1.35 if d.month >= 10 else 1.0
        for _ in range(3):
            if random.random() > 0.45*w*growth*season: continue
            p = random.choices(PRODUCTS, weights=[14,18,10,8,6,7,20,17])[0]
            oid += 1
            row = [oid,d,random.choice(countries),p[0],random.randint(1,8),
                   round(p[3]*random.uniform(.9,1.1)*rate,2),cur]
            ws.append(row)
            if random.random() < .01: ws.append(row)          # duplicate (data quality)
            if random.random() < .005:                        # missing quantity
                oid += 1; ws.append([oid,d,row[2],p[0],None,row[5],cur])
wb.save("data/regional_sales.xlsx")
print("data/regional_sales.xlsx created")
