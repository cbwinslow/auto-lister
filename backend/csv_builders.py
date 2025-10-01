import csv
from dataclasses import dataclass
from pathlib import Path
from typing import List, Dict

@dataclass
class Product:
    sku: str
    title: str
    description: str
    price: float
    condition: str = "used"
    brand: str | None = None
    mpn: str | None = None
    quantity: int = 1
    location: str = "USA"
    ebay_category_id: str = "67006"
    image_urls: List[str] | None = None

def write_ebay_csv(out_dir: Path, p: Product) -> Path:
    out_dir.mkdir(parents=True, exist_ok=True)
    path = out_dir / f"ebay_{p.sku}.csv"
    headers = [
        "SKU","Title","Category","Price","Quantity","Format",
        "Condition","Condition description","Description","Item location",
        "Shipping service-1:cost","Shipping service-1:service","Returns Accepted",
        "Image URL","Image URL 2","Image URL 3","Image URL 4","Image URL 5"
    ]
    row: Dict[str, str | int] = {
        "SKU": p.sku,
        "Title": p.title[:80],
        "Category": p.ebay_category_id,
        "Price": f"{p.price:.2f}",
        "Quantity": p.quantity,
        "Format": "FixedPrice",
        "Condition": p.condition.title(),
        "Condition description": "Good used; see description. Not calibrated unless noted.",
        "Description": p.description,
        "Item location": p.location,
        "Shipping service-1:cost": "Calculated",
        "Shipping service-1:service": "USPSPriority",
        "Returns Accepted": "Yes",
    }
    if p.image_urls:
        for i, url in enumerate(p.image_urls[:5]):
            key = "Image URL" if i == 0 else f"Image URL {i+1}"
            row[key] = url
    with path.open('w', newline='', encoding='utf-8') as f:
        w = csv.DictWriter(f, fieldnames=headers)
        w.writeheader()
        w.writerow(row)
    return path

def write_facebook_csv(out_dir: Path, p: Product) -> Path:
    out_dir.mkdir(parents=True, exist_ok=True)
    path = out_dir / f"facebook_{p.sku}.csv"
    headers = ["id","title","description","availability","condition","price","link","image_link","additional_image_link","brand","mpn","item_group_id"]
    row = {
        "id": p.sku,
        "title": p.title,
        "description": p.description,
        "availability": "in stock",
        "condition": p.condition,
        "price": f"{p.price:.2f} USD",
        "link": f"https://cloudcurio.cc/products/{p.sku}",
        "image_link": (p.image_urls[0] if p.image_urls else ""),
        "additional_image_link": ",".join(p.image_urls[1:6]) if p.image_urls else "",
        "brand": p.brand or "",
        "mpn": p.mpn or "",
        "item_group_id": "general",
    }
    with path.open('w', newline='', encoding='utf-8') as f:
        w = csv.DictWriter(f, fieldnames=headers)
        w.writeheader()
        w.writerow(row)
    return path
