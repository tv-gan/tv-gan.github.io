import re
from datetime import datetime
from zoneinfo import ZoneInfo
from pathlib import Path

tz = ZoneInfo("Europe/Kyiv")
now = datetime.now(tz)

# Реальные текущие дата и время
real_date = now.isoformat(timespec="seconds")
visible_date = now.strftime("%d-%m-%Y, %H:%M")

# endDate — как было
end_date = now.replace(
    hour=23,
    minute=59,
    second=55,
    microsecond=0
).isoformat()

for path in Path(".").rglob("*"):

    if path.suffix.lower() not in (".html", ".htm"):
        continue

    content = path.read_text(encoding="utf-8")

    if '"@type": "VideoObject"' not in content:
        continue

    # JSON-LD uploadDate
    content = re.sub(
        r'"uploadDate"\s*:\s*"[^"]+"',
        f'"uploadDate": "{real_date}"',
        content
    )

    # JSON-LD startDate
    content = re.sub(
        r'"startDate"\s*:\s*"[^"]+"',
        f'"startDate": "{real_date}"',
        content
    )

    # JSON-LD endDate — 23:59:55
    content = re.sub(
        r'"endDate"\s*:\s*"[^"]+"',
        f'"endDate": "{end_date}"',
        content
    )

    # JSON-LD datePublished
    content = re.sub(
        r'"datePublished"\s*:\s*"[^"]+"',
        f'"datePublished": "{real_date}"',
        content
    )

    # Видимая дата в блоке Добавлен
    content = re.sub(
        r'(<div class="sh9">\s*Добавлен:\s*)\d{2}-\d{2}-\d{4},\s*\d{2}:\d{2}',
        lambda m: m.group(1) + visible_date,
        content
    )

    # Атрибут content у span.dateicon
    content = re.sub(
        r'(<span\b(?=[^>]*class="dateicon")(?=[^>]*itemprop="datePublished")[^>]*\bcontent=")[^"]+(")',
        lambda m: m.group(1) + real_date + m.group(2),
        content
    )

    # Видимая дата внутри span.dateicon
    content = re.sub(
        r'(<span\b(?=[^>]*class="dateicon")(?=[^>]*itemprop="datePublished")[^>]*>).*?(</span>)',
        lambda m: m.group(1) + visible_date + m.group(2),
        content,
        flags=re.DOTALL
    )

    # Атрибут datetime у time
    content = re.sub(
        r'(<time\b[^>]*itemprop="datePublished"[^>]*datetime=")[^"]+(")',
        lambda m: m.group(1) + real_date + m.group(2),
        content
    )

    # Видимая дата внутри time
    content = re.sub(
        r'(<time\b[^>]*itemprop="datePublished"[^>]*datetime="[^"]+"[^>]*>).*?(</time>)',
        lambda m: m.group(1) + visible_date + m.group(2),
        content,
        flags=re.DOTALL
    )

    path.write_text(content, encoding="utf-8")

    print("Updated:", path)
