"""Превращает tools/polymers.csv (UTF-8) в data_extra.js.
Запуск из папки polymer-handbook:  python3 tools/csv_to_data.py
Если id уже есть в data.js — пустые поля там дополняются из таблицы, дубль не создаётся."""
import csv, json, re, subprocess
ALIAS = {"hdpe": "pend", "ldpe": "pevd", "nr": "nk"}      # то же вещество под другим id
RENAME = {"pu": "pua"}                                     # в таблице pu — полимочевина, а не полиуретаны
rows = list(csv.DictReader(open("tools/polymers.csv", encoding="utf-8-sig")))
try:
    old = json.loads(subprocess.check_output(["node", "-e",
        "global.window={};require('./data.js');console.log(JSON.stringify(window.POLYMERS.map(p=>p.id)))"]))
except Exception:
    old = []
add, patch, seen = [], {}, set()
for r in rows:
    r = {k: v.strip() for k, v in r.items() if k and v and v.strip()}
    if not re.fullmatch(r"[A-Za-z0-9_-]+", r.get("id", "")) or r["id"] in seen:
        print("Пропуск строки:", r.get("id")); continue
    seen.add(r["id"]); rid = r["id"]
    r["id"] = RENAME.get(rid, rid)
    target = ALIAS.get(rid, r["id"] if r["id"] in old else None)
    if target: patch[target] = {k: v for k, v in r.items() if k != "id"}
    else: add.append(r)
js = ("(function(){var P=window.POLYMERS=window.POLYMERS||[];\nvar patch=" + json.dumps(patch, ensure_ascii=False) +
      ";\nvar add=" + json.dumps(add, ensure_ascii=False, indent=0) +
      ";\nP.forEach(function(p){var x=patch[p.id];if(x)for(var k in x)if(!p[k]||p[k]==='—')p[k]=x[k]});\n"
      "add.forEach(function(a){if(!P.some(function(p){return p.id===a.id}))P.push(a)});})();\n")
open("data_extra.js", "w", encoding="utf-8").write(js)
print("Новых записей:", len(add), "| дополнено существующих:", len(patch))
