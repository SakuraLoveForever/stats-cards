const menuButton = document.querySelector('.navbar-burger');
const menu = document.getElementById(menuButton.getAttribute('aria-controls'));
const desktop = window.matchMedia('(min-width: 1024px)');

function setMenuOpen(open) {
  menuButton.setAttribute('aria-expanded', String(open));
  menuButton.classList.toggle('is-active', open);
  menu.classList.toggle('is-active', open);
}

menuButton.addEventListener('click', () => {
  setMenuOpen(menuButton.getAttribute('aria-expanded') !== 'true');
});
menuButton.closest('nav').addEventListener('keydown', event => {
  if (event.key !== 'Escape' || menuButton.getAttribute('aria-expanded') !== 'true') return;
  event.preventDefault();
  setMenuOpen(false);
  menuButton.focus();
});
desktop.addEventListener('change', () => {
  const focusWasInMenu = menu.contains(document.activeElement);
  setMenuOpen(false);
  if (!desktop.matches && focusWasInMenu) menuButton.focus();
});
