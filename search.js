document.addEventListener("DOMContentLoaded", async function () {
  const form = document.getElementById("site-search-form");
  const input = document.getElementById("site-search-input");
  const results = document.getElementById("search-results");
  const status = document.getElementById("search-status");
  const scope = document.getElementById("search-scope");
  if (!form || !input || !results || !status) return;

  const indexUrl = (document.body.dataset.siteRoot || "") + "search-index.json";
  let index = [];
  let ready = false;
  let failed = false;
  const params = new URLSearchParams(location.search);
  input.value = params.get("q") || "";
  if (scope) scope.value = params.get("scope") === "current" ? "current" : "all";
  function search() {
    const q = input.value.trim();
    const next = new URLSearchParams();
    if (q) next.set("q", q);
    if (scope && scope.value === "current") next.set("scope", "current");
    const queryString = next.toString(); // URLSearchParams.size is missing in older Safari
    history.replaceState({}, "", location.pathname + (queryString ? "?" + queryString : ""));
    render(q);
  }
  form.addEventListener("submit", function (event) {
    event.preventDefault();
    search();
  });
  if (scope) scope.addEventListener("change", search);
  status.textContent = "Loading search…";
  try {
    const response = await fetch(indexUrl, { cache: "no-store" });
    if (!response.ok) throw new Error("Search index could not be loaded");
    index = await response.json();
    if (!Array.isArray(index) || !index.every(function (item) {
      return item && typeof item.title === "string" && typeof item.text === "string" && typeof item.url === "string";
    })) throw new Error("Invalid search index");
    ready = true;
  } catch (error) {
    failed = true;
  }

  function render(raw) {
    const query = raw.trim().toLowerCase();
    results.innerHTML = "";
    if (failed) {
      status.textContent = "Search is temporarily unavailable. Use the navigation above or the links below to find membership, member resources and contact details.";
      return;
    }
    if (!ready) {
      status.textContent = "Loading search…";
      return;
    }
    if (!query) {
      status.textContent = "Enter a search term to begin.";
      return;
    }

    const aliases = { join: "membership", joining: "membership", fees: "fee", booking: "book", beginners: "beginner", directions: "find", handicaps: "handicap" };
    const stopWords = new Set(["a", "an", "the", "to", "of", "in", "at", "on", "for", "and", "is", "are", "do", "does", "i", "we", "can", "how", "where", "what"]);
    const words = query.match(/[\p{L}\p{N}]+/gu) || [];
    const meaningful = words.filter(function (word) { return !stopWords.has(word); });
    const terms = [...new Set(meaningful.length ? meaningful : words)];
    if (!terms.length) {
      status.textContent = "Try a name or topic, such as membership, Cuppers or court booking.";
      return;
    }
    function matches(text, word) {
      // Match word starts, so “book” finds “booking” without matching “handbook”.
      return new RegExp("(?:^|[^\\p{L}\\p{N}])" + word + (word.length < 3 ? "(?=$|[^\\p{L}\\p{N}])" : ""), "u").test(text);
    }
    const ranked = index.map(function (item) {
      if (scope && scope.value === "current" && item.archive) return { item, score: 0 };
      const title = item.title.toLowerCase();
      const text = item.text.toLowerCase();
      const haystack = title + " " + text;
      if (!terms.every(function (term) {
        return matches(haystack, term) || (aliases[term] && matches(haystack, aliases[term]));
      })) return { item, score: 0 };
      let score = 0;
      terms.forEach(function (term) {
        const alternatives = [term, aliases[term]].filter(Boolean);
        if (alternatives.some(function (word) { return matches(title, word); })) score += 12;
        if (alternatives.some(function (word) { return matches(text, word); })) score += 3;
      });
      if (title.includes(query)) score += 20;
      // Put practical destinations ahead of incidental mentions in long records.
      if (item.url === "members.html" && terms.some(function (term) { return /^(book|booking|court|courts|key)$/.test(term); })) score += 30;
      if (item.url === "oucc/join.html" && terms.some(function (term) { return /^(join|joining|membership|fee|fees)$/.test(term); })) score += 30;
      if (!item.archive) score += 2;
      if (!score) score = 1;
      return { item, score };
    }).filter(function (entry) { return entry.score > 0; })
      .sort(function (a, b) { return b.score - a.score || a.item.title.localeCompare(b.item.title); });

    status.textContent = ranked.length > 30
      ? "Showing 30 of " + ranked.length + " results. Refine your search to narrow the results."
      : ranked.length + " result" + (ranked.length === 1 ? "" : "s");
    if (!ranked.length) {
      results.innerHTML = '<p class="no-results">No pages matched your search. Try fewer words or a broader topic' +
        (scope && scope.value === "current" ? ', or search all pages to include historical records of past players and events.' : '.') + '</p>';
      return;
    }

    ranked.slice(0, 30).forEach(function (entry) {
      const card = document.createElement("article");
      const heading = document.createElement("h2");
      const link = document.createElement("a");
      const excerpt = document.createElement("p");
      const section = document.createElement("p");
      section.className = "result-section";
      section.textContent = (entry.item.section || "OUACC") + (entry.item.archive ? " · Archive" : "");
      card.className = "search-result";
      link.className = "search-result-title";
      link.href = entry.item.url;
      link.textContent = entry.item.title;
      let snippet = entry.item.text;
      const positions = terms.flatMap(function (term) { return [term, aliases[term]].filter(Boolean); })
        .map(function (term) { return snippet.toLowerCase().indexOf(term); }).filter(function (pos) { return pos >= 0; });
      const pos = positions.length ? Math.min(...positions) : 0;
      if (pos > 120) {
        const start = snippet.lastIndexOf(" ", pos - 60);
        snippet = "…" + snippet.slice(Math.max(0, start + 1));
      }
      snippet = snippet.slice(0, 240);
      const highlight = new RegExp("(?<![\\p{L}\\p{N}])(" + terms.map(function (term) {
        return term.replace(/[.*+?^${}()|[\]\\]/g, "\\$&");
      }).join("|") + ")[\\p{L}\\p{N}]*", "giu");
      let cursor = 0;
      for (const match of snippet.matchAll(highlight)) {
          excerpt.appendChild(document.createTextNode(snippet.slice(cursor, match.index)));
          const mark = document.createElement("mark");
          mark.textContent = match[0];
          excerpt.appendChild(mark);
          cursor = match.index + match[0].length;
      }
      excerpt.appendChild(document.createTextNode(snippet.slice(cursor)));
      if (snippet.length >= 240) excerpt.appendChild(document.createTextNode("…"));
      heading.appendChild(link);
      card.append(section, heading, excerpt);
      results.appendChild(card);
    });
  }

  render(input.value);
});
