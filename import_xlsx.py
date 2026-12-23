"""축의금 엑셀 → data/setup-all.sql (스키마 + 데이터, SQL Editor 에 통째로 붙여넣고 Run).
사용: python import_xlsx.py 시트.xlsx
엑셀 머리글: 번호 | 성명 | 체크 | 식장(수) | 금액 (만 원) | 비고 | 청모
다시 실행하면 엑셀에서 온 행만 지우고 새로 넣는다. 앱 '명단 추가'로 들어온 행(no 비어 있음)은 남는다."""
import pathlib, sys
import openpyxl

ROOT = pathlib.Path(__file__).parent
HEAD = {"no": "번호", "name": "성명", "chk": "체크", "hall": "식장", "amount": "금액", "memo": "비고", "cheongmo": "청모"}

def q(v):
    if v is None or v == "":
        return "null"
    if isinstance(v, bool):
        return "true" if v else "false"
    if isinstance(v, int):
        return str(v)
    return "'" + str(v).replace("'", "''") + "'"

def main(path):
    ws = openpyxl.load_workbook(path, data_only=True).worksheets[0]
    heads = [str(c.value or "").strip() for c in ws[1]]
    col = {k: next(i for i, h in enumerate(heads) if h.startswith(v)) for k, v in HEAD.items()}
    rows = []
    for r in ws.iter_rows(min_row=2, values_only=True):
        name = str(r[col["name"]] or "").strip()
        if not name:          # 합계·메모 줄
            continue
        rows.append({
            "no": r[col["no"]],
            "name": name,
            "amount": int(r[col["amount"]] or 0) * 10000,   # 만 원 → 원
            "chk": (r[col["chk"]] or "").strip() or None,
            "hall": r[col["hall"]],
            "cheongmo": str(r[col["cheongmo"]] or "").strip() == "ㅇ",
            "memo": (r[col["memo"]] or "").strip() or None,
        })
    keys = list(rows[0])
    values = ",\n".join("(" + ", ".join(q(x[k]) for k in keys) + ")" for x in rows)
    sql = ((ROOT / "supabase" / "schema.sql").read_text(encoding="utf-8")
           + f"\n-- 3) 데이터 ({len(rows)}건, {pathlib.Path(path).name})\n"
           + "delete from public.gifts where no is not null;  -- 엑셀에서 온 행만 지우고, 앱에서 추가한 행(no 비어 있음)은 남김\n"
           + f"insert into public.gifts ({', '.join(keys)}) values\n{values};\n")
    dst = ROOT / "data" / "setup-all.sql"
    dst.parent.mkdir(exist_ok=True)
    dst.write_text(sql, encoding="utf-8")
    print(f"{dst}: {len(rows)}건, 합계 {sum(x['amount'] for x in rows):,}원")

if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else sys.exit("사용: python import_xlsx.py 시트.xlsx"))
