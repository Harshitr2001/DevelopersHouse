const menuToggle = document.querySelector(".header__toggle");
const menu = document.querySelector("#site-menu");

menuToggle.addEventListener("click", () => {
  const isOpen = menu.classList.toggle("is-open");
  menuToggle.setAttribute("aria-expanded", String(isOpen));
});

document.querySelectorAll(".alert__close").forEach((button) => {
  button.addEventListener("click", () => button.parentElement.remove());
});
