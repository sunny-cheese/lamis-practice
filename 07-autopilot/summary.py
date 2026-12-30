"""Ежедневная сводка заявок в хозяйственную службу ООО «Лидер Трейд»."""
import json
import os
import sys
import urllib.request

FEED_URL = "https://lamis.badboyidrisov.workers.dev/practice/feed/c4c1df154b8f76b835ec2badd8b2cb39/today.json"
CATEGORIES = ["Вывоз мусора", "Канцелярия", "Кондиционеры", "Мебель", "Сантехника", "Уборка", "Электрика"]
CANONICAL = {c.lower(): c for c in CATEGORIES}


def norm(value):
    return str(value or "").strip().lower()


def load_feed(source):
    if os.path.exists(source):
        with open(source, encoding="utf-8") as f:
            return json.load(f)
    req = urllib.request.Request(source, headers={"User-Agent": "lamis-autopilot/1.0"})
    with urllib.request.urlopen(req, timeout=60) as resp:
        return json.loads(resp.read().decode("utf-8"))


def summarize(feed):
    seen, unique = set(), []
    for r in feed["requests"]:
        if r["id"] in seen:
            continue  # повтор: считается только первая запись с этим id
        seen.add(r["id"])
        unique.append(r)

    done = sum(1 for r in unique if norm(r["status"]) == "выполнена")
    active = [r for r in unique if norm(r["status"]) != "отменена"]

    counts = {}
    for r in active:
        cat = CANONICAL.get(norm(r["category"]), str(r["category"]).strip())
        counts[cat] = counts.get(cat, 0) + 1
    top = sorted(counts.items(), key=lambda kv: (-kv[1], kv[0]))[0][0]

    total_cost = sum(r["cost"] for r in active if r.get("cost") is not None)
    total_cost = int(round(total_cost))

    return (
        f"# Сводка заявок за {feed['date']}\n\n"
        f"Дата: {feed['date']}\n"
        f"Всего заявок: {len(unique)}\n"
        f"Выполнено: {done}\n"
        f"Самая частая категория: {top}\n"
        f"Сумма расходов: {total_cost} сум\n"
    )


def main():
    source = sys.argv[1] if len(sys.argv) > 1 else FEED_URL
    feed = load_feed(source)
    out_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "reports")
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, f"{feed['date']}.md")
    with open(path, "w", encoding="utf-8") as f:
        f.write(summarize(feed))
    print(path)
    print(open(path, encoding="utf-8").read())


if __name__ == "__main__":
    main()
