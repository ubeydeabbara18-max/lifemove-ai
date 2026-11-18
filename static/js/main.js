const form = document.getElementById("trip-form");
const T = window.I18N || {};

function setError(name, message) {
  document.getElementById("err-" + name).textContent = message;
}

function fill(text, min, max) {
  return text.replace("{min}", min).replace("{max}", max);
}

function checkWholeNumber(name, min, max) {
  const raw = form.elements[name].value.trim();
  const value = Number(raw);
  if (raw === "" || !Number.isInteger(value)) {
    setError(name, T[name + "Whole"]);
    return false;
  }
  if (value < min || value > max) {
    setError(name, fill(T[name + "Range"], min, max));
    return false;
  }
  setError(name, "");
  return true;
}

form.addEventListener("submit", function (event) {
  let ok = true;

  if (form.elements["destination"].value === "") {
    setError("destination", T.destination);
    ok = false;
  } else {
    setError("destination", "");
  }

  ok = checkWholeNumber("days", 1, 7) && ok;
  ok = checkWholeNumber("travelers", 1, 10) && ok;

  const budgetRaw = form.elements["budget"].value.trim();
  const budget = Number(budgetRaw);
  if (budgetRaw === "" || Number.isNaN(budget)) {
    setError("budget", T.budgetNumber);
    ok = false;
  } else if (budget <= 0) {
    setError("budget", T.budgetZero);
    ok = false;
  } else {
    setError("budget", "");
  }

  const anyChecked = form.querySelectorAll('input[name="interests"]:checked').length > 0;
  if (!anyChecked) {
    setError("interests", T.interests);
    ok = false;
  } else {
    setError("interests", "");
  }

  if (!ok) {
    event.preventDefault();
  }
});