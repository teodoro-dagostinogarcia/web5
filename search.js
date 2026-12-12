document.addEventListener("DOMContentLoaded", async function () {
  const form = document.getElementById("site-search-form");
  const input = document.getElementById("site-search-input");
  const results = document.getElementById("search-results");
  const status = document.getElementById("search-status");
  if (!form || !input || !results || !status) return;

  const indexUrl = (document.body.dataset.siteRoot || "") + "search-index.json";
  let index = [];
  let ready = false;
  let failed = false;
  const params = new URLSearchParams(location.search);
  input.value = params.get("q") || "";
  form.addEventListener("submit", function (event) {
    event.preventDefault();
    const q = input.value.trim();
    history.replaceState({}, "", q ? "search.html?q=" + encodeURIComponent(q) : "search.html");
    render(q);
  });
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
      status.textContent = "Search is temporarily unavailable. Please try again later.";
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

    const aliases = { join: "membership", joining: "membership", fees: "fee", booking: "court" };
    const terms = query.split(/\s+/).filter(Boolean);
    const ranked = index.map(function (item) {
      const title = item.title.toLowerCase();
      const text = item.text.toLowerCase();
      const haystack = title + " " + text;
      if (!terms.every(function (term) {
        return haystack.includes(term) || (aliases[term] && haystack.includes(aliases[term]));
      })) return { item, score: 0 };
      let score = 0;
      terms.forEach(function (term) {
        const alternatives = [term, aliases[term]].filter(Boolean);
        if (alternatives.some(function (word) { return title.includes(word); })) score += 12;
        if (alternatives.some(function (word) { return text.includes(word); })) score += 3;
      });
      if (title.includes(query)) score += 20;
      if (!item.archive) score += 2;
      if (!score) score = 1;
      return { item, score };
    }).filter(function (entry) { return entry.score > 0; })
      .sort(function (a, b) { return b.score - a.score || a.item.title.localeCompare(b.item.title); });

    status.textContent = ranked.length > 30
      ? "Showing 30 of " + ranked.length + " results. Refine your search to narrow the results."
      : ranked.length + " result" + (ranked.length === 1 ? "" : "s");
    if (!ranked.length) {
      results.innerHTML = '<p class="no-results">No pages matched your search.</p>';
      return;
    }

    ranked.slice(0, 30).forEach(function (entry) {
      const card = document.createElement("article");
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
      const pos = snippet.toLowerCase().indexOf(terms[0]);
      if (pos > 120) snippet = snippet.slice(pos - 90);
      snippet = snippet.slice(0, 240);
      const highlight = new RegExp("(" + terms.map(function (term) {
        return term.replace(/[.*+?^${}()|[\]\\]/g, "\\$&");
      }).join("|") + ")", "gi");
      snippet.split(highlight).forEach(function (part, position) {
        if (position % 2) {
          const mark = document.createElement("mark");
          mark.textContent = part;
          excerpt.appendChild(mark);
        } else excerpt.appendChild(document.createTextNode(part));
      });
      if (snippet.length >= 240) excerpt.appendChild(document.createTextNode("…"));
      card.append(section, link, excerpt);
      results.appendChild(card);
    });
  }

  render(input.value);
});
