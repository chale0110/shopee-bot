"""Build mapping from Excel: Chinese title -> Indonesian reply -> triggers"""
import json, openpyxl

wb = openpyxl.load_workbook(r"A:\Desktop\duoke_quick_message_20260609084920371.xlsx")
ws = wb.active

mapping = {}
for row in ws.iter_rows(min_row=2, values_only=True):
    _, _, title, reply, original, group, sort = row
    if not title or not reply:
        continue

    # Extract keywords from Indonesian reply as triggers
    import re
    # Also use the Chinese original text as contextual hint
    mapping[title.strip()] = {
        "reply": reply.strip(),
        "group": group.strip() if group else "",
        "original": original.strip() if original else "",
    }

with open("data/duoke_qr_map.json", "w", encoding="utf-8") as f:
    json.dump(mapping, f, ensure_ascii=False, indent=2)

print(f"Saved {len(mapping)} quick replies to data/duoke_qr_map.json")
for title, info in list(mapping.items())[:5]:
    print(f"  [{info['group']}] {title} -> {info['reply'][:50]}...")
print(f"  ... ({len(mapping)} total)")
