"""script.txt + readings.tsv → voice.txt (текст для синтезу).  python voice_text.py <папка епізоду>
Довші заміни йдуть першими, коми всередині чисел прибираються, порожній рядок = пауза між главами."""
import sys, re, pathlib
from numbers_ja import convert
E = pathlib.Path(sys.argv[1]); s = (E / "script.txt").read_text(encoding="utf-8")
R = sorted((l.split("\t") for l in (E / "readings.tsv").read_text(encoding="utf-8").splitlines() if "\t" in l), key=lambda r: -len(r[0]))
bad = [a for a, _ in R if a not in s]; used = {}
# спершу мітки, щоб заміна не потрапила всередину іншої
for i, (a, b) in enumerate(R): used[a] = s.count(a); s = s.replace(a, chr(0xE000 + i))
for i, (a, b) in enumerate(R): s = s.replace(chr(0xE000 + i), b)
s = re.sub(r"(?<=\d),(?=\d{3})", "", s); s = re.sub(r"^#.*\n", "", s, flags=re.M)
s = convert(s)
(E / "voice.txt").write_text(s.strip() + "\n", encoding="utf-8", newline="\n")
print("знаків", len(s), "| нема в сценарії:", bad, "| лишилось латиною:", sorted(set(re.findall(r"[A-Za-z][\w-]*", s))), "| усього замін:", sum(used.values()))
