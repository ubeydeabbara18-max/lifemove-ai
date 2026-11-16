const form = document.getElementById("trip-form");

function setError(name, message) {
  document.getElementById("err-" + name).textContent = message;
}

function checkWholeNumber(name, label, min, max) {
  const raw = form.elements[name].value.trim();
  const value = Number(raw);
  if (raw === "" || !Number.isInteger(value)) {
    setError(name, "Please enter " + label + " as a whole number.");
    return false;
  }
  if (value < min || value > max) {
    setError(name, label.charAt(0).toUpperCase() + label.slice(1) +
      " must be between " + min + " and " + max + ".");
    return false;
  }
  setError(name, "");
  return true;
}

form.addEventListener("submit", function (event) {
  let ok = true;

  if (form.elements["destination"].value === "") {
    setError("destination", "Please choose a destination.");
    ok = false;
  } else {
    setError("destination", "");
  }

  ok = checkWholeNumber("days", "the number of days", 1, 7) && ok;
  ok = checkWholeNumber("travelers", "the number of travelers", 1, 10) && ok;

  const budgetRaw = form.elements["budget"].value.trim();
  const budget = Number(budgetRaw);
  if (budgetRaw === "" || Number.isNaN(budget)) {
    setError("budget", "Please enter your total budget as a number.");
    ok = false;
  } else if (budget <= 0) {
    setError("budget", "Budget must be greater than zero.");
    ok = false;
  } else {
    setError("budget", "");
  }

  const anyChecked = form.querySelectorAll('input[name="interests"]:checked').length > 0;
  if (!anyChecked) {
    setError("interests", "Please select at least one interest.");
    ok = false;
  } else {
    setError("interests", "");
  }

  if (!ok) {
    event.preventDefault();
  }
});