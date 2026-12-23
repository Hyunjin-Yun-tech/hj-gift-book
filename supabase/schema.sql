-- 축의금 조회 · Supabase 설정 (HIS 출석부 프로젝트에 테이블만 추가)
-- 대시보드 → SQL Editor → New query 에 전체를 붙여넣고 Run. 여러 번 실행해도 안전하다.
-- 로그인 없이 링크를 아는 사람은 누구나 "읽기"만 가능. 추가·수정·삭제는 대시보드(SQL Editor)에서만.

-- 1) 축의금 기록 (엑셀 한 줄 = 한 행)
create table if not exists public.gifts (
  id bigint generated always as identity primary key,
  no integer,                        -- 엑셀 번호
  name text not null,                -- 성명 ("홍길동, 김철수"처럼 여러 명일 수 있음)
  amount integer not null default 0, -- 금액(원)
  chk text,                          -- 체크: ㅊ 현장 / ㅇ 계좌이체
  hall integer,                      -- 식장(수)
  cheongmo boolean not null default false, -- 청모
  memo text,                         -- 비고
  created_at timestamptz not null default now()
);
create index if not exists gifts_name_idx on public.gifts (name);
alter table public.gifts enable row level security;

-- 2) 누구나 읽기만 (쓰기 정책 없음 = 앱에서는 못 고침)
drop policy if exists gifts_rw on public.gifts;
drop policy if exists gifts_read on public.gifts;
create policy gifts_read on public.gifts for select to anon, authenticated using (true);

revoke insert, update, delete on public.gifts from anon, authenticated;
grant usage on schema public to anon, authenticated;
grant select on public.gifts to anon, authenticated;
