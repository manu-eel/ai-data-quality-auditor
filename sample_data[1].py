import random
import pandas as pd
from PIL import Image, ImageDraw, ImageFilter, ImageFont

def create_all_samples():
    img = Image.new("RGB", (900, 520), color=(244, 241, 234))
    draw = ImageDraw.Draw(img)
    font = ImageFont.load_default()
    lines = [
        "DIANI COASTAL NESTING & BIODIVERSITY FIELD LOG - SECTOR 4B",
        "Date: 2026-11-14   Observer: E. Mutua   Weather: Overcast / Low Tide",
        "-------------------------------------------------------------------------",
        "ID   | SPECIES NAME        | LATITUDE  | LONGITUDE | EGGS | STATUS / NOTES",
        "-------------------------------------------------------------------------",
        "N-01 | Chelonia mydas      | -4.2798   | 39.5941   | 112  | Intact nest, high tide mark",
        "N-02 | Chelonai midas      | -4.2812   | 39.5955   | 98   | Typo in species, tracks visible",
        "N-03 | Eretmochelys imbric | 14.2850   | 39.5960   | 134  | Bad latitude (North instead of South)",
        "N-04 | Lepidochelys oliv.  | -4.2901   | 39.5988   | ???  | Missing egg count, eroded sand",
        "N-05 | Unknown Dragon      | -4.2944   | 39.6012   | 85   | Invalid species entry",
    ]
    y = 40
    for line in lines:
        draw.text((35, y), line, fill=(35, 35, 40), font=font)
        y += 42
    for _ in range(180):
        x1, y1 = random.randint(20, 880), random.randint(20, 500)
        draw.ellipse((x1, y1, x1 + 3, y1 + 3), fill=(160, 155, 145))
    img = img.rotate(0.8, fillcolor=(244, 241, 234)).filter(ImageFilter.GaussianBlur(radius=0.6))
    img.save("messy_field_sheet.png")

    pd.DataFrame([
        {"Invoice_ID": "INV-1001", "Vendor": "Mombasa Marine Supplies", "Qty": 4, "Unit_Price": 250.00, "Line_Total": 1000.00},
        {"Invoice_ID": "INV-1002", "Vendor": "Nairobi Tech Logistics", "Qty": 3, "Unit_Price": 400.00, "Line_Total": 1500.00},
        {"Invoice_ID": "", "Vendor": "Coastal Solar Ltd", "Qty": 2, "Unit_Price": 600.00, "Line_Total": 1200.00},
        {"Invoice_ID": "INV-1004", "Vendor": "Diani Boat Rentals", "Qty": -1, "Unit_Price": 300.00, "Line_Total": -300.00},
        {"Invoice_ID": "INV-1005", "Vendor": "Kilifi Conservation Gear", "Qty": 5, "Unit_Price": 120.00, "Line_Total": 600.00},
    ]).to_excel("test_invoices.xlsx", index=False)

    pd.DataFrame([
        {"Staff_ID": "EMP-01", "Full_Name": "Amina Hassan", "Email": "amina.h@conservation.or.ke", "Phone": "+254712345678", "Audit_Date": "2026-06-15"},
        {"Staff_ID": "EMP-02", "Full_Name": "Brian Ochieng", "Email": "", "Phone": "+254722987654", "Audit_Date": "2026-08-20"},
        {"Staff_ID": "EMP-02", "Full_Name": "Brian Ochieng", "Email": "brian.o@conservation.or.ke", "Phone": "0722987654", "Audit_Date": "2026-08-20"},
        {"Staff_ID": "EMP-04", "Full_Name": "Grace Wanjiku", "Email": "grace.w@conservation.or.ke", "Phone": "123-INVALID", "Audit_Date": "2026-11-02"},
        {"Staff_ID": "EMP-05", "Full_Name": "David Kamau", "Email": "david.k@conservation.or.ke", "Phone": "+254733112233", "Audit_Date": "2021-03-10"},
    ]).to_csv("test_records.csv", index=False)
