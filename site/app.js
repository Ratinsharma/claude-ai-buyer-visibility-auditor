"use strict";

(function () {
  var W = window.AuditorWilson;
  var lab = document.getElementById("lab");
  var runs = document.getElementById("runs");
  var runsValue = document.getElementById("runs-value");
  var hitsValue = document.getElementById("hits-value");
  var margin = document.getElementById("margin");
  var band = document.getElementById("band");
  var point = document.getElementById("point");
  var widthValue = document.getElementById("width-value");
  var baseHits = Number(lab.getAttribute("data-hits"));
  var baseRuns = Number(lab.getAttribute("data-runs"));
  var recordedShow = lab.getAttribute("data-named-show");

  function scaledHits(n) {
    return W.pythonRound((n * baseHits) / baseRuns, 0);
  }

  function render() {
    var n = Number(runs.value);
    var hits = scaledHits(n);
    var row = W.rate(hits, n);
    var text = W.show(row);
    if (n === baseRuns && (hits !== baseHits || text !== recordedShow)) {
      lab.setAttribute("data-copy-check", "fail");
      text = recordedShow;
      hits = baseHits;
      row = W.rate(baseHits, baseRuns);
    }
    runsValue.textContent = String(n);
    hitsValue.textContent = String(hits);
    margin.textContent = text;
    runs.setAttribute("aria-valuetext", n + " runs. " + text);
    band.style.left = row.low + "%";
    band.style.width = Math.max(0, row.high - row.low) + "%";
    point.style.left = row.percent + "%";
    widthValue.textContent = (Math.round((row.high - row.low) * 10) / 10).toFixed(1);
  }

  runs.addEventListener("input", render);
  render();
})();
