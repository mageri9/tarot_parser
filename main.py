import asyncio
import json
import random
from playwright.async_api import async_playwright

URL = "https://arhangel.ru/vip.php?angel=28"


async def click_deck(page):
    """Кликает по колоде."""
    try:
        selector = "input[type='image'][src*='cld.gif']"
        await page.wait_for_selector(selector, timeout=10000)
        await page.click(selector)
        print("✅ Кликнули по колоде")
        return True
    except Exception as e:
        print(f"❌ Не удалось кликнуть: {e}")
        return False


async def get_card_info(page):
    """Собирает всю информацию о карте."""
    try:
        if not await click_deck(page):
            return None

        await page.wait_for_selector("#place1", state="visible", timeout=15000)
        await page.wait_for_function(
            """() => {
                const el = document.querySelector('#place1');
                return el && el.innerText.trim().length > 0;
            }""",
            timeout=15000
        )

        place1 = page.locator("#place1")

        # Название и флаг перевёрнутости
        bld_div = place1.locator("div.bld").first
        raw_name = await bld_div.inner_text() if await bld_div.count() > 0 else ""
        card_name = raw_name.replace("Перевернутая", "").strip()
        is_reversed = "Перевернутая" in raw_name
        print(f"🔍 DEBUG: {card_name} | reversed={is_reversed}")

        # Краткое толкование (fieldset)
        fieldset = place1.locator("fieldset").first
        short_meaning = await fieldset.inner_text() if await fieldset.count() > 0 else ""

        # Дополнительные абзацы
        paragraphs = place1.locator("p[align='justify']")
        count = await paragraphs.count()

        detailed_parts = []
        love_meaning = ""

        love_section = place1.locator("center:has-text('Значение для любовных раскладов')")
        has_love_section = await love_section.count() > 0

        for i in range(count):
            text = await paragraphs.nth(i).inner_text()
            text = text.strip()

            if has_love_section and i == count - 1:
                love_meaning = text
            else:
                detailed_parts.append(text)

        detailed_meaning = "\n\n".join(detailed_parts) if detailed_parts else ""

        return {
            "name": card_name,
            "is_reversed": is_reversed,
            "short_meaning": short_meaning,
            "detailed_meaning": detailed_meaning,
            "love_meaning": love_meaning
        }

    except Exception as e:
        print(f"Ошибка: {e}")
        return None


async def collect_all_cards(target=78, max_attempts=800):
    """Собирает прямые и перевёрнутые значения для всех карт."""
    cards = {}  # { "Маг": {"direct": {...}, "reversed": {...}} }
    attempts = 0
    total_needed = target * 2  # 156 (прямые + перевёрнутые)
    collected_count = 0

    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=False)
        page = await browser.new_page()
        await page.goto(URL)

        print(f"🎯 Нужно собрать {total_needed} значений ({target} карт × 2 положения)")
        print("Начинаю сбор...")

        while collected_count < total_needed and attempts < max_attempts:
            attempts += 1
            data = await get_card_info(page)

            if data and data["name"]:
                name = data["name"]
                if name not in cards:
                    cards[name] = {"direct": None, "reversed": None}

                pos = "reversed" if data["is_reversed"] else "direct"
                if not cards[name][pos]:
                    cards[name][pos] = {
                        "short_meaning": data["short_meaning"],
                        "detailed_meaning": data["detailed_meaning"],
                        "love_meaning": data["love_meaning"]
                    }
                    collected_count += 1
                    print(f"✅ [{collected_count}/{total_needed}] {name} ({pos})")
                else:
                    print(f"🔄 Повтор: {name} ({pos})")
            else:
                print(f"⚠️ Попытка {attempts}: не удалось распознать")

            await page.reload()
            await page.wait_for_selector("input[type='image'][src*='cld.gif']", timeout=10000)
            await asyncio.sleep(random.uniform(1, 1.5))

        await browser.close()

    return cards


def save_results(cards):
    """Сохраняет в JSON."""
    output = []
    for name, meanings in cards.items():
        output.append({
            "name": name,
            "direct": meanings["direct"],
            "reversed": meanings["reversed"]
        })

    with open("tarot_full.json", "w", encoding="utf-8") as f:
        json.dump(output, f, ensure_ascii=False, indent=2)

    # Подсчитываем собранные значения
    direct_count = sum(1 for c in output if c["direct"] is not None)
    reversed_count = sum(1 for c in output if c["reversed"] is not None)

    print(f"\n💾 Сохранено {len(output)} карт в tarot_full.json")
    print(f"📊 Прямые значения: {direct_count}/78")
    print(f"📊 Перевёрнутые значения: {reversed_count}/78")
    print(f"📊 Всего: {direct_count + reversed_count}/156")


async def main():
    print("🚀 Запуск расширенного парсера")
    cards = await collect_all_cards(target=78)
    save_results(cards)
    print("🎉 Готово!")


if __name__ == "__main__":
    asyncio.run(main())