def suggest_title(notes: str) -> str:
    base = "Item Listing"
    if "doppler" in notes.lower():
        base = "Imex Pocket-Dop 3 Fetal Doppler w/ 2 & 3 MHz Probes, Charger, Case"
    return base[:150]

def suggest_price(notes: str, completeness_bonus: bool = True) -> float:
    base = 100.0
    if "probe" in notes.lower(): base += 15
    if "charger" in notes.lower(): base += 10
    if completeness_bonus: base += 10
    return round(base, 2)
