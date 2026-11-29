document.addEventListener("DOMContentLoaded", () => {
    document.querySelectorAll(".auth-card").forEach((card) => {
        card.addEventListener("mouseenter", () => card.classList.add("auth-hover"));
        card.addEventListener("mouseleave", () => card.classList.remove("auth-hover"));
    });
});
