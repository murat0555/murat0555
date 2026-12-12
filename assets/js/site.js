(function () {
  var intro = document.getElementById("intro");
  if (intro) {
    var reduce = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
    var skip = function () {
      intro.classList.add("done");
      try { sessionStorage.setItem("sb-intro-3", "1"); } catch (e) {}
      setTimeout(function () { if (intro.parentNode) intro.remove(); }, 700);
    };
    var seen = false;
    try { seen = sessionStorage.getItem("sb-intro-3") === "1"; } catch (e) {}
    if (reduce || seen) {
      intro.remove();
    } else {
      var btn = intro.querySelector(".intro-skip");
      if (btn) btn.addEventListener("click", skip);
      requestAnimationFrame(function () { intro.classList.add("play"); });
      setTimeout(skip, 3400);
    }
  }

  var slides = document.querySelectorAll(".slide");
  var dots = document.querySelectorAll(".dot");
  var index = 0;
  function show(i) {
    if (!slides.length) return;
    index = (i + slides.length) % slides.length;
    slides.forEach(function (s, n) { s.classList.toggle("active", n === index); });
    dots.forEach(function (d, n) { d.classList.toggle("active", n === index); });
  }
  var next = document.querySelector("[data-next]");
  var prev = document.querySelector("[data-prev]");
  if (next) next.addEventListener("click", function () { show(index + 1); });
  if (prev) prev.addEventListener("click", function () { show(index - 1); });
  dots.forEach(function (d) {
    d.addEventListener("click", function () { show(Number(d.getAttribute("data-go"))); });
  });
  if (slides.length) setInterval(function () { show(index + 1); }, 6500);

  var toggle = document.querySelector(".nav-toggle");
  var menus = document.querySelector(".nav-menus");
  if (toggle && menus) {
    toggle.addEventListener("click", function () {
      var open = menus.classList.toggle("open");
      toggle.setAttribute("aria-expanded", open ? "true" : "false");
    });
  }

  var top = document.getElementById("totop");
  if (top) {
    window.addEventListener("scroll", function () {
      top.classList.toggle("show", window.scrollY > 240);
    });
    top.addEventListener("click", function () { window.scrollTo({ top: 0, behavior: "smooth" }); });
  }

  var modal = document.getElementById("search");
  var openSearch = document.querySelector(".nav-search-button");
  var input = document.getElementById("q");
  var results = document.getElementById("search-results");
  function render(q) {
    var list = window.SEARCH_INDEX || [];
    var query = (q || "").toLocaleLowerCase("tr");
    var found = list.filter(function (item) {
      return !query || (item.title + " " + item.text).toLocaleLowerCase("tr").indexOf(query) >= 0;
    }).slice(0, 8);
    results.innerHTML = found.map(function (item) {
      return '<a href="' + item.url + '"><strong>' + item.title + '</strong><br><span class="meta">' + item.kind + '</span></a>';
    }).join("") || "<p>Eşleşen sayfa bulunamadı. Farklı bir hizmet veya bölge adı deneyin.</p>";
  }
  if (openSearch && modal) {
    openSearch.addEventListener("click", function () {
      modal.classList.add("open");
      render("");
      input.focus();
    });
    modal.addEventListener("click", function (e) { if (e.target === modal) modal.classList.remove("open"); });
    input.addEventListener("input", function () { render(input.value); });
    document.addEventListener("keydown", function (e) { if (e.key === "Escape") modal.classList.remove("open"); });
  }

  var form = document.getElementById("contact-form");
  if (form) {
    form.addEventListener("submit", function (e) {
      e.preventDefault();
      if (!form.checkValidity()) { form.reportValidity(); return; }
      form.hidden = true;
      document.getElementById("form-ok").style.display = "block";
    });
  }

  var cookie = document.getElementById("cookie");
  if (cookie && !localStorage.getItem("sb-cookie")) {
    cookie.hidden = false;
  }
  var cookieBtn = document.getElementById("cookie-ok");
  if (cookieBtn) cookieBtn.addEventListener("click", function () {
    localStorage.setItem("sb-cookie", "1");
    cookie.hidden = true;
  });
})();
