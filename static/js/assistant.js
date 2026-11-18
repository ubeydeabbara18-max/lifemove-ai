// The question assistant: sends the question to /ask and shows the answer.
(function () {
  var toggle = document.getElementById("assistant-toggle");
  var panel = document.getElementById("assistant-panel");
  var close = document.getElementById("assistant-close");
  var log = document.getElementById("assistant-log");
  var form = document.getElementById("assistant-form");
  var input = document.getElementById("assistant-input");
  if (!toggle || !panel || !form) { return; }

  function setOpen(open) {
    panel.hidden = !open;
    toggle.setAttribute("aria-expanded", open ? "true" : "false");
    toggle.classList.toggle("is-open", open);
    if (open) { input.focus(); }
  }

  function addMessage(text, who) {
    var p = document.createElement("p");
    p.className = who;
    p.textContent = text;
    log.appendChild(p);
    log.scrollTop = log.scrollHeight;
  }

  function ask(question) {
    question = question.trim();
    if (!question) { return; }
    addMessage(question, "me");
    fetch(form.action, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ question: question })
    })
      .then(function (r) { return r.json(); })
      .then(function (data) { addMessage(data.answer, "bot"); })
      .catch(function () { addMessage(window.ASSISTANT_ERROR, "bot"); });
  }

  toggle.addEventListener("click", function () { setOpen(panel.hidden); });
  close.addEventListener("click", function () { setOpen(false); toggle.focus(); });
  document.addEventListener("keydown", function (e) {
    if (e.key === "Escape" && !panel.hidden) { setOpen(false); toggle.focus(); }
  });
  form.addEventListener("submit", function (e) {
    e.preventDefault();
    ask(input.value);
    input.value = "";
  });
  document.querySelectorAll(".assistant-chips .chip").forEach(function (chip) {
    chip.addEventListener("click", function () { ask(chip.getAttribute("data-q")); });
  });
})();
