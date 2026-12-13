/* BrainBloom engine: shared by every game. Keeps progress only in this browser. */
(function () {
  "use strict";
  var KEY = "bloom.v1";
  var MAX_LEVEL = 10;

  function load() {
    try { return JSON.parse(localStorage.getItem(KEY)) || {}; } catch (e) { return {}; }
  }
  function save(d) {
    try { localStorage.setItem(KEY, JSON.stringify(d)); } catch (e) { /* private mode: keep playing */ }
  }
  function today() {
    var d = new Date();
    return d.getFullYear() + "-" + ("0" + (d.getMonth() + 1)).slice(-2) + "-" + ("0" + d.getDate()).slice(-2);
  }

  var Bloom = {
    MAX_LEVEL: MAX_LEVEL,
    today: today,
    data: load,
    saveData: save,

    /* ---------- small helpers for game code ---------- */
    el: function (tag, attrs, kids) {
      var n = document.createElement(tag);
      attrs = attrs || {};
      Object.keys(attrs).forEach(function (k) {
        if (k === "class") n.className = attrs[k];
        else if (k === "text") n.textContent = attrs[k];
        else if (k.slice(0, 2) === "on") n.addEventListener(k.slice(2), attrs[k]);
        else n.setAttribute(k, attrs[k]);
      });
      (kids || []).forEach(function (c) { n.appendChild(typeof c === "string" ? document.createTextNode(c) : c); });
      return n;
    },
    rand: function (a, b) { return a + Math.floor(Math.random() * (b - a + 1)); },
    pick: function (arr) { return arr[Math.floor(Math.random() * arr.length)]; },
    shuffle: function (arr) {
      var a = arr.slice();
      for (var i = a.length - 1; i > 0; i--) {
        var j = Math.floor(Math.random() * (i + 1)), t = a[i]; a[i] = a[j]; a[j] = t;
      }
      return a;
    },
    sleep: function (ms) { return new Promise(function (r) { setTimeout(r, ms); }); },
    say: function (text) {
      var s = document.getElementById("bb-status");
      if (s) s.textContent = text;
    },

    /* ---------- levels ---------- */
    getLevel: function (slug) {
      var d = load();
      return Math.min(MAX_LEVEL, Math.max(1, ((d.levels || {})[slug]) || 1));
    },

    /* Register a game. fn(round) builds the round inside round.root.
       round = { root, level, end(won, note), say(text) }
       opts.auto(round): plays the round to a WIN by clicking real controls (used by the smoke test). */
    game: function (slug, fn, opts) {
      opts = opts || {};
      var root = document.getElementById("game");
      var resultBox = document.getElementById("result");
      var levelBadge = document.getElementById("level-badge");
      var current = null;

      function begin() {
        var level = Bloom.getLevel(slug);
        root.innerHTML = "";
        resultBox.innerHTML = "";
        resultBox.hidden = true;
        levelBadge.textContent = "Level " + level + " of " + MAX_LEVEL;
        var finish, done = new Promise(function (r) { finish = r; });
        var ended = false;
        var round = {
          root: root,
          level: level,
          say: Bloom.say,
          end: function (won, note) {
            if (ended) return;
            ended = true;
            var info = record(slug, !!won);
            showResult(!!won, note, info);
            finish({ won: !!won, level: level });
          }
        };
        current = { round: round, done: done };
        fn(round);
      }

      function record(slug, won) {
        var d = load();
        d.levels = d.levels || {}; d.run = d.run || {}; d.days = d.days || {}; d.total = d.total || {};
        var level = Math.min(MAX_LEVEL, Math.max(1, d.levels[slug] || 1));
        var run = d.run[slug] || { w: 0, l: 0 };
        var change = 0;
        if (won) { run.w++; run.l = 0; if (run.w >= 3 && level < MAX_LEVEL) { level++; run = { w: 0, l: 0 }; change = 1; } }
        else { run.l++; run.w = 0; if (run.l >= 2 && level > 1) { level--; run = { w: 0, l: 0 }; change = -1; } }
        d.levels[slug] = level; d.run[slug] = run;
        var t = today();
        d.days[t] = d.days[t] || {};
        d.days[t][slug] = (d.days[t][slug] || 0) + 1;
        d.total[slug] = (d.total[slug] || 0) + 1;
        save(d);
        return { level: level, change: change };
      }

      function showResult(won, note, info) {
        var msg = won ? Bloom.pick(["Well done!", "Lovely work!", "Nicely done!", "That was great!"])
                      : Bloom.pick(["Good try!", "Nearly there!", "Every try helps. Well played."]);
        var extra = info.change > 0 ? " Next time the game will be a little harder."
                  : info.change < 0 ? " Next time the game will be a little easier." : "";
        resultBox.innerHTML = "";
        resultBox.appendChild(Bloom.el("p", { class: "bb-result-msg", text: msg + (note ? " " + note : "") + extra }));
        var again = Bloom.el("button", { class: "bb-btn", type: "button", id: "play-again", text: "Play again", onclick: begin });
        resultBox.appendChild(again);
        resultBox.hidden = false;
        Bloom.say(msg + (note ? " " + note : "") + extra);
        again.focus();
      }

      Bloom._auto = function () {
        if (!opts.auto) return Promise.reject(new Error("game has no auto() hook"));
        var c = current;
        return Promise.resolve(opts.auto(c.round)).then(function () { return c.done; });
      };
      Bloom._newRound = begin;
      begin();
    }
  };

  window.Bloom = Bloom;
})();
