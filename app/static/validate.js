// OWASP Top 10 2024 Proactive Controls C7 - Secure Digital Identities
// Level 1: Passwords - Password Requirements (frontend check)
const MIN_LENGTH = 8;

function isValidPassword(password) {
  return password.length >= MIN_LENGTH;
}

function validateForm(form) {
  const password = form.password.value;
  if (!isValidPassword(password)) {
    alert("Password must be at least " + MIN_LENGTH + " characters.");
    return false;
  }
  return true;
}
