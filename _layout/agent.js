// "Proveri agenta": agent iznese tvrdnju, student otvori najviše N provera i donese odluku.
// Ništa se ne čuva i ne šalje. Format scenarija: moduli/agent-m4.qmd
//
// ::: {.agent-scenario budzet="3" varijante="a b c" tacno-a="1" kljuc-b="id1 id2"}
//   ::: tvrdnja          tekst tvrdnje
//   ::: {.provera id-provere="id"}   prvi pasus je naziv provere, ostatak je sadržaj
//   ::: {.var .a .b}     deo koji važi samo za navedene varijante (bilo gde u scenariju)
//   ::: odluke           lista mogućih odluka; tacno-<varijanta> je redni broj tačne (od 1)
//   ::: {.objasnjenje .var .a}   objašnjenje za varijantu, prikazuje se posle odluke
(function () {
  "use strict";

  var T = {
    preostalo: ["Preostalo provera: ", "Checks left: "],
    pogledaj: ["Pogledaj", "Look"],
    nemaVise: ["Iskoristili ste sve provere. Sada odlučite.", "You have used all your checks. Now decide."],
    odluka: ["Vaša odluka", "Your decision"],
    tacno: ["Tačna odluka.", "Correct decision."],
    netacno: ["Netačna odluka.", "Wrong decision."],
    srecom: [" Ali niste otvorili proveru koja to dokazuje, pa je odluka pogođena, a ne zasnovana na dokazu.",
             " But you did not open the check that proves it, so the decision was a guess, not based on evidence."],
    kljucne: ["Provere koje otkrivaju problem u ovoj verziji: ", "Checks that reveal the problem in this version: "],
    nijedna: ["U ovoj verziji nijedna provera ne otkriva problem, jer ga nema.", "In this version no check reveals a problem, because there is none."],
    otkljucano: ["Sada možete da otvorite i ostale provere.", "You can now open the remaining checks too."],
    dnevnik: ["Predlog unosa u dnevnik verifikacije", "Suggested verification-log entry"],
    dTvrdnja: ["Tvrdnja agenta: ", "Agent's claim: "],
    dProvereno: ["Šta sam proverio: ", "What I checked: "],
    dOdluka: ["Odluka: ", "Decision: "],
    dDokaz: ["Dokaz: (prepišite broj iz provere koja je odlučila)", "Evidence: (copy the number from the check that decided it)"],
    novi: ["Novi scenario", "New scenario"],
    kljucna: ["ključna", "key"]
  };

  function bi(key, x) {
    var e = x || ["", ""];
    return '<span class="sr">' + T[key][0] + e[0] + '</span><span class="en">' + T[key][1] + e[1] + "</span>";
  }
  function atr(el, ime) {
    var v = el.getAttribute(ime);
    return v !== null ? v : el.getAttribute("data-" + ime);
  }
  function dugme(html, cls) {
    var b = document.createElement("button");
    b.type = "button";
    b.className = "kviz-dugme" + (cls ? " " + cls : "");
    b.innerHTML = html;
    return b;
  }

  function scenario(el) {
    var varijante = (atr(el, "varijante") || "").split(/\s+/).filter(Boolean);
    // varijanta se bira nasumično; za čas ili proveru može da se zada adresom: #varijanta=precica
    var zadata = (location.hash.match(/varijanta=([\w-]+)/) || [])[1];
    var v = varijante.indexOf(zadata) >= 0 ? zadata : varijante[Math.floor(Math.random() * varijante.length)];
    el.dataset.varijanta = v;

    // ukloni delove drugih varijanti
    el.querySelectorAll(".var").forEach(function (d) {
      if (!d.classList.contains(v)) d.remove();
    });

    var budzet = parseInt(atr(el, "budzet") || "3", 10);
    var tacno = parseInt(atr(el, "tacno-" + v), 10) - 1;
    var kljuc = (atr(el, "kljuc-" + v) || "").split(/\s+/).filter(Boolean);
    var otvorene = [];
    var gotovo = false;

    var tvrdnja = el.querySelector(".tvrdnja");
    var brojac = document.createElement("p");
    brojac.className = "agent-brojac";
    tvrdnja.after(brojac);

    var provere = Array.prototype.slice.call(el.querySelectorAll(".provera"));
    var stanje = provere.map(function (p) {
      var naziv = p.firstElementChild;
      naziv.classList.add("agent-naziv");
      var sadrzaj = document.createElement("div");
      sadrzaj.className = "agent-sadrzaj";
      while (naziv.nextSibling) sadrzaj.appendChild(naziv.nextSibling);
      sadrzaj.hidden = true;
      p.appendChild(sadrzaj);
      var b = dugme(bi("pogledaj"), "kviz-sporedno agent-pogledaj");
      naziv.appendChild(b);
      var s = { el: p, id: atr(p, "id-provere"), naziv: naziv, sadrzaj: sadrzaj, dugme: b, otvorena: false };
      b.addEventListener("click", function () { otvori(s); });
      return s;
    });

    function osvezi() {
      var ostalo = budzet - otvorene.length;
      if (gotovo) brojac.innerHTML = bi("otkljucano");
      else brojac.innerHTML = ostalo > 0 ? bi("preostalo", [String(ostalo), String(ostalo)]) : bi("nemaVise");
      stanje.forEach(function (s) {
        s.dugme.hidden = s.otvorena;
        s.dugme.disabled = !gotovo && !s.otvorena && ostalo <= 0;
        s.el.classList.toggle("agent-otvorena", s.otvorena);
      });
    }

    function otvori(s) {
      if (s.otvorena) return;
      if (!gotovo) {
        if (otvorene.length >= budzet) return;
        otvorene.push(s);
      }
      s.otvorena = true;
      s.sadrzaj.hidden = false;
      osvezi();
    }

    // odluke
    var odluke = el.querySelector(".odluke");
    var naslov = document.createElement("div");
    naslov.className = "kviz-broj";
    naslov.innerHTML = bi("odluka");
    odluke.prepend(naslov);
    var lista = odluke.querySelector("ul, ol");
    lista.classList.add("kviz-opcije");
    var stavke = Array.prototype.slice.call(lista.children);
    var rez = document.createElement("div");
    rez.className = "agent-rezultat";
    odluke.after(rez);
    var objasnjenja = el.querySelectorAll(".objasnjenje");
    objasnjenja.forEach(function (o) { o.hidden = true; });

    stavke.forEach(function (li, i) {
      li.tabIndex = 0;
      li.setAttribute("role", "button");
      function izaberi() {
        if (gotovo) return;
        gotovo = true;
        var ok = i === tacno;
        stavke[tacno].classList.add("kviz-tacno");
        if (!ok) li.classList.add("kviz-pogresno");
        var videoDokaz = kljuc.length === 0 || otvorene.some(function (s) { return kljuc.indexOf(s.id) >= 0; });

        var html = '<p class="kviz-poruka ' + (ok ? "kviz-ok" : "kviz-ne") + '">' +
          (ok ? bi("tacno") : bi("netacno")) + (ok && !videoDokaz ? bi("srecom") : "") + "</p>";
        if (kljuc.length) {
          var nazivi = stanje.filter(function (s) { return kljuc.indexOf(s.id) >= 0; })
            .map(function (s) { return "<strong>" + tekstNaziva(s) + "</strong>"; }).join(", ");
          html += "<p>" + bi("kljucne") + nazivi + "</p>";
        } else {
          html += "<p>" + bi("nijedna") + "</p>";
        }
        rez.innerHTML = html;
        objasnjenja.forEach(function (o) { o.hidden = false; rez.appendChild(o); });

        // predlog unosa u dnevnik
        var d = document.createElement("div");
        d.className = "agent-dnevnik";
        d.innerHTML = '<div class="kviz-broj">' + bi("dnevnik") + "</div>" +
          "<p>" + bi("dTvrdnja") + tvrdnja.textContentClone + "</p>" +
          "<p>" + bi("dProvereno") + (otvorene.map(tekstNaziva).join("; ") || "—") + "</p>" +
          "<p>" + bi("dOdluka") + li.innerHTML + "</p>" +
          "<p>" + bi("dDokaz") + "</p>";
        rez.appendChild(d);

        stanje.forEach(function (s) {
          if (kljuc.indexOf(s.id) >= 0) {
            var o = document.createElement("span");
            o.className = "agent-oznaka";
            o.innerHTML = bi("kljucna");
            s.naziv.insertBefore(o, s.dugme);
          }
        });
        var novi = dugme(bi("novi"));
        novi.addEventListener("click", function () { window.scrollTo(0, 0); location.reload(); });
        rez.appendChild(novi);
        osvezi();
      }
      li.addEventListener("click", izaberi);
      li.addEventListener("keydown", function (e) { if (e.key === "Enter" || e.key === " ") { e.preventDefault(); izaberi(); } });
    });

    // naziv provere bez dugmeta i oznaka (sa sr/en delovima)
    function tekstNaziva(s) {
      var k = s.naziv.cloneNode(true);
      k.querySelectorAll("button, .agent-oznaka").forEach(function (x) { x.remove(); });
      return k.innerHTML.trim();
    }

    // tvrdnja kao kratak tekst za dnevnik (zadržava sr/en delove)
    var kopija = tvrdnja.cloneNode(true);
    tvrdnja.textContentClone = Array.prototype.map.call(kopija.querySelectorAll("p"), function (p) { return p.innerHTML; }).join(" ");

    osvezi();
  }

  function init() {
    document.querySelectorAll(".agent-scenario").forEach(scenario);
  }
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", init);
  else init();
})();
