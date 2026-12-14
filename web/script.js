// AstirionOS - Interacciones de la web

document.addEventListener("DOMContentLoaded", () => {
    // Efecto suave al navegar por las secciones
    document.querySelectorAll('a[href^="#"]').forEach(link => {
        link.addEventListener("click", event => {
            const target = document.querySelector(link.getAttribute("href"));

            if (target) {
                event.preventDefault();
                target.scrollIntoView({
                    behavior: "smooth",
                    block: "start"
                });
            }
        });
    });

    // Año automático del pie de página
    const footer = document.querySelector("footer p");

    if (footer) {
        footer.textContent =
            `© ${new Date().getFullYear()} AstirionOS Project. Proyecto de código abierto.`;
    }

    console.info("AstirionOS Web inicializada correctamente.");
});
