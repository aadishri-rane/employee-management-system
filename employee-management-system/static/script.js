
// Confirm before deleting an employee
document.addEventListener("DOMContentLoaded", function () {
    const deleteForms = document.querySelectorAll(".delete-form");

    deleteForms.forEach(function (form) {
        form.addEventListener("submit", function (event) {
            const confirmed = confirm(
                "Are you sure you want to delete this employee?"
            );

            if (!confirmed) {
                event.preventDefault();
            }
        });
    });

    // Automatically hide notification messages
    const messages = document.querySelectorAll(".flash");

    messages.forEach(function (message) {
        setTimeout(function () {
            message.style.display = "none";
        }, 4000);
    });
});
