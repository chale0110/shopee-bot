"""
Shopee Bot — Guided Calibration (F8 to record, ENTER to continue)
"""
import json, os, time, pyautogui, keyboard

BASE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(BASE, "calibration.json")
coords = json.load(open(OUT)) if os.path.exists(OUT) else {}
_recorded = False; _pos = (0, 0)

def on_f8():
    global _recorded, _pos
    _pos = pyautogui.position(); _recorded = True
    import winsound; winsound.Beep(800, 100)

keyboard.add_hotkey("f8", on_f8)

def record(label, desc):
    global _recorded
    if label in coords:
        ans = input(f"\n  [{label}] SET: {coords[label]}\n  {desc}\n  ENTER=keep D=redo S=skip > ").strip().lower()
        if ans == "d": pass
        elif ans == "s": del coords[label]; return
        else: return
    print(f"\n  [{label}]\n  >>> {desc}")
    _recorded = False
    while not _recorded:
        a = input("  > ").strip().lower()
        if a == "s": print("  -> Skipped"); return
        elif a == "q": raise KeyboardInterrupt
    coords[label] = list(_pos); print(f"  -> ({_pos[0]}, {_pos[1]})")

print("=" * 50)
print("  Shopee Bot — Calibration")
print("  Mouse → F8 (beep) → ENTER   S=skip   Q=quit")
print("=" * 50)

# ---- Ad Recharge ----
print("\n[1/4] AD RECHARGE — Open: Seller Center → Marketing → Ad Center")
input("  Press ENTER...")
record("ad_nav_ad_center", "1. Ad Center link")
record("ad_btn_topup", "2. Top Up button")
record("ad_input_amount", "3. Amount input field")
record("ad_btn_checkout", "4. Check Out")
record("ad_btn_confirm", "5. Confirm")
record("ad_btn_pay", "6. Pay")
record("ad_input_pin", "7. PIN input")
record("ad_btn_confirm_pay", "8. Confirm after PIN")
record("ad_btn_shopee_ad", "9. Shopee Ad (back)")

# ---- Flash Sale ----
print("\n[2/4] FLASH SALE — Open: Seller Center → Marketing → Flash Sale")
input("  Press ENTER...")
record("fs_tab_flash_sale", "1. Flash Sale tab")
record("fs_btn_duplicate", "2. Duplicate icon")
record("fs_btn_select_time", "3. Select Time Slot")
record("fs_chk_slot_1", "4. FIRST time-slot checkbox")
record("fs_btn_confirm_slot", "5. Confirm slot")
record("fs_input_campaign_stock", "6. Campaign Stock input")
record("fs_btn_update_all", "7. Update All")
record("fs_chk_select_all", "8. Select All Variations")
record("fs_btn_enable", "9. Enable")
record("fs_btn_confirm", "10. Final Confirm")

# ---- Duoke ----
print("\n[3/4] DUOKE — Open any customer chat")
input("  Press ENTER...")
record("duoke_chat_area", "1. Chat message area TOP-LEFT")
record("duoke_chat_area_size", "2. Chat message area BOTTOM-RIGHT")
record("duoke_qr_panel", "3. Quick reply panel TOP-LEFT")
record("duoke_qr_panel_size", "4. Quick reply panel BOTTOM-RIGHT")
record("duoke_qr_send_btn", "5. Send button on FIRST quick reply")
record("duoke_input_box", "6. Reply input box (fallback)")
record("duoke_btn_send", "7. Main Send button (fallback)")
record("duoke_unread_badge", "8. Unread message red dot")

# ---- BigSeller ----
print("\n[4/4] BIGSELLER — Open: Orders → Awaiting Shipment")
input("  Press ENTER...")
record("bs_orders_tab", "1. Orders tab")
record("bs_awaiting_ship_tab", "2. Awaiting Shipment filter")
record("bs_chk_order_1", "3. First order checkbox")
record("bs_btn_arrange", "4. Arrange Order")
record("bs_btn_confirm_arrange", "5. Confirm arrange")

with open(OUT, "w") as f:
    json.dump(coords, f, indent=2)
print(f"\n  Saved {len(coords)} coordinates to calibration.json")
print("  Run: python main.py")
