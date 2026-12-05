// Theme toggle, copy buttons, sortable + filterable tables, chart tooltips. No dependencies.
(function () {
  // Light/dark toggle; the initial theme is set by the inline script in <head>
  var themeToggle = document.getElementById("theme-toggle");
  if (themeToggle) {
    themeToggle.addEventListener("click", function () {
      var root = document.documentElement;
      var next = root.getAttribute("data-theme") === "dark" ? "light" : "dark";
      root.setAttribute("data-theme", next);
      try { localStorage.setItem("theme", next); } catch (err) {}
    });
  }

  // Copy feed URL
  document.querySelectorAll("button.copy").forEach(function (b) {
    b.addEventListener("click", function () {
      navigator.clipboard.writeText(b.dataset.copy).then(function () {
        b.textContent = "Copied"; b.classList.add("done");
        setTimeout(function () { b.textContent = "Copy"; b.classList.remove("done"); }, 1500);
      });
    });
  });

  // Sortable tables: click a header to sort; numbers and ISO dates sort by data-sort.
  document.querySelectorAll("table.sortable").forEach(function (table) {
    var heads = Array.prototype.slice.call(table.querySelectorAll("thead th"));
    function sortBy(idx, dir) {
      var th = heads[idx], type = th.dataset.type, body = table.tBodies[0];
      var rows = Array.prototype.slice.call(body.rows);
      rows.sort(function (a, b) {
        var x = a.cells[idx].dataset.sort || "", y = b.cells[idx].dataset.sort || "";
        if (type === "num") { x = parseFloat(x) || 0; y = parseFloat(y) || 0; }
        var r = x < y ? -1 : x > y ? 1 : 0;
        return dir === "ascending" ? r : -r;
      });
      rows.forEach(function (r) { body.appendChild(r); });
      heads.forEach(function (h) { h.removeAttribute("aria-sort"); });
      th.setAttribute("aria-sort", dir);
    }
    heads.forEach(function (th, idx) {
      var btn = th.querySelector("button");
      if (!btn) return;
      btn.addEventListener("click", function () {
        var cur = th.getAttribute("aria-sort");
        var dir = cur === "descending" ? "ascending" : cur === "ascending" ? "descending"
          : (th.dataset.type === "text" && idx === 0 ? "ascending" : "descending");
        sortBy(idx, dir);
      });
    });
    var initial = heads.findIndex(function (h) { return h.getAttribute("aria-sort"); });
    if (initial >= 0) sortBy(initial, heads[initial].getAttribute("aria-sort"));
  });

  // Filter box
  document.querySelectorAll("input.filter").forEach(function (input) {
    var table = document.querySelector(input.dataset.filter);
    if (!table) return;
    input.addEventListener("input", function () {
      var q = input.value.trim().toLowerCase();
      Array.prototype.forEach.call(table.tBodies[0].rows, function (r) {
        r.hidden = q && r.dataset.search.indexOf(q) === -1;
      });
    });
  });

  // Chart tooltips (hover and keyboard focus)
  var tip = document.querySelector(".tooltip");
  function show(el) {
    var r = el.getBoundingClientRect();
    tip.textContent = el.dataset.tip;
    tip.style.left = r.left + r.width / 2 + "px";
    tip.style.top = r.top + 8 + "px";
    tip.hidden = false;
  }
  function hide() { tip.hidden = true; }
  document.querySelectorAll(".chart .hit").forEach(function (el) {
    el.addEventListener("mouseenter", function () { show(el); });
    el.addEventListener("focus", function () { show(el); });
    el.addEventListener("mouseleave", hide);
    el.addEventListener("blur", hide);
  });
  window.addEventListener("scroll", hide, { passive: true });

  // Join page: the invite link is only decoded after the question is answered.
  var join = document.querySelector(".join[data-invite]");
  if (join) {
    var key = "d365bc-feeds";
    var form = document.getElementById("join-form");
    form.addEventListener("submit", function (ev) {
      ev.preventDefault();
      if (!form.answer.value.trim()) return;
      var raw = atob(join.dataset.invite), bytes = new Uint8Array(raw.length);
      for (var i = 0; i < raw.length; i++) bytes[i] = raw.charCodeAt(i) ^ key.charCodeAt(i % key.length);
      var data = JSON.parse(new TextDecoder().decode(bytes));
      document.getElementById("join-link").href = data.link;
      form.hidden = true;
      var result = document.getElementById("join-result");
      result.hidden = false;
      result.querySelector("a").focus();
    });
  }
})();
