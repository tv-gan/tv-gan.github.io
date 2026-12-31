import re
from datetime import datetime
from zoneinfo import ZoneInfo
from pathlib import Path

tz = ZoneInfo("Europe/Kyiv")
now = datetime.now(tz)

real_date = now.isoformat(timespec="seconds")
visible_date = now.strftime("%d-%m-%Y, %H:%M")

# endDate — конец текущего дня
end_date = now.replace(
    hour=23,
    minute=59,
    second=55,
    microsecond=0
).isoformat(timespec="seconds")

for path in Path(".").rglob("*"):

    if path.suffix.lower() not in (".html", ".htm"):
        continue

    try:
        content = path.read_text(encoding="utf-8")

        if '"@type": "VideoObject"' not in content:
            continue

        # JSON-LD uploadDate
        content = re.sub(
            r'("uploadDate"\s*:\s*")[^"]+(")',
            lambda m: m.group(1) + real_date + m.group(2),
            content
        )

        # JSON-LD startDate
        content = re.sub(
            r'("startDate"\s*:\s*")[^"]+(")',
            lambda m: m.group(1) + real_date + m.group(2),
            content
        )

        # JSON-LD endDate
        content = re.sub(
            r'("endDate"\s*:\s*")[^"]+(")',
            lambda m: m.group(1) + end_date + m.group(2),
            content
        )

        # JSON-LD datePublished
        content = re.sub(
            r'("datePublished"\s*:\s*")[^"]+(")',
            lambda m: m.group(1) + real_date + m.group(2),
            content
        )

        # Видимая дата в блоке Добавлен
        content = re.sub(
            r'(<div\b[^>]*class="[^"]*\bsh9\b[^"]*"[^>]*>\s*Добавлен:\s*)\d{2}-\d{2}-\d{4},\s*\d{2}:\d{2}',
            lambda m: m.group(1) + visible_date,
            content,
            flags=re.IGNORECASE
        )

        # span.dateicon — обновляем content
        content = re.sub(
            r'(<span\b(?=[^>]*class="dateicon")(?=[^>]*itemprop="datePublished")[^>]*\bcontent=")[^"]+(")',
            lambda m: m.group(1) + real_date + m.group(2),
            content,
            flags=re.IGNORECASE
        )

        # span.dateicon — обновляем дату, сохраняя вложенные элементы
        content = re.sub(
            r'(<span\b(?=[^>]*class="dateicon")(?=[^>]*itemprop="datePublished")[^>]*>)(.*?)(</span>)',
            lambda m: (
                m.group(1)
                + re.sub(
                    r'(\d{2}-\d{2}-\d{4},\s*\d{2}:\d{2})',
                    visible_date,
                    m.group(2),
                    count=1
                )
                + m.group(3)
            ),
            content,
            flags=re.IGNORECASE | re.DOTALL
        )

        # time datetime
        content = re.sub(
            r'(<time\b[^>]*itemprop="datePublished"[^>]*datetime=")[^"]+(")',
            lambda m: m.group(1) + real_date + m.group(2),
            content,
            flags=re.IGNORECASE
        )

        # Видимая дата внутри time
        content = re.sub(
            r'(<time\b[^>]*itemprop="datePublished"[^>]*datetime="[^"]+"[^>]*>).*?(</time>)',
            lambda m: m.group(1) + visible_date + m.group(2),
            content,
            flags=re.IGNORECASE | re.DOTALL
        )

        path.write_text(content, encoding="utf-8")

        print("Updated:", path)

    except Exception as e:
        print("ERROR:", path, e)

print("Готово.")
print("Текущая дата:", visible_date)
print("uploadDate:", real_date)
print("endDate:", end_date)
