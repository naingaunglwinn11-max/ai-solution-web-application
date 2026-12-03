const menu = document.querySelector('.menu-toggle');
const header = document.querySelector('.site-nav');
const links = document.querySelector('#site-links');
const mobile = window.matchMedia('(max-width: 58rem)');
const narrowServices = window.matchMedia('(max-width: 55rem)');
const expanded = () => menu.getAttribute('aria-expanded') === 'true';
const setMenu = (open, restoreFocus = false) => {
  menu.setAttribute('aria-expanded', String(open));
  if (restoreFocus) menu.focus();
};
header.dataset.enhanced = 'true';
menu.addEventListener('click', () => setMenu(!expanded()));
document.addEventListener('keydown', (event) => {
  if (event.key === 'Escape' && mobile.matches && expanded()) setMenu(false, true);
});
mobile.addEventListener('change', (event) => {
  const hadFocus = links.contains(document.activeElement);
  setMenu(false, event.matches && hadFocus);
});
const passwordToggle = document.querySelector('[data-password-toggle]');
if (passwordToggle) {
  passwordToggle.hidden = false;
  passwordToggle.addEventListener('click', () => {
    const password = document.getElementById(passwordToggle.getAttribute('aria-controls'));
    const wasHidden = password.type === 'password';
    password.type = wasHidden ? 'text' : 'password';
    passwordToggle.textContent = wasHidden ? 'Hide password' : 'Show password';
  });
}

const contactForm = document.querySelector('[data-country-dial]');
if (contactForm) {
  const country = contactForm.querySelector('#country');
  const dialCode = contactForm.querySelector('#phone_code');
  const countryDial = JSON.parse(contactForm.dataset.countryDial);
  country.addEventListener('change', () => {
    if (countryDial[country.value]) dialCode.value = countryDial[country.value];
  });
}

const navigationDrops = [...header.querySelectorAll('.nav-drop')];
const closeDrops = (except = null) => {
  for (const dropdown of navigationDrops) {
    if (dropdown !== except) dropdown.open = false;
  }
};
function alignDropdown(dropdown) {
  delete dropdown.dataset.align;
  if (!dropdown.open || mobile.matches) return;
  const panel = dropdown.querySelector('.nav-panel').getBoundingClientRect();
  if (panel.right > document.documentElement.clientWidth - 12) dropdown.dataset.align = 'end';
  else if (panel.left < 12) dropdown.dataset.align = 'start';
}
for (const dropdown of navigationDrops) {
  dropdown.querySelector('summary').addEventListener('click', () => {
    if (!dropdown.open) closeDrops(dropdown);
  });
  dropdown.addEventListener('toggle', () => alignDropdown(dropdown));
}
window.addEventListener('resize', () => navigationDrops.filter(dropdown => dropdown.open).forEach(alignDropdown));
document.addEventListener('click', event => {
  if (mobile.matches && expanded() && !header.contains(event.target) && !event.target.closest('dialog')) {
    setMenu(false, links.contains(document.activeElement));
  }
  const link = event.target.closest('a');
  if (!event.target.closest('.nav-drop') || link) closeDrops();
  if (link && header.contains(link) && !link.matches('[data-open-search]') && mobile.matches && expanded()) {
    setMenu(false);
  }
});
document.addEventListener('keydown', event => {
  const active = navigationDrops.find(dropdown => dropdown.open && dropdown.contains(document.activeElement));
  if (event.key === 'Escape' && active && !event.defaultPrevented) {
    event.preventDefault();
    event.stopImmediatePropagation();
    active.open = false;
    active.querySelector('summary').focus();
  }
}, true);
menu.addEventListener('click', () => { if (!expanded()) closeDrops(); });
mobile.addEventListener('change', () => closeDrops());

const connectDialog = (dialog, opener) => {
  const close = dialog.querySelector('[data-close-dialog]');
  close.addEventListener('click', () => dialog.close());
  dialog.addEventListener('close', () => opener()?.focus());
  dialog.addEventListener('click', event => {
    if (event.target !== dialog) return;
    const bounds = dialog.getBoundingClientRect();
    if (event.clientX < bounds.left || event.clientX > bounds.right ||
        event.clientY < bounds.top || event.clientY > bounds.bottom) dialog.close();
  });
};

const searchDialog = document.querySelector('#site-search');
const searchLink = document.querySelector('[data-open-search]');
if (searchDialog && searchLink && 'showModal' in searchDialog) {
  const form = searchDialog.querySelector('[data-overlay-search]');
  const field = form.elements.q;
  const results = searchDialog.querySelector('[data-overlay-results]');
  let pending;
  connectDialog(searchDialog, () => searchLink);
  searchLink.addEventListener('click', event => {
    if (event.ctrlKey || event.metaKey || event.shiftKey || event.altKey) return;
    event.preventDefault();
    searchDialog.showModal();
    field.focus();
  });
  searchDialog.addEventListener('close', () => {
    pending?.abort();
    results.removeAttribute('aria-busy');
  });
  form.addEventListener('submit', async event => {
    event.preventDefault();
    pending?.abort();
    const request = new AbortController();
    pending = request;
    const url = new URL(form.action);
    url.searchParams.set('q', field.value);
    url.searchParams.set('view', 'overlay');
    results.setAttribute('aria-busy', 'true');
    results.textContent = 'Searching…';
    try {
      const response = await fetch(url, { signal: request.signal });
      if (!response.ok) throw new Error('Search request failed');
      const parsed = new DOMParser().parseFromString(await response.text(), 'text/html');
      if (!request.signal.aborted) results.replaceChildren(...parsed.body.childNodes);
    } catch (error) {
      if (error.name !== 'AbortError') form.submit();
    } finally {
      if (pending === request) results.removeAttribute('aria-busy');
    }
  });
}

const assistant = document.querySelector('[data-assistant]');
if (assistant) {
  const controls = [...assistant.querySelectorAll('[data-scenario]')];
  const replies = [...assistant.querySelectorAll('template')];
  const output = assistant.querySelector('[data-assistant-output]');
  const reset = assistant.querySelector('[data-assistant-reset]');
  const clearReply = () => {
    output.replaceChildren();
    controls.forEach(control => control.setAttribute('aria-pressed', 'false'));
  };
  reset.hidden = false;
  reset.addEventListener('click', () => {
    clearReply();
    controls[0].focus();
  });
  controls.forEach((control, index) => {
    control.hidden = false;
    control.addEventListener('click', () => {
      clearReply();
      control.setAttribute('aria-pressed', 'true');
      output.replaceChildren(replies[index].content.cloneNode(true));
    });
  });
}

const viewer = document.querySelector('#gallery-viewer');
const galleryLinks = [...document.querySelectorAll('[data-gallery-image]')];
if (viewer && galleryLinks.length && 'showModal' in viewer) {
  const image = viewer.querySelector('[data-gallery-display]');
  const caption = viewer.querySelector('[data-gallery-caption]');
  let index = 0;
  let origin;
  let swipeStart;
  const show = offset => {
    index = (index + offset + galleryLinks.length) % galleryLinks.length;
    const link = galleryLinks[index];
    image.src = link.href;
    image.alt = link.dataset.caption;
    caption.textContent = `${link.dataset.caption} (${index + 1} of ${galleryLinks.length})`;
  };
  connectDialog(viewer, () => origin);
  galleryLinks.forEach((link, position) => link.addEventListener('click', event => {
    if (event.ctrlKey || event.metaKey || event.shiftKey || event.altKey) return;
    event.preventDefault();
    origin = link;
    index = position;
    show(0);
    viewer.showModal();
  }));
  viewer.querySelector('[data-gallery-prev]').addEventListener('click', () => show(-1));
  viewer.querySelector('[data-gallery-next]').addEventListener('click', () => show(1));
  viewer.addEventListener('keydown', event => {
    if (event.key === 'ArrowLeft' || event.key === 'ArrowRight') {
      event.preventDefault();
      show(event.key === 'ArrowLeft' ? -1 : 1);
    }
  });
  image.addEventListener('pointerdown', event => { swipeStart = event.clientX; });
  image.addEventListener('pointerup', event => {
    const distance = event.clientX - swipeStart;
    if (Math.abs(distance) > 40) show(distance > 0 ? -1 : 1);
    swipeStart = undefined;
  });
}

const submittedForm = document.querySelector('[data-submit-feedback]');
if (submittedForm) {
  const save = submittedForm.querySelector('button[type="submit"], button:not([type])');
  const label = save.textContent;
  submittedForm.addEventListener('submit', event => {
    if (save.disabled) {
      event.preventDefault();
    } else {
      save.disabled = true;
      save.setAttribute('aria-busy', 'true');
      save.textContent = 'Saving enquiry…';
    }
  });
  window.addEventListener('pageshow', () => {
    save.disabled = false;
    save.removeAttribute('aria-busy');
    save.textContent = label;
  });
}

for (const index of document.querySelectorAll('[data-services]')) {
  const chooser = index.querySelector('.service-chooser');
  const buttons = [...chooser.querySelectorAll('button')];
  const panels = [...index.querySelectorAll('.service-option')];
  let selected = 0;

  function select(position) {
    selected = position;
    panels.forEach((panel, i) => { panel.open = i === selected; });
    buttons.forEach((button, i) => button.setAttribute('aria-expanded', String(i === selected)));
  }

  function setLayout(event) {
    const focusInChooser = chooser.contains(document.activeElement);
    const focusInSummary = document.activeElement?.matches('.service-option > summary') &&
      index.contains(document.activeElement);
    chooser.hidden = event.matches;
    if (event.matches) {
      if (focusInChooser) panels[selected].querySelector('summary').focus();
    } else {
      select(selected);
      if (focusInSummary) buttons[selected].focus();
    }
  }

  index.dataset.enhanced = 'true';
  buttons.forEach((button, i) => {
    button.addEventListener('click', () => { index.dataset.interacted = 'true'; select(i); });
    button.addEventListener('keydown', event => {
      if (!['ArrowDown', 'ArrowUp', 'Home', 'End'].includes(event.key)) return;
      event.preventDefault();
      const destination = event.key === 'Home' ? 0 : event.key === 'End' ? buttons.length - 1 :
        (i + (event.key === 'ArrowDown' ? 1 : -1) + buttons.length) % buttons.length;
      index.dataset.interacted = 'true';
      select(destination);
      buttons[destination].focus();
    });
  });
  panels.forEach((panel, i) => {
    const summary = panel.querySelector('summary');
    summary.addEventListener('click', event => {
      event.preventDefault();
      index.dataset.interacted = 'true';
      if (panel.open) {
        panel.open = false;
      } else {
        select(i);
      }
    });
  });
  setLayout(narrowServices);
  narrowServices.addEventListener('change', setLayout);
}
