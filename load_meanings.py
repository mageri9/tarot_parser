import json
import sqlite3
import os
from mapping import NAME_MAP

## Путь к БД
DB_PATH = r"D:\TAROT_magerie_BOT\src\database\db.db"

# Проверяем, есть ли БД
if not os.path.exists(DB_PATH):
    print(f"❌ БД не найдена: {DB_PATH}")
    print("Проверь путь или скопируй БД в текущую папку")
    exit()

#Подключаемся
conn = sqlite3.connect(DB_PATH)
cursor = conn.cursor()

#Загружаем JSON
with open('tarot_full.json', 'r', encoding='utf-8') as f:
    cards = json.load(f)

print(f"📖 Загружено {len(cards)} карт из JSON")
print(f"🔗 Подключено к БД: {DB_PATH}\n")

updated = 0
missing_in_map = []
not_found_in_db = []

for card in cards:
    rus_name = card['name']
    eng_name = NAME_MAP.get(rus_name)

    if not eng_name:
        missing_in_map.append(rus_name)
        continue

    # Ищем карту в БД
    cursor.execute("SELECT id, name FROM tarot_cards WHERE name = ?", (eng_name, ))
    result = cursor.fetchone()

    if result:
        card_id, db_name = result

    # Берём краткие толкования
        direct = card['direct']['short_meaning'] if card['direct'] else ""
        reversed_ = card['reversed']['short_meaning'] if card['reversed'] else ""

    # Обновляем
        cursor.execute("""
                       UPDATE tarot_cards
                       SET meaning_direct   = ?,
                           meaning_reversed = ?
                       WHERE id = ?
                       """, (direct, reversed_, card_id))

        updated += 1
        print(f"✅ [{card_id}] {db_name} → {rus_name}")
    else:
        not_found_in_db.append(eng_name)
        print(f"❌ Не найдено в БД: {eng_name} ({rus_name})")

conn.commit()
conn.close()

print(f"\n📊 Статистика:")
print(f"   Обновлено: {updated}/78")
print(f"   Не найдено в словаре: {len(missing_in_map)}")
if missing_in_map:
    print(f"      Первые 10: {missing_in_map[:10]}")
print(f"   Не найдено в БД: {len(not_found_in_db)}")
if not_found_in_db:
    print(f"      Первые 10: {not_found_in_db[:10]}")

print("\n🎉 Готово!")
