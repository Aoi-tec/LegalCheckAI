"""Static packaging and protocol checks. These do not test live model behavior."""
from pathlib import Path
import re, subprocess, sys
p=Path(__file__).resolve().parents[1]
subprocess.run([sys.executable, str(p/'tools/build.py'), '--check'],check=True)
s=(p/'dist/review-ja.md').read_text(encoding='utf-8')
rules=['Only the chair communicates','Never search, retrieve or use past chats',
       'Do not repeat a question','Invalidate the current run ID','Reject late results',
       'Do not auto-resume','new file defaults to a new chat','Work in English',
       'swapping the requester designation','Freeze findings before drafting',
       'legitimate interests','Keep clean external copy separate','法令未照合',
       'otherwise 5','Never count roles as actual agents']
for rule in rules:
    if rule not in s: raise SystemExit('Missing rule: '+rule)
if re.findall(r'^# Team (\d+)',s,re.M)!=['3','5','7']: raise SystemExit('Team mismatch')
if any(x in s for x in ['case.txt','expected.txt','架空の業務委託契約案','6万円差']): raise SystemExit('Fixture leak')
print('OK',len(rules),'protocol markers, routing, fixture isolation')
entry=(p/'README.md').read_text(encoding='utf-8')
for phrase in ('START HERE','文書審査室｜受付','ZIPだけ','すでに書類','自社はB社','書類だけなら標準','担当指示'):
    if phrase not in entry.split('<!-- ENTRY -->')[0]: raise SystemExit(phrase)
print('OK startup text')
for marker in ['誰に有利か・理由','行為上の問題・根拠','自社の対応',
               '自社の主張／先方の主張','このままの送付は非推奨',
               'Unsigned incoming draft','Already signed','authorship reversed',
               '発生事実未確認','Forwarding does not establish authorship']:
    if marker not in s.split('# Team 3')[0]:
        raise SystemExit('Missing shared decision rule: '+marker)
print('OK shared party, responsibility and drafting rules')
