"""Generate a reproducible electricity billing case study. Python 3.10+."""
import csv
import json
import random
import sqlite3
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SCHEMA = """
CREATE TABLE contracts(contract TEXT PRIMARY KEY, tariff TEXT NOT NULL,
                       base_ct INTEGER NOT NULL, rate_ct INTEGER NOT NULL);
CREATE TABLE readings(contract TEXT, month TEXT, kwh INTEGER,
                      PRIMARY KEY(contract, month));
CREATE TABLE invoices(id TEXT PRIMARY KEY, contract TEXT, month TEXT, billed INTEGER NOT NULL);
"""


def simulate(seed=73):
    rng = random.Random(seed)
    contracts, readings, invoices = [], [], []
    for n in range(1, 401):
        key = f'V{n:04d}'
        tariff, base, rate = rng.choice([('Basis', 900, 34), ('Plus', 1500, 30)])
        contracts.append((key, tariff, base, rate))
        for m in range(1, 13):
            month = f'2025-{m:02d}'
            usage = rng.randint(55, 460) + (80 if m in (1, 2, 12) else 0)
            amount = base + rate * usage
            fault = rng.randrange(100)
            if fault != 0:
                readings.append((key, month, -usage if fault == 1 else usage))
            if fault in (2, 3, 4):
                amount += rng.randint(100, 5500) * (-1 if fault == 2 else 1)
            for _ in range(2 if fault == 5 else 1):
                invoices.append((f'R{len(invoices)+1:05d}', 'X'+key if fault == 6 else key,
                                 month, amount))
    return contracts, readings, invoices


def audit(contracts, readings, invoices):
    db = sqlite3.connect(':memory:')
    db.row_factory = sqlite3.Row
    try:
        db.executescript(SCHEMA)
        db.executemany('INSERT INTO contracts VALUES (?,?,?,?)', contracts)
        db.executemany('INSERT INTO readings VALUES (?,?,?)', readings)
        db.executemany('INSERT INTO invoices VALUES (?,?,?,?)', invoices)
        return [dict(row) for row in db.execute((ROOT/'audit.sql').read_text(encoding='utf8'))]
    finally:
        db.close()


def build():
    rows = audit(*simulate())
    issues = [r for r in rows if r['reason'] != 'OK']
    with (ROOT/'cases.csv').open('w', newline='', encoding='utf8') as out:
        writer = csv.DictWriter(out, fieldnames=issues[0], delimiter=';')
        writer.writeheader()
        writer.writerows(issues)
    template = (ROOT/'dashboard.template').read_text(encoding='utf8')
    data = json.dumps(issues, separators=(',', ':')).replace('<', r'\u003c')
    (ROOT/'dashboard.html').write_text(template.replace('__ROWS__', data)
                                      .replace('__TOTAL__', str(len(rows))), encoding='utf8')
    from collections import Counter
    print(len(rows), len(issues), Counter(r['reason'] for r in rows))
    print(sum(max(0, r['delta'] or 0) for r in rows),
          sum(min(0, r['delta'] or 0) for r in rows), issues[0])


if __name__ == '__main__':
    build()
