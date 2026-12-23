(function () {
  "use strict";
  const CHO = "ㄱㄲㄴㄷㄸㄹㅁㅂㅃㅅㅆㅇㅈㅉㅊㅋㅌㅍㅎ";
  const clean = s => s.normalize("NFC").replace(/\s+/g, "");
  const initials = s => s.replace(/[가-힣]/g, c => CHO[Math.floor((c.charCodeAt(0) - 0xAC00) / 588)]);

  // NFD separates a Hangul syllable into its initial, vowel and optional final.
  function distance(a, b) {
    const row = Array.from({ length: b.length + 1 }, (_, i) => i);
    for (let i = 0; i < a.length; i++) {
      let diagonal = row[0];
      row[0] = i + 1;
      for (let j = 1; j <= b.length; j++) {
        const above = row[j];
        row[j] = Math.min(above + 1, row[j - 1] + 1, diagonal + (a[i] === b[j - 1] ? 0 : 1));
        diagonal = above;
      }
    }
    return row[b.length];
  }

  window.suggestNames = function suggestNames(query, names, limit = 5) {
    const q = clean(query).toLowerCase();
    if (!q || !Number.isInteger(limit) || limit < 1) return [];
    const byCho = [...q].every(c => CHO.includes(c));
    const units = q.normalize("NFD");
    const max = units.length >= 6 ? 2 : 1;
    const matches = new Map();
    for (const raw of names) {
      for (const part of raw.replace(/\(.*?\)/g, "").split(/[,·/]/)) {
        const name = clean(part);
        const key = name.toLowerCase();
        if (!key || matches.has(key)) continue;
        let score;
        if (byCho) {
          const cho = initials(key);
          if (!cho.includes(q)) continue;
          score = cho === q ? 0 : cho.startsWith(q) ? 1 : 2;
        } else if (key === q) {
          score = 0;
        } else if (q.length >= 2 && key.slice(1) === q) {
          score = 1;
        } else {
          if (q.length < 2) continue;
          const target = key.normalize("NFD");
          if (Math.abs(target.length - units.length) > max) continue;
          const edits = distance(units, target);
          if (edits > max) continue;
          score = 1 + edits;
        }
        matches.set(key, { name, score });
      }
    }
    return [...matches.values()].sort((a, b) => a.score - b.score || a.name.localeCompare(b.name, "ko"))
      .slice(0, limit).map(match => match.name);
  };
})();
