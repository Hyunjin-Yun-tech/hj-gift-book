const test = require("node:test");
const assert = require("node:assert/strict");
const { readFileSync } = require("node:fs");
const { runInNewContext } = require("node:vm");

const window = {};
runInNewContext(readFileSync(require.resolve("../docs/suggest.js"), "utf8"), { window });
const suggest = (...args) => Array.from(window.suggestNames(...args));

test("여러 명과 괄호를 분리하고 공백·중복을 제거한다", () => {
  const names = Object.freeze(["김 하늘 (친구), 박노을", "김하늘·최초록/오구름"]);
  assert.deepEqual(suggest("김하늘".normalize("NFD"), names), ["김하늘"]);
  assert.deepEqual(suggest("노 을", names), ["박노을"]);
  assert.deepEqual(suggest("ㅇㄱㄹ", names), ["오구름"]);
  assert.deepEqual(suggest("친구", names), []);
});

test("초성 전체 일치 우선, 중간 초성 검색과 개수 제한", () => {
  const names = ["가김하늘", "김하늘빛", "김하늘", "김호랑"];
  assert.deepEqual(suggest("ㄱ ㅎ ㄴ", names, 2), ["김하늘", "김하늘빛"]);
  assert.deepEqual(suggest("ㅎㄴ", ["김하늘"]), ["김하늘"]);
});

test("자모 변경이 적은 순으로 추천하고 먼 이름은 제외한다", () => {
  assert.deepEqual(suggest("김하늘", ["김하놀", "박바다", "김허놀", "김하늘"]), ["김하늘", "김하놀", "김허놀"]);
  assert.deepEqual(suggest("김하느", ["김하늘"]), ["김하늘"]);
  assert.deepEqual(suggest("김한늘", ["김하늘"]), ["김하늘"]);
});

test("빈 검색과 잘못된 제한은 비우고 기본 추천은 5개까지 표시한다", () => {
  const names = ["김하늘", "강하늘", "최하늘", "윤하늘", "박하늘", "정하늘"];
  assert.deepEqual(suggest("  ", names), []);
  assert.deepEqual(suggest("하늘", names, 0), []);
  assert.equal(suggest("하늘", names).length, 5);
});
