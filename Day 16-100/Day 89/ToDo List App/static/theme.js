// theme.js
// Load this file in the <head> (before the CSS) so the theme is set before the page is drawn.
// The buttons of the Theme menu call setTheme('light'), setTheme('dark') or setTheme('system').
(function () {
    var KEY = "theme_preference";
    var CHOICES = ["light", "dark", "system"];
    var query = window.matchMedia("(prefers-color-scheme: dark)");

    // Read the saved choice. localStorage can be blocked, and the value can be anything.
    function readSaved() {
        try {
            var saved = localStorage.getItem(KEY);
            return CHOICES.indexOf(saved) !== -1 ? saved : "system";
        } catch (e) {
            return "system";
        }
    }

    // Put the theme on the <html> element. "system" follows the device setting.
    function apply(choice) {
        var effective = choice;
        if (choice === "system") {
            effective = query.matches ? "dark" : "light";
        }
        document.documentElement.setAttribute("data-bs-theme", effective);
    }

    window.setTheme = function (choice) {
        if (CHOICES.indexOf(choice) === -1) {
            choice = "system";
        }
        apply(choice);
        try {
            localStorage.setItem(KEY, choice);
        } catch (e) {
            // ignore: the theme still changes for this visit
        }
    };

    apply(readSaved());

    // If the device switches between light and dark while "system" is selected, follow it.
    query.addEventListener("change", function () {
        if (readSaved() === "system") {
            apply("system");
        }
    });
})();

// theme.js
// Load this file in the <head> (before the CSS) so the theme is set before the page is drawn.
// The buttons of the Theme menu call setTheme('light'), setTheme('dark') or setTheme('system').
(function () {
    var KEY = "theme_preference";
    var CHOICES = ["light", "dark", "system"];
    var query = window.matchMedia("(prefers-color-scheme: dark)");

    // Read the saved choice. localStorage can be blocked, and the value can be anything.
    function readSaved() {
        try {
            var saved = localStorage.getItem(KEY);
            return CHOICES.indexOf(saved) !== -1 ? saved : "system";
        } catch (e) {
            return "system";
        }
    }

    // Put the theme on the <html> element. "system" follows the device setting.
    function apply(choice) {
        var effective = choice;
        if (choice === "system") {
            effective = query.matches ? "dark" : "light";
        }
        document.documentElement.setAttribute("data-bs-theme", effective);
    }

    // --- ΝΕΟ: Ενημέρωση της εμφάνισης (active class) στα κουμπιά του dropdown ---
    function updateActiveDropdownUI(activeChoice) {
        // 1. Μαρκάρει ποιο item είναι active μέσα στη λίστα
        CHOICES.forEach(function (choice) {
            var btn = document.getElementById("theme-" + choice);
            if (btn) {
                btn.classList.toggle("active", choice === activeChoice);
            }
        });

        // 2. Αλλάζει το κείμενο του κεντρικού κουμπιού (από "Theme" σε "Light", "Dark" ή "System")
        var label = document.getElementById("theme-label");
        if (label) {
            label.textContent = activeChoice.charAt(0).toUpperCase() + activeChoice.slice(1);
        }

        // 3. (Προαιρετικό) Αλλάζει και το εικονίδιο του κουμπιού
        var icon = document.getElementById("theme-icon");
        if (icon) {
            icon.className = "bi"; // καθαρίζει τις παλιές κλάσεις
            if (activeChoice === "light") {
                icon.classList.add("bi-sun-fill");
            } else if (activeChoice === "dark") {
                icon.classList.add("bi-moon-stars-fill");
            } else {
                icon.classList.add("bi-circle-half");
            }
        }
    }

    window.setTheme = function (choice) {
        if (CHOICES.indexOf(choice) === -1) {
            choice = "system";
        }
        apply(choice);
        try {
            localStorage.setItem(KEY, choice);
        } catch (e) {
            // ignore: the theme still changes for this visit
        }
        updateActiveDropdownUI(choice); // Ενημέρωση UI όταν το αλλάζει ο χρήστης
    };

    var currentChoice = readSaved();
    apply(currentChoice);

    // Ενημέρωση του UI μόλις φορτώσει η σελίδα
    document.addEventListener("DOMContentLoaded", function () {
        updateActiveDropdownUI(currentChoice);
    });

    // If the device switches between light and dark while "system" is selected, follow it.
    query.addEventListener("change", function () {
        if (readSaved() === "system") {
            apply("system");
        }
    });
})();