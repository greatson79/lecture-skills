# Step 0: package-skill

## 읽어야 할 파일

- `/CLAUDE.md`
- `skill/SKILL.md`
- `skill/README.md`

## 작업

`skill/` 폴더를 배포 가능한 zip 패키지로 압축한다.

### 생성할 파일

1. `dist/` 폴더 생성
2. 아래 Python 스크립트로 패키징:

```python
import zipfile, hashlib, datetime
from pathlib import Path

root = Path('skill')
exclude = {'.DS_Store', '__pycache__', '.pyc', '.gitkeep'}
date_str = datetime.date.today().strftime('%Y-%m-%d')
zip_name = f'dist/lecture-design-v2-modular-{date_str}.zip'

manifest_lines = []
with zipfile.ZipFile(zip_name, 'w', zipfile.ZIP_DEFLATED) as zf:
    for f in sorted(root.rglob('*')):
        if f.is_file() and not any(ex in str(f) for ex in exclude):
            zf.write(f, f.relative_to(root.parent))
            md5 = hashlib.md5(f.read_bytes()).hexdigest()
            manifest_lines.append(f'{md5}  {f.relative_to(root.parent)}')

# MANIFEST.txt 추가
manifest = '\n'.join(manifest_lines)
with zipfile.ZipFile(zip_name, 'a') as zf:
    zf.writestr('MANIFEST.txt', manifest)
```

## Acceptance Criteria

```bash
# zip 파일 존재
ls dist/lecture-design-v2-modular-*.zip

# 압축 해제 시 핵심 파일 존재
python3 -c "
import zipfile, glob
zips = glob.glob('dist/lecture-design-v2-modular-*.zip')
assert zips, 'zip 없음'
with zipfile.ZipFile(zips[0]) as zf:
    names = zf.namelist()
    assert any('SKILL.md' in n for n in names), 'SKILL.md 없음'
    assert any('schema.yml' in n for n in names), 'schema.yml 없음'
    assert any('phase-a-intake' in n for n in names), 'phase-a-intake 없음'
    assert any('phase-h-deliver' in n for n in names), 'phase-h-deliver 없음'
    assert 'MANIFEST.txt' in names, 'MANIFEST.txt 없음'
    print(f'OK — {len(names)}개 파일 패키징')
"
```

## 검증 절차

1. AC exit 0
2. `phases/5-deploy/index.json` 업데이트:
   - 성공 → `"status": "completed"`, `"summary": "dist/ 패키지 생성 완료"`
   - 3회 실패 → `"status": "error"` + error_message
