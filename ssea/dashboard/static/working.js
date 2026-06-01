(function () {
  const overlay = document.getElementById("working-overlay");
  if (!overlay) return;

  document.addEventListener(
    "submit",
    function (event) {
      const form = event.target;
      if (!(form instanceof HTMLFormElement)) return;
      if (!form.classList.contains("js-working-form")) return;

      overlay.classList.remove("hidden");
      overlay.setAttribute("aria-hidden", "false");

      form.querySelectorAll("button[type='submit'], input[type='submit']").forEach(function (el) {
        el.disabled = true;
      });
    },
    true
  );
})();
