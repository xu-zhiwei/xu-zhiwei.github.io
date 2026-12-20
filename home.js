const zh = document.documentElement.lang === 'zh-CN';
const links = [...document.querySelectorAll('nav a[href^="#"]')];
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

// Keep the reader in the same section when switching languages.
for (const language of document.querySelectorAll('.language')) {
  language.addEventListener('click', () => {
    const section = document.querySelector('nav [aria-current]').hash;
    language.hash = section === links[0].hash ? '' : section;
    if (location.hash === '#contact' && window.innerHeight + window.scrollY >= document.body.scrollHeight) {
      language.hash = '#contact';
    }
  });
}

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
    feedback.textContent = zh ? '已复制' : 'Copied';
  } catch {
    citation.select();
    feedback.textContent = zh ? '已选中，请手动复制' : 'Selection ready to copy';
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
