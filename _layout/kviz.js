// Kviz za samoproveru na stranama modula. Ništa se ne čuva i ne šalje.
//
// Pitanja se pišu u Markdown-u (vidi moduli/_kviz/m3.qmd), kao div sa klasom .kviz:
//   tip="izbor"     tacno="2"                 prva lista u pitanju su ponuđeni odgovori; tacno = redni broj (od 1);
//                   na strani se odgovori prikazuju izmešanim redom
//   tip="racun"     parametri="a=1:9:1; b=80|400|4096"  odgovor="formula" tolerancija="0.01" (ili "1%") decimale="2"
//                   u tekstu {a} postaje izabrana vrednost; svaki put nove vrednosti
//   tip="otvoreno"  odgovor se otkriva klikom
// Blok ::: objasnjenje (ili ::: odgovor) je skriven dok student ne odgovori.
(function () {
  "use strict";

  var T = {
    proveri: ["Proveri", "Check"],
    nove: ["Nove vrednosti", "New values"],
    prikazi: ["Prikaži odgovor", "Show answer"],
    sakrij: ["Sakrij odgovor", "Hide answer"],
    ponovo: ["Pokušaj ponovo", "Try again"],
    tacno: ["Tačno.", "Correct."],
    netacno: ["Nije tačno.", "Not quite."],
    resenje: ["Tačan odgovor: ", "Correct answer: "],
    unesite: ["Unesite broj.", "Enter a number."],
    pitanje: ["Pitanje", "Question"],
    prethodno: ["← Prethodno", "← Previous"],
    sledece: ["Sledeće →", "Next →"],
    kraj: ["Rezultat →", "Result →"],
    ispocetka: ["Počni ponovo", "Start again"],
    nazad: ["← Nazad na pitanja", "← Back to the questions"],
    rezultat: ["Rezultat", "Result"],
    bez: ["bez odgovora: ", "unanswered: "],
    napomena: ["Računa se prvi odgovor na pitanja sa izborom i računska pitanja. Otvorena pitanja ne ulaze u rezultat. Ništa se ne čuva: „Počni ponovo“ daje nov redosled odgovora i nove brojeve.",
               "Only the first answer to multiple-choice and calculation questions counts. Open questions are not scored. Nothing is saved: 'Start again' gives a new order of answers and new numbers."]
  };

  // Pandoc atributima dodaje prefiks data-, pa se čita oba oblika
  function atr(el, ime) {
    var v = el.getAttribute(ime);
    return v !== null ? v : el.getAttribute("data-" + ime);
  }

  function bi(key, extra) {
    var e = extra || ["", ""];
    return '<span class="sr">' + T[key][0] + e[0] + '</span><span class="en">' + T[key][1] + e[1] + "</span>";
  }

  function dugme(key, cls) {
    var b = document.createElement("button");
    b.type = "button";
    b.className = "kviz-dugme" + (cls ? " " + cls : "");
    b.innerHTML = bi(key);
    return b;
  }

  function broj(x, dec, lang) {
    var s = Number(x).toFixed(dec);
    return lang === "sr" ? s.replace(".", ",") : s;
  }

  function biBroj(x, dec) {
    return ['<span class="sr">' + broj(x, dec, "sr") + "</span>", '<span class="en">' + broj(x, dec, "en") + "</span>"].join("");
  }

  function sakrivenoBlokovi(el) {
    return el.querySelectorAll(".objasnjenje, .odgovor");
  }

  // prvi odgovor na pitanje se pamti za rezultat na kraju (samo na strani kviza)
  function javi(el, ok) {
    if (el.dataset.rezultat === undefined) el.dataset.rezultat = ok ? "1" : "0";
    document.dispatchEvent(new CustomEvent("kviz-odgovor"));
  }

  function prikazi(el, da) {
    sakrivenoBlokovi(el).forEach(function (b) { b.classList.toggle("kviz-vidljivo", da); });
  }

  // ------------------------------------------------------------ izbor
  function izbor(el) {
    var tacno = parseInt(atr(el, "tacno"), 10) - 1;
    var lista = el.querySelector("ul, ol");
    if (!lista) return;
    lista.classList.add("kviz-opcije");
    var stavke = Array.prototype.slice.call(lista.children);
    // tačan odgovor se pamti kao element, pa se ponuđeni odgovori izmešaju
    var tacnaStavka = stavke[tacno];
    for (var j = stavke.length - 1; j > 0; j--) {
      var r = Math.floor(Math.random() * (j + 1));
      var tmp = stavke[j]; stavke[j] = stavke[r]; stavke[r] = tmp;
    }
    stavke.forEach(function (li) { lista.appendChild(li); });
    tacno = stavke.indexOf(tacnaStavka);
    var poruka = document.createElement("p");
    poruka.className = "kviz-poruka";
    var ponovo = dugme("ponovo", "kviz-sporedno");
    ponovo.hidden = true;
    lista.after(poruka);
    poruka.after(ponovo);
    var gotovo = false;

    stavke.forEach(function (li, i) {
      li.tabIndex = 0;
      li.setAttribute("role", "button");
      function izaberi() {
        if (gotovo) return;
        gotovo = true;
        stavke[tacno].classList.add("kviz-tacno");
        if (i !== tacno) li.classList.add("kviz-pogresno");
        poruka.innerHTML = i === tacno ? bi("tacno") : bi("netacno");
        javi(el, i === tacno);
        poruka.className = "kviz-poruka " + (i === tacno ? "kviz-ok" : "kviz-ne");
        prikazi(el, true);
        ponovo.hidden = false;
      }
      li.addEventListener("click", izaberi);
      li.addEventListener("keydown", function (e) { if (e.key === "Enter" || e.key === " ") { e.preventDefault(); izaberi(); } });
    });

    ponovo.addEventListener("click", function () {
      gotovo = false;
      stavke.forEach(function (li) { li.classList.remove("kviz-tacno", "kviz-pogresno"); });
      poruka.innerHTML = "";
      poruka.className = "kviz-poruka";
      prikazi(el, false);
      ponovo.hidden = true;
    });
  }

  // ------------------------------------------------------------ racun
  function parsirajParametre(s) {
    var out = [];
    (s || "").split(";").forEach(function (deo) {
      deo = deo.trim();
      if (!deo) return;
      var kv = deo.split("=");
      var ime = kv[0].trim(), opis = kv[1].trim();
      if (opis.indexOf("|") >= 0) {
        out.push({ ime: ime, lista: opis.split("|").map(Number) });
      } else {
        var r = opis.split(":").map(Number);
        out.push({ ime: ime, min: r[0], max: r[1], korak: r[2] || 1 });
      }
    });
    return out;
  }

  function izvuci(p) {
    if (p.lista) return p.lista[Math.floor(Math.random() * p.lista.length)];
    var n = Math.round((p.max - p.min) / p.korak);
    var v = p.min + Math.floor(Math.random() * (n + 1)) * p.korak;
    return Math.round(v * 1e6) / 1e6;
  }

  // najveći broj decimala među svim vrednostima koje parametar može da ima
  function decimaleOd(p) {
    var vrednosti = p.lista ? p.lista : [p.min, p.max, p.korak];
    return Math.max.apply(null, vrednosti.map(function (v) {
      var m = String(v).match(/\.(\d+)/);
      return m ? m[1].length : 0;
    }));
  }

  function racun(el) {
    var params = parsirajParametre(atr(el, "parametri"));
    var formula = atr(el, "odgovor");
    // tolerancija: apsolutna ("0.5") ili relativna ("1%")
    var tolTekst = atr(el, "tolerancija") || "0.01";
    var tolRel = /%$/.test(tolTekst);
    var tolVr = parseFloat(tolTekst);
    var dec = parseInt(atr(el, "decimale") || "2", 10);
    var jedinica = atr(el, "jedinica") || "";
    var f = new Function(params.map(function (p) { return p.ime; }).join(","), "return (" + formula + ");");

    // tekstualni čvorovi sa {ime} pamte se jednom, kao šabloni
    var sabloni = [];
    var walker = document.createTreeWalker(el, NodeFilter.SHOW_TEXT);
    var cvor;
    while ((cvor = walker.nextNode())) {
      if (/\{[a-zA-Z_]\w*\}/.test(cvor.nodeValue)) {
        var lang = cvor.parentElement.closest(".en") ? "en" : "sr";
        sabloni.push({ cvor: cvor, tekst: cvor.nodeValue, lang: lang });
      }
    }

    var red = document.createElement("div");
    red.className = "kviz-unos";
    var ulaz = document.createElement("input");
    ulaz.type = "text";
    ulaz.inputMode = "decimal";
    ulaz.autocomplete = "off";
    ulaz.setAttribute("aria-label", "odgovor");
    var jed = document.createElement("span");
    jed.className = "kviz-jedinica";
    jed.textContent = jedinica;
    var proveri = dugme("proveri");
    var nove = dugme("nove", "kviz-sporedno");
    red.append(ulaz, jed, proveri, nove);
    var poruka = document.createElement("p");
    poruka.className = "kviz-poruka";

    var prvi = el.querySelector(".objasnjenje, .odgovor");
    var sidro = prvi ? (prvi.closest(".sr, .en") || prvi) : null;
    if (sidro && sidro.parentElement === el) el.insertBefore(red, sidro);
    else el.appendChild(red);
    red.after(poruka);

    var vrednosti = {}, resenje = 0;

    function novo() {
      params.forEach(function (p) { vrednosti[p.ime] = izvuci(p); });
      resenje = f.apply(null, params.map(function (p) { return vrednosti[p.ime]; }));
      sabloni.forEach(function (s) {
        s.cvor.nodeValue = s.tekst.replace(/\{([a-zA-Z_]\w*)\}/g, function (m, ime) {
          if (!(ime in vrednosti)) return m;
          var p = params.filter(function (q) { return q.ime === ime; })[0];
          // 2,0 se prikazuje kao 2
          return broj(vrednosti[ime], decimaleOd(p), s.lang).replace(/[.,]0+$/, "");
        });
      });
      ulaz.value = "";
      poruka.innerHTML = "";
      poruka.className = "kviz-poruka";
      prikazi(el, false);
    }

    function provera() {
      // prihvata samo broj: cifre, jedan zarez ili tačka, opcioni znak (bez „12abc“)
      var unos = ulaz.value.replace(/\s/g, "").replace(",", ".");
      var v = /^[-+−]?(\d+\.?\d*|\.\d+)$/.test(unos) ? parseFloat(unos.replace("−", "-")) : NaN;
      if (isNaN(v)) {
        poruka.innerHTML = bi("unesite");
        poruka.className = "kviz-poruka kviz-ne";
        return;
      }
      var tol = tolRel ? Math.abs(resenje) * tolVr / 100 : tolVr;
      var ok = Math.abs(v - resenje) <= tol + 1e-9;
      javi(el, ok);
      poruka.innerHTML = (ok ? bi("tacno") : bi("netacno")) + " " +
        bi("resenje") + biBroj(resenje, dec) + (jedinica ? " " + jedinica : "");
      poruka.className = "kviz-poruka " + (ok ? "kviz-ok" : "kviz-ne");
      prikazi(el, true);
    }

    proveri.addEventListener("click", provera);
    ulaz.addEventListener("keydown", function (e) { if (e.key === "Enter") provera(); });
    nove.addEventListener("click", novo);
    novo();
  }

  // ------------------------------------------------------------ otvoreno
  function otvoreno(el) {
    var b = dugme("prikazi");
    var prvi = el.querySelector(".objasnjenje, .odgovor");
    var sidro = prvi ? (prvi.closest(".sr, .en") || prvi) : null;
    if (sidro && sidro.parentElement === el) el.insertBefore(b, sidro);
    else el.appendChild(b);
    var otvoren = false;
    b.addEventListener("click", function () {
      otvoren = !otvoren;
      prikazi(el, otvoren);
      b.innerHTML = otvoren ? bi("sakrij") : bi("prikazi");
    });
  }


  // ------------------------------------------------------------ jedno po jedno (strana kviza)
  function koraci(niz, sva) {
    var n = sva.length, tren = 0;
    var traka = document.createElement("div");
    traka.className = "kviz-traka";
    var tacke = Array.prototype.map.call(sva, function (el, i) {
      var t = document.createElement("button");
      t.type = "button";
      t.className = "kviz-tacka";
      t.setAttribute("aria-label", String(i + 1));
      t.addEventListener("click", function () { idi(i); });
      traka.appendChild(t);
      return t;
    });
    niz.prepend(traka);

    var nav = document.createElement("div");
    nav.className = "kviz-nav";
    var preth = dugme("prethodno", "kviz-sporedno");
    var sled = dugme("sledece");
    nav.append(preth, sled);
    niz.appendChild(nav);

    var rez = document.createElement("div");
    rez.className = "kviz-rezultat";
    rez.hidden = true;
    niz.appendChild(rez);

    function osvezi() {
      sva.forEach(function (el, i) {
        el.hidden = i !== tren;
        var t = tacke[i];
        t.classList.toggle("kviz-tren", i === tren);
        t.classList.toggle("kviz-t-ok", el.dataset.rezultat === "1");
        t.classList.toggle("kviz-t-ne", el.dataset.rezultat === "0");
        t.classList.toggle("kviz-t-otv", atr(el, "tip") === "otvoreno");
      });
      preth.disabled = tren === 0;
      sled.innerHTML = tren === n - 1 ? bi("kraj") : bi("sledece");
    }

    function vrh() {
      var y = niz.getBoundingClientRect().top + window.scrollY - 80;
      if (window.scrollY > y) window.scrollTo({ top: y, behavior: "smooth" });
    }

    function idi(i) {
      tren = Math.max(0, Math.min(n - 1, i));
      rez.hidden = true;
      nav.hidden = false;
      osvezi();
      vrh();
    }

    function rezultat() {
      var bodovana = sva.filter(function (el) { return atr(el, "tip") !== "otvoreno"; });
      var ok = bodovana.filter(function (el) { return el.dataset.rezultat === "1"; }).length;
      var bez = bodovana.filter(function (el) { return el.dataset.rezultat === undefined; }).length;
      sva.forEach(function (el) { el.hidden = true; });
      nav.hidden = true;
      rez.innerHTML =
        '<div class="kviz-broj">' + bi("rezultat") + "</div>" +
        '<p class="kviz-skor">' + ok + " / " + bodovana.length + "</p>" +
        (bez ? "<p>" + bi("bez") + bez + "</p>" : "") +
        "<p>" + bi("napomena") + "</p>";
      var nazad = dugme("nazad", "kviz-sporedno");
      nazad.addEventListener("click", function () { idi(n - 1); });
      var opet = dugme("ispocetka");
      opet.addEventListener("click", function () { window.scrollTo(0, 0); location.reload(); });
      rez.append(nazad, opet);
      rez.hidden = false;
      tacke.forEach(function (t) { t.classList.remove("kviz-tren"); });
      vrh();
    }

    preth.addEventListener("click", function () { idi(tren - 1); });
    sled.addEventListener("click", function () { if (tren === n - 1) rezultat(); else idi(tren + 1); });
    document.addEventListener("kviz-odgovor", osvezi);
    document.addEventListener("keydown", function (e) {
      if (e.target.tagName === "INPUT") return;
      if (e.key === "ArrowRight" && !nav.hidden) sled.click();
      if (e.key === "ArrowLeft" && !nav.hidden && tren > 0) idi(tren - 1);
    });
    osvezi();
  }

  function init() {
    var sva = document.querySelectorAll(".kviz");
    sva.forEach(function (el, i) {
      var oznaka = document.createElement("div");
      oznaka.className = "kviz-broj";
      oznaka.innerHTML = bi("pitanje", [" " + (i + 1) + " / " + sva.length, " " + (i + 1) + " / " + sva.length]);
      el.prepend(oznaka);
      var tip = atr(el, "tip");
      if (tip === "izbor") izbor(el);
      else if (tip === "racun") racun(el);
      else otvoreno(el);
    });
    var niz = document.querySelector(".kviz-niz");
    if (niz && sva.length) koraci(niz, Array.prototype.slice.call(sva));
  }

  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", init);
  else init();
})();
