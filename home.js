const links = [...document.querySelectorAll('nav a')];
const sections = links.map(link => document.querySelector(link.hash));
function updateNav() {
  let active = 0;
  sections.forEach((section, index) => {
    if (section.getBoundingClientRect().top <= 105) active = index;
  });
  links.forEach((link, index) => {
    if (index === active) link.setAttribute('aria-current', 'location');
    else link.removeAttribute('aria-current');
  });
}
window.addEventListener('scroll', updateNav, { passive: true });
window.addEventListener('resize', updateNav);
updateNav();

const dialog = document.querySelector('dialog');
const citation = dialog.querySelector('textarea');
const feedback = dialog.querySelector('[role=status]');
for (const button of document.querySelectorAll('.bib')) {
  button.hidden = false;
  button.addEventListener('click', () => {
    citation.value = button.dataset.bib;
    feedback.textContent = '';
    dialog.showModal();
  });
}
dialog.querySelector('#copy').addEventListener('click', async () => {
  try {
    await navigator.clipboard.writeText(citation.value);
    feedback.textContent = 'Copied';
  } catch {
    citation.select();
    feedback.textContent = 'Selection ready to copy';
  }
});

for (const tip of document.querySelectorAll('.honor-tip')) {
  const badge = tip.querySelector('button');
  const show = () => tip.classList.remove('dismissed');
  tip.addEventListener('pointerenter', show);
  badge.addEventListener('focus', show);
  badge.addEventListener('click', () => {
    show();
    badge.focus({ preventScroll: true });
  });
}

document.addEventListener('keydown', event => {
  if (event.key === 'Escape') {
    document.querySelectorAll('.honor-tip').forEach(tip => tip.classList.add('dismissed'));
  }
});
