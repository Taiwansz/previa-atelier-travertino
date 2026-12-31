'use strict';

(() => {
  const find = selector => document.querySelector(selector);
  const list = selector => [...document.querySelectorAll(selector)];
  const root = document.documentElement;
  const header = find('.site-header');
  const pill = find('.site-header__pill');
  const menu = find('#menu-toggle');
  const drawer = find('#mobile-drawer');
  const sticky = find('#mobile-sticky-cta');
  const contact = list('main a[href^="https://wa.me/"],footer a[href^="https://wa.me/"]')
    .filter(link => /WhatsApp/i.test(link.textContent));
  const mobile = matchMedia('(max-width:960px)');
  const reduce = matchMedia('(prefers-reduced-motion:reduce)');
  const hero = find('#inicio');
  const method = find('#metodo');
  const footer = find('footer');
  const review = find('#toggle-revisao');

  if (root.classList.contains('review')) {
    review.addEventListener('click', () => {
      const on = root.classList.toggle('is-revisao');
      review.setAttribute('aria-pressed', String(on));
      review.textContent = on ? 'Ocultar slots' : 'Ver slots (11)';
    });
  }

  function setMenu(open) {
    drawer.hidden = !open;
    menu.setAttribute('aria-expanded', String(open));
    menu.setAttribute('aria-label', open ? 'Fechar menu' : 'Abrir menu');
    update();
  }
  menu.addEventListener('click', () => setMenu(drawer.hidden));
  document.addEventListener('click', event => {
    if (!drawer.hidden && (!header.contains(event.target) || event.target.closest('a'))) setMenu(false);
  });
  document.addEventListener('keydown', event => {
    if (event.key === 'Escape' && !drawer.hidden) {
      setMenu(false);
      menu.focus();
    }
  });
  mobile.addEventListener('change', () => setMenu(false));

  const steps = list('[data-method-step]');
  const photos = list('.method-media picture');
  const description = document.createElement('p');
  description.className = 'method-caption';
  description.setAttribute('aria-live', 'polite');
  find('.method-grid').append(description);
  let selected = -1;
  let byHand = false;
  function stage(index) {
    if (selected === index) return;
    selected = index;
    steps.forEach((button, i) => {
      button.classList.toggle('is-active', i === index);
      button.setAttribute('aria-pressed', String(i === index));
      photos[i].classList.toggle('is-active', i === index);
      photos[i].setAttribute('aria-hidden', String(i !== index));
    });
    find('.method-media figure').dataset.slot = photos[index].dataset.slotName;
    find('#method-stage-label').textContent = steps[index].dataset.stepLabel;
    description.textContent = steps[index].querySelector('.step-btn__desc').textContent.trim();
  }
  steps.forEach((button, i) => button.addEventListener('click', () => {
    byHand = true;
    stage(i);
    update();
  }));
  stage(0);

  const rows = list('.proc-item');
  const previews = list('.proc-stage__layer');
  const titles = list('.proc-trigger');
  let expanded = mobile.matches ? -1 : 0;
  function preview(index) {
    previews.forEach((picture, i) => {
      picture.classList.toggle('is-active', i === index);
      picture.setAttribute('aria-hidden', String(i !== index));
    });
    find('#proc-stage-frame').dataset.slot = previews[index].dataset.slotName;
    find('#proc-stage-label').textContent = previews[index].dataset.label;
  }
  function accordion(index) {
    expanded = index;
    rows.forEach((row, i) => {
      row.classList.toggle('is-active', i === index);
      titles[i].setAttribute('aria-expanded', String(i === index));
      row.querySelector('.proc-panel').hidden = i !== index;
    });
    preview(Math.max(0, index));
  }
  titles.forEach((button, i) => {
    button.addEventListener('click', () => {
      const top = button.getBoundingClientRect().top;
      accordion(i === expanded ? -1 : i);
      // Compensa somente o painel que fechou acima do título tocado.
      const shift = button.getBoundingClientRect().top - top;
      if (Math.abs(shift) >= 0.5) scrollBy({top: shift, behavior: 'instant'});
      update();
    });
    button.addEventListener('pointerenter', e => {
      if (!mobile.matches && e.pointerType === 'mouse') preview(i);
    });
  });
  find('#proc-list').addEventListener('pointerleave', () => preview(Math.max(0, expanded)));
  accordion(expanded);

  function updateContact(top) {
    const show = !mobile.matches || !drawer.hidden || !contact.some(link => {
      const rect = link.getBoundingClientRect();
      return rect.width > 0 && rect.left >= 0 && rect.right <= innerWidth &&
        rect.top >= top + 2 && rect.bottom <= innerHeight - 12;
    });
    if (sticky.getAttribute('aria-hidden') === String(!show)) return;
    sticky.classList.toggle('is-visible', show);
    sticky.setAttribute('aria-hidden', String(!show));
    sticky.tabIndex = show ? 0 : -1;
  }

  let queued = false;
  const clamp = value => Math.min(1, Math.max(0, value));
  function update() {
    queued = false;
    const rect = method.getBoundingClientRect();
    const edge = pill.getBoundingClientRect().bottom;
    const dark = (rect.top <= edge + 16 && rect.bottom > edge + 16) || footer.getBoundingClientRect().top <= edge;
    const tone = dark ? 'dark' : 'light';
    if (header.dataset.polarity !== tone) header.dataset.polarity = tone;
    updateContact(edge);
    if (rect.bottom < 0 || rect.top >= innerHeight) byHand = false;
    if (reduce.matches) return;
    if (rect.top >= -50) {
      const t = clamp(scrollY / hero.offsetHeight);
      hero.style.setProperty('--zoom', (1 + t * .03).toFixed(4));
      hero.style.setProperty('--drift', (t * 5).toFixed(2) + '%');
    }
    if (rect.bottom > 0 && rect.top < innerHeight) {
      const t = clamp((innerHeight - rect.top) / (innerHeight + rect.height));
      method.style.setProperty('--light', (t * 100).toFixed(2) + '%');
      if (!mobile.matches && !byHand) {
        const distances = steps.map(step => {
          const box = step.getBoundingClientRect();
          return Math.abs(box.top + box.height / 2 - innerHeight * .53);
        });
        stage(distances.indexOf(Math.min(...distances)));
      }
    }
  }
  function schedule() {
    if (!queued) requestAnimationFrame(update);
    queued = true;
  }
  let observer;
  function motion() {
    observer?.disconnect();
    root.classList.toggle('motion-ready', !reduce.matches);
    if (!reduce.matches && 'IntersectionObserver' in window) {
      observer = new IntersectionObserver(entries => {
        for (const entry of entries) {
          if (!entry.isIntersecting) continue;
          entry.target.classList.add('is-in');
          observer.unobserve(entry.target);
        }
      });
      list('[data-reveal]:not(.is-in)').forEach(el => observer.observe(el));
    }
    update();
  }
  reduce.addEventListener('change', motion);
  window.addEventListener('scroll', schedule, {passive: true});
  window.addEventListener('resize', schedule);
  window.addEventListener('pageshow', schedule);
  document.fonts.ready.then(schedule);
  if ('ResizeObserver' in window) new ResizeObserver(schedule).observe(document.body);
  motion();
})();


/* Capa editorial + ancora de rolagem dos procedimentos no celular. */
(() => {
  const items = [...document.querySelectorAll('.proc-item')];
  const mobile = matchMedia('(max-width:960px)');
  const reduce = matchMedia('(prefers-reduced-motion:reduce)');
  let timer = 0;
  items.forEach((item, i) => {
    const media = item.querySelector('.proc-panel__mobile-media');
    const name = item.querySelector('.proc-trigger__name')?.textContent.trim() || '';
    const tag = item.querySelector('.proc-trigger__tag')?.textContent.trim() || '';
    if (media && name && !media.querySelector('.proc-cover')) {
      const cover = document.createElement('figcaption');
      cover.className = 'proc-cover';
      cover.setAttribute('aria-hidden', 'true');
      const eyebrow = document.createElement('span');
      eyebrow.className = 'proc-cover__eyebrow';
      eyebrow.textContent = String(i + 1).padStart(2, '0') + (tag ? ' \u00b7 ' + tag : '');
      const title = document.createElement('span');
      title.className = 'proc-cover__title';
      title.textContent = name;
      const note = document.createElement('span');
      note.className = 'proc-cover__note';
      note.textContent = 'Imagem conceitual';
      cover.append(eyebrow, title, note);
      media.append(cover);
    }
    item.querySelector('.proc-trigger')?.addEventListener('click', () => {
      if (!mobile.matches) return;
      clearTimeout(timer);
      timer = setTimeout(() => {
        item.scrollIntoView({ behavior: reduce.matches ? 'auto' : 'smooth', block: 'start' });
      }, 480);
    });
  });
})();
