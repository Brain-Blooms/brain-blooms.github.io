/* Site-wide: theme, text size, and the home page (today's games, streak, filters). */
(function () {
  "use strict";
  var root = document.documentElement;
  function get(k) { try { return localStorage.getItem(k); } catch (e) { return null; } }
  function set(k, v) { try { localStorage.setItem(k, v); } catch (e) {} }

  if (get("bb.theme")) root.setAttribute("data-theme", get("bb.theme"));
  if (get("bb.size")) root.setAttribute("data-size", get("bb.size"));

  var t = document.getElementById("theme-btn");
  if (t) t.addEventListener("click", function () {
    var n = root.getAttribute("data-theme") === "dark" ? "light" : "dark";
    root.setAttribute("data-theme", n); set("bb.theme", n);
  });
  var s = document.getElementById("size-btn");
  if (s) s.addEventListener("click", function () {
    var n = root.getAttribute("data-size") === "large" ? "normal" : "large";
    root.setAttribute("data-size", n); set("bb.size", n);
  });

  var home = document.getElementById("home-data");
  if (!home) return;
  var games = JSON.parse(home.textContent);
  var data = {};
  try { data = JSON.parse(localStorage.getItem("bloom.v1")) || {}; } catch (e) {}
  var days = data.days || {};

  function dstr(d) { return d.getFullYear() + "-" + ("0" + (d.getMonth() + 1)).slice(-2) + "-" + ("0" + d.getDate()).slice(-2); }
  var played = {};
  Object.keys(days).forEach(function (k) { Object.keys(days[k]).forEach(function (g) { played[g] = true; }); });

  // streak: consecutive days up to today (or yesterday) with at least one round
  var streak = 0, d = new Date();
  if (!days[dstr(d)]) d.setDate(d.getDate() - 1);
  while (days[dstr(d)]) { streak++; d.setDate(d.getDate() - 1); }
  // this week: days played and skills covered in the last 7 days
  var weekDays = 0, skills = {}, bySlug = {};
  games.forEach(function (g) { bySlug[g.slug] = g; });
  for (var i = 0; i < 7; i++) {
    var x = new Date(); x.setDate(x.getDate() - i);
    var rec = days[dstr(x)];
    if (rec) { weekDays++; Object.keys(rec).forEach(function (sl) { if (bySlug[sl]) skills[bySlug[sl].skill] = true; }); }
  }
  var el = document.getElementById("stat-streak"); if (el) el.textContent = streak + (streak === 1 ? " day streak" : " day streak");
  el = document.getElementById("stat-week"); if (el) el.textContent = weekDays + " of the last 7 days played";
  document.querySelectorAll("[data-skill-pill]").forEach(function (p) {
    if (skills[p.getAttribute("data-skill-pill")]) p.classList.add("on");
  });
  document.querySelectorAll("[data-slug]").forEach(function (c) {
    if (played[c.getAttribute("data-slug")]) { var b = c.querySelector(".badge-done"); if (b) b.hidden = false; }
  });

  // today's three: different skills, same picks all day (seeded by the date)
  var seed = 0, ds = dstr(new Date());
  for (var j = 0; j < ds.length; j++) seed = (seed * 31 + ds.charCodeAt(j)) % 100003;
  var bySkill = {};
  games.forEach(function (g) { (bySkill[g.skill] = bySkill[g.skill] || []).push(g); });
  var names = Object.keys(bySkill).sort();
  var picks = [];
  for (var k = 0; k < names.length && picks.length < 3; k++) {
    var sk = names[(seed + k) % names.length], list = bySkill[sk];
    picks.push(list[(seed + k) % list.length]);
  }
  var box = document.getElementById("today-list");
  if (box) {
    picks.forEach(function (g) {
      var card = document.querySelector('#all-games [data-slug="' + g.slug + '"]');
      if (card) box.appendChild(card.cloneNode(true));
    });
  }

  // skill filter
  document.querySelectorAll(".chip[data-filter]").forEach(function (c) {
    c.addEventListener("click", function () {
      document.querySelectorAll(".chip[data-filter]").forEach(function (o) { o.setAttribute("aria-pressed", o === c ? "true" : "false"); });
      var f = c.getAttribute("data-filter");
      document.querySelectorAll("#all-games [data-slug]").forEach(function (g) {
        g.hidden = !(f === "all" || g.getAttribute("data-skill") === f);
      });
    });
  });
})();
