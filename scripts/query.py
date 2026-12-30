import argparse
import json
from pathlib import Path

DATA = Path(__file__).resolve().parents[1] / 'assets'


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('mode', choices=['item', 'hero', 'find'])
    parser.add_argument('names', nargs='+')
    parser.add_argument('--terms', action='store_true')
    parser.add_argument('--skill')
    parser.add_argument('--limit', type=int, default=12)
    args = parser.parse_args()
    version = json.loads((DATA / 'version.json').read_text(encoding='utf8'))
    print('快照', version['snapshot'], *(('游戏版本', version['patch']) if version.get('patch') else ()))
    kinds = ['item', 'hero'] if args.mode == 'find' else [args.mode]
    records = []
    for kind in kinds:
        path = DATA / ('items.jsonl' if kind == 'item' else 'heroes.jsonl')
        for line in path.read_text(encoding='utf8').splitlines():
            records.append((kind, json.loads(line), line))
    for name in args.names:
        if args.mode == 'find':
            found = [kind + ':' + row['name'] for kind, row, text in records if name in text]
            print(name, len(found), found[:max(1, args.limit)])
            continue
        hits = [row for _, row, _ in records if name in (row['name'], row['id'])]
        if len(hits) != 1:
            print(name, '请核对名称或ID', [(row['id'], row['name']) for _, row, _ in records if name in row['name']][:12])
            continue
        record = hits[0].copy()
        if args.mode == 'hero':
            if args.skill:
                record['skills'] = [skill for skill in record['skills'] if args.skill in skill['name']]
                if not record['skills']:
                    print(name, '未匹配技能', args.skill)
                    continue
            if args.terms:
                slots = {skill['ordinal'] for skill in record['skills']}
                record['terms'] = [term for term in record['terms'] if term['ordinal'] in slots]
            else:
                record.pop('terms')
        print(json.dumps(record, ensure_ascii=False, separators=(',', ':')))


if __name__ == '__main__':
    main()
