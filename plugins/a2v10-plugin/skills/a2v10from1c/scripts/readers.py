"""Читачі імені: чи живий реквізит (правило Ж-5).

Метадані про живість мовчать, маркера в імені може не бути. Ознака — хто його читає:
нуль читань у модулях і жодної прив'язки на формах, або єдине читання в процедурі
оновлення бази, означає «мертвий». Прив'язка на формі — читач-людина: поле вводять і
дивляться, хоч модулі його не чіпають.

    python readers.py --source source/Configuration ІмʼяРеквізиту [ще...] [--out файл]

Шукає за межею слова в модулях (.bsl) і в шляхах даних форм (DataPath у Form.xml). Ім'я
голе, без об'єкта: однойменний реквізит чужого об'єкта теж дає влучання. Це єдиний
скрипт, який ходить у вивантаження, а не в дамп: коду й форм у дампі немає.

ВАЖЛИВО: «мертвий» означає «не читається цією конфігурацією», а не «викинути» — рішення
про перенесення приймає власник. І реквізит, що живе заради друкованого бланка, читача в
модулях не має: спочатку бланки (П-3), потім це правило.
"""

import argparse
import collections
import io
import os
import re
import sys

# `python -I` прибирає теку скрипта з шляхів імпорту; dumplib лежить поруч, тож лише її й повертаємо.
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import dumplib


DATA_PATH = re.compile(r"<DataPath>([^<]*)</DataPath>")


def sources(source):
    """(шлях, чи це форма) — модулі й описи форм."""
    for root, _dirs, files in os.walk(source):
        for name in files:
            if name.endswith(".bsl"):
                yield os.path.join(root, name), False
            elif name == "Form.xml":
                yield os.path.join(root, name), True


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--source", default="source/Configuration")
    ap.add_argument("--context", type=int, default=0, help="скільки рядків показати довкола")
    ap.add_argument("--out")
    ap.add_argument("names", nargs="+")
    args = ap.parse_args()

    patterns = {n: re.compile(r"(?<![A-Za-zА-Яа-яЁё0-9_])" + re.escape(n)
                              + r"(?![A-Za-zА-Яа-яЁё0-9_])", re.IGNORECASE)
                for n in args.names}
    hits = collections.defaultdict(list)
    bound = collections.defaultdict(list)

    for path, form in sources(args.source):
        try:
            text = io.open(path, encoding="utf-8-sig", errors="ignore").read()
        except OSError:
            continue
        for name, pattern in patterns.items():
            if not pattern.search(text):
                continue
            if form:
                for data_path in DATA_PATH.findall(text):
                    if pattern.search(data_path):
                        bound[name].append((path, data_path))
                continue
            for number, line in enumerate(text.splitlines(), 1):
                if pattern.search(line):
                    hits[name].append((path, number, line.strip()))

    lines = []
    for name in args.names:
        found = hits.get(name, [])
        forms = bound.get(name, [])
        lines.append("%s — модулі: входжень %d, файлів %d; форми: прив'язок %d, форм %d"
                     % (name, len(found), len({p for p, _n, _l in found}),
                        len(forms), len({p for p, _d in forms})))
        for path, number, line in found[:args.context or 0]:
            lines.append("    %s:%d  %s" % (path, number, line[:120]))
        for path, data_path in forms[:args.context or 0]:
            lines.append("    %s  %s" % (path, data_path))
        if not found and not forms:
            lines.append("    читачів немає ні в модулях, ні на формах — `?власник` у виключеному"
                         " (спочатку перевірити бланки)")
        elif not found:
            lines.append("    у модулях читачів немає, на формі є — живий: читач людина")
        lines.append("")

    dumplib.report(args.out, "\n".join(lines))


if __name__ == "__main__":
    main()
