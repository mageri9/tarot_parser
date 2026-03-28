# Tarot Parser

Сбор толкований карт Таро (78 карт, прямые и перевёрнутые значения) для учебного проекта.

## Установка

\`\`\`bash
pip install -r requirements.txt
playwright install chromium
\`\`\`

## Использование

\`\`\`bash
python main.py          # собрать данные
python load_meanings.py # загрузить в БД
\`\`\`

## Структура

- \`main.py\` — парсер (Playwright)
- \`mapping.py\` — соответствие русских и английских названий
- \`load_meanings.py\` — загрузка в SQLite

## Данные

Результат — JSON с 78 картами, для каждой:
- \`direct\` — прямое значение
- \`reversed\` — пере
