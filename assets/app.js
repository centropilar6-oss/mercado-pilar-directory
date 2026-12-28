/* Pilar — viveros PR. Vanilla JS, no dependencies. */
(() => {
  const DATA = (window.VIVEROS || []).map((r) => ({
    n: r.n || "",
    m: r.m || "",
    p: r.p || "",
    a: r.a || "",
    h: r.h || "",
    ig: r.ig || "",
    c: r.c || "",
  }));

  const $ = (s, el = document) => el.querySelector(s);
  const el = (tag, cls, html) => {
    const n = document.createElement(tag);
    if (cls) n.className = cls;
    if (html != null) n.innerHTML = html;
    return n;
  };
  const esc = (s) =>
    String(s == null ? "" : s).replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
  const norm = (s) => (s || "").toLowerCase().normalize("NFD").replace(/[\u0300-\u036f]/g, "");
  const digits = (s) => (s || "").replace(/\D/g, "");
  const byMuni = (a, b) => a.localeCompare(b, "es");

  const state = { q: "", muni: "", cats: new Set(), telOnly: false, sort: "muni" };

  /* ---------- stats ---------- */
  const munis = [...new Set(DATA.map((d) => d.m).filter(Boolean))].sort(byMuni);
  const withPhone = DATA.filter((d) => d.p).length;
  $("#statTotal").textContent = DATA.length;
  $("#statMunis").textContent = munis.length;
  $("#statPhones").textContent = withPhone;
  // Header note stays in sync with the data (never a hard-coded count)
  const hT = $("#headerTotal");
  const hM = $("#headerMunis");
  if (hT) hT.textContent = `${DATA.length} ${DATA.length === 1 ? "vivero" : "viveros"}`;
  if (hM) hM.textContent = munis.length;

  /* ---------- municipio select ---------- */
  const muniSel = $("#muni");
  muniSel.appendChild(new Option("Todos los municipios", ""));
  const counts = DATA.reduce((acc, d) => ((acc[d.m] = (acc[d.m] || 0) + 1), acc), {});
  munis.forEach((m) => muniSel.appendChild(new Option(`${m} (${counts[m]})`, m)));

  /* ---------- category chips ---------- */
  const catList = [...new Set(DATA.flatMap((d) => d.c.split(",").map((s) => s.trim()).filter(Boolean)))].sort(byMuni);
  const catWrap = $("#cats");
  catList.forEach((cat) => {
    const b = el("button", "chip", esc(cat));
    b.type = "button";
    b.setAttribute("aria-pressed", "false");
    b.addEventListener("click", () => {
      state.cats.has(cat) ? state.cats.delete(cat) : state.cats.add(cat);
      b.setAttribute("aria-pressed", String(state.cats.has(cat)));
      render();
    });
    catWrap.appendChild(b);
  });
  if (!catList.length) catWrap.remove();

  /* ---------- helpers ---------- */
  const matches = (d) => {
    if (state.muni && d.m !== state.muni) return false;
    if (state.telOnly && !d.p) return false;
    if (state.cats.size) {
      const have = new Set(d.c.split(",").map((s) => s.trim()).filter(Boolean));
      for (const c of state.cats) if (!have.has(c)) return false;
    }
    const q = norm(state.q.trim());
    if (!q) return true;
    const dq = digits(q);
    return (
      norm(d.n).includes(q) ||
      norm(d.m).includes(q) ||
      norm(d.c).includes(q) ||
      (dq.length > 0 && digits(d.p).includes(dq))
    );
  };

  const card = (d) => {
    const t = el("article", "card");
    t.tabIndex = 0;
    t.setAttribute("role", "button");
    t.setAttribute("aria-label", `${d.n}, ${d.m || "Puerto Rico"}. Ver detalles`);
    const tags = d.c
      .split(",")
      .map((s) => s.trim())
      .filter(Boolean)
      .map((s) => `<span class="tag">${esc(s)}</span>`)
      .join("");
    t.innerHTML = `
      <h3>${esc(d.n)}</h3>
      <div class="place">${esc(d.m || "Puerto Rico")}</div>
      ${d.a ? `<div class="addr">${esc(d.a)}</div>` : ""}
      ${d.h ? `<div class="hours">${esc(d.h)}</div>` : ""}
      <div class="tel-row">
        ${d.p ? `<span class="tel">${esc(d.p)}</span>` : `<span class="tel missing">Sin teléfono</span>`}
      </div>
      ${tags ? `<div class="card-foot">${tags}</div>` : ""}
      ${d.ig ? `<div class="card-foot"><span class="mini">Instagram</span></div>` : ""}
    `;
    const open = () => openSheet(d, t);
    t.addEventListener("click", open);
    t.addEventListener("keydown", (e) => {
      if (e.repeat) return;
      if (e.key === "Enter" || e.key === " ") {
        e.preventDefault();
        open();
      }
    });
    return t;
  };

  /* ---------- render ---------- */
  const results = $("#results");
  const countEl = $("#resultCount");
  const resetBtn = $("#reset");

  function render() {
    const list = DATA.filter(matches);
    const dirty = state.q || state.muni || state.cats.size || state.telOnly;
    resetBtn.hidden = !dirty;
    countEl.innerHTML = `<b>${list.length}</b> ${list.length === 1 ? "vivero" : "viveros"}${
      dirty ? ` de ${DATA.length}` : ""
    }`;

    results.innerHTML = "";
    if (!list.length) {
      results.appendChild(
        el(
          "div",
          "empty",
          `<b>Nada con ese filtro</b>Prueba con otro municipio, otra categoría o borra la búsqueda.`
        )
      );
      return;
    }

    if (state.sort === "muni") {
      const groups = list.reduce((acc, d) => {
        const k = d.m || "Sin municipio";
        (acc[k] = acc[k] || []).push(d);
        return acc;
      }, {});
      Object.keys(groups)
        .sort(byMuni)
        .forEach((m) => {
          const block = el("section", "muni-block");
          const head = el(
            "div",
            "muni-head",
            `<h2>${esc(m)}</h2><span>${groups[m].length} ${groups[m].length === 1 ? "vivero" : "viveros"}</span>`
          );
          const grid = el("div", "grid");
          groups[m]
            .sort((a, b) => a.n.localeCompare(b.n, "es"))
            .forEach((d) => grid.appendChild(card(d)));
          block.append(head, grid);
          results.appendChild(block);
        });
    } else {
      const sorted = [...list].sort((a, b) => {
        if (state.sort === "phone") {
          const pa = a.p ? 0 : 1;
          const pb = b.p ? 0 : 1;
          if (pa !== pb) return pa - pb;
        }
        return a.n.localeCompare(b.n, "es");
      });
      const grid = el("div", "grid");
      sorted.forEach((d) => grid.appendChild(card(d)));
      results.appendChild(grid);
    }
  }

  /* ---------- sheet ---------- */
  const sheet = $("#sheet");
  let lastTrigger = null;
  const mapsUrl = (d) =>
    `https://www.google.com/maps/search/?api=1&query=${encodeURIComponent(`${d.n} ${d.m} Puerto Rico`)}`;
  const igUrl = (s) => {
    const v = (s || "").trim();
    if (!v) return "";
    if (/^https?:\/\//i.test(v)) return v;
    return `https://www.instagram.com/${v.replace(/^@/, "").replace(/^(?:www\.)?instagram\.com\//i, "")}`;
  };

  function openSheet(d, triggerEl) {
    lastTrigger = triggerEl || document.activeElement;
    $("#sheetName").textContent = d.n;
    $("#sheetPlace").textContent = [d.m, d.a].filter(Boolean).join(" · ") || "Puerto Rico";
    $("#sheetPhone").innerHTML = d.p ? `<a href="tel:${digits(d.p)}">${esc(d.p)}</a>` : "Sin teléfono";
    $("#sheetAddr").textContent = d.a || "—";
    $("#sheetHours").textContent = d.h || "—";
    $("#sheetCats").textContent = d.c || "—";

    const actions = $("#sheetActions");
    actions.innerHTML = "";
    if (d.p)
      actions.appendChild(
        Object.assign(el("a", "btn primary", "Llamar"), { href: `tel:${digits(d.p)}` })
      );
    actions.appendChild(
      Object.assign(el("a", "btn", "Cómo llegar"), { href: mapsUrl(d), target: "_blank", rel: "noopener noreferrer" })
    );
    const ig = igUrl(d.ig);
    if (ig)
      actions.appendChild(
        Object.assign(el("a", "btn", "Instagram"), { href: ig, target: "_blank", rel: "noopener noreferrer" })
      );
    if (d.p) {
      const copy = el("button", "btn", "Copiar teléfono");
      copy.type = "button";
      copy.addEventListener("click", async () => {
        let ok = false;
        try {
          if (navigator.clipboard && navigator.clipboard.writeText) {
            await navigator.clipboard.writeText(d.p);
            ok = true;
          }
        } catch {}
        if (!ok) {
          try {
            const ta = document.createElement("textarea");
            ta.value = d.p;
            ta.setAttribute("readonly", "");
            ta.style.position = "fixed";
            ta.style.opacity = "0";
            sheet.appendChild(ta);
            ta.select();
            ok = document.execCommand("copy");
            ta.remove();
          } catch {}
        }
        copy.textContent = ok ? "Copiado ✓" : "No se pudo copiar";
        setTimeout(() => (copy.textContent = "Copiar teléfono"), 1600);
      });
      actions.appendChild(copy);
    }

    sheet.showModal();
  }

  $("#sheetClose").addEventListener("click", () => sheet.close());
  sheet.addEventListener("click", (e) => {
    if (e.target === sheet) sheet.close();
  });
  sheet.addEventListener("close", () => {
    if (lastTrigger && typeof lastTrigger.focus === "function" && lastTrigger.isConnected) {
      lastTrigger.focus();
    }
    lastTrigger = null;
  });

  /* ---------- listeners ---------- */
  $("#q").addEventListener("input", (e) => {
    state.q = e.target.value;
    render();
  });
  muniSel.addEventListener("change", (e) => {
    state.muni = e.target.value;
    render();
  });
  $("#sort").addEventListener("change", (e) => {
    state.sort = e.target.value;
    render();
  });
  $("#telOnly").addEventListener("change", (e) => {
    state.telOnly = e.target.checked;
    render();
  });
  resetBtn.addEventListener("click", () => {
    state.q = "";
    state.muni = "";
    state.cats.clear();
    state.telOnly = false;
    $("#q").value = "";
    muniSel.value = "";
    $("#telOnly").checked = false;
    document.querySelectorAll(".chip").forEach((c) => c.setAttribute("aria-pressed", "false"));
    render();
  });

  render();
})();
