/* ==========================================================================
   Direcao A — Atelier Travertino & Luz (js/main.js)
   - Polaridade dinamica do header via elementsFromPoint()
   - Maquina de estados discreta do Metodo Renove-se (click + ScrollTrigger desktop)
   - Holo Active-Dot Split (desktop) + Acordeao progressivo (mobile) para 7 procedimentos
   - Barra sticky mobile exibida SOMENTE apos o CTA do Hero sair da viewport
   - Lenis somente em desktop com ponteiro fino e sem prefers-reduced-motion
   - Fallback nativo 100% operacional caso CDN GSAP/Lenis esteja bloqueada
   ========================================================================== */

(function () {
  'use strict';

  var prefersReduced = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  var isCoarsePointer = window.matchMedia && window.matchMedia('(pointer: coarse)').matches;
  var desktopMq = window.matchMedia('(min-width: 961px)');

  /* ------------------------------------------------------------------------
     1. Barra de Previa Conceitual + Toggle de ?revisao (11 slots)
     ------------------------------------------------------------------------ */
  function initPreviewBar() {
    var bar = document.getElementById('preview-bar');
    var dismissBtn = document.getElementById('dismiss-preview');
    var revisaoBtn = document.getElementById('toggle-revisao');

    if (revisaoBtn) {
      var syncRevisao = function () {
        var active = document.documentElement.classList.contains('is-revisao');
        revisaoBtn.setAttribute('aria-pressed', active ? 'true' : 'false');
        revisaoBtn.textContent = active ? 'Ocultar slots' : 'Ver slots (11)';
      };
      syncRevisao();
      revisaoBtn.addEventListener('click', function () {
        document.documentElement.classList.toggle('is-revisao');
        syncRevisao();
      });
    }

    if (bar && dismissBtn) {
      dismissBtn.addEventListener('click', function () {
        bar.classList.add('is-hidden');
        document.documentElement.style.setProperty('--preview-h', '0px');
      });
    }
  }

  /* ------------------------------------------------------------------------
     2. Menu Mobile (Drawer)
     ------------------------------------------------------------------------ */
  function initMobileMenu() {
    var toggle = document.getElementById('menu-toggle');
    var drawer = document.getElementById('mobile-drawer');
    if (!toggle || !drawer) return;

    function setOpen(open) {
      toggle.setAttribute('aria-expanded', open ? 'true' : 'false');
      toggle.setAttribute('aria-label', open ? 'Fechar menu' : 'Abrir menu');
      drawer.hidden = !open;
    }

    toggle.addEventListener('click', function () {
      var isOpen = toggle.getAttribute('aria-expanded') === 'true';
      setOpen(!isOpen);
    });

    drawer.querySelectorAll('a').forEach(function (link) {
      link.addEventListener('click', function () {
        setOpen(false);
      });
    });

    document.addEventListener('keydown', function (ev) {
      if (ev.key === 'Escape' && toggle.getAttribute('aria-expanded') === 'true') {
        setOpen(false);
        toggle.focus();
      }
    });
  }

  /* ------------------------------------------------------------------------
     3. Polaridade Dinamica do Header via elementsFromPoint()
     ------------------------------------------------------------------------ */
  function initHeaderPolarity() {
    var header = document.querySelector('[data-hdr]');
    if (!header) return;

    var rafId = 0;

    function updatePolarity() {
      rafId = 0;
      var pill = header.querySelector('.site-header__pill');
      var rect = pill ? pill.getBoundingClientRect() : header.getBoundingClientRect();
      var sampleX = Math.max(10, Math.round(window.innerWidth * 0.5));
      var sampleY = Math.max(10, Math.round(rect.top + rect.height * 0.5));

      var stack = document.elementsFromPoint ? document.elementsFromPoint(sampleX, sampleY) : [];
      var polarity = 'light';

      for (var i = 0; i < stack.length; i++) {
        var el = stack[i];
        if (header.contains(el)) continue;
        var themed = el.closest ? el.closest('[data-theme]') : null;
        if (themed) {
          polarity = themed.getAttribute('data-theme') === 'dark' ? 'dark' : 'light';
          break;
        }
      }

      if (header.getAttribute('data-polarity') !== polarity) {
        header.setAttribute('data-polarity', polarity);
      }
    }

    function schedule() {
      if (!rafId) {
        rafId = window.requestAnimationFrame(updatePolarity);
      }
    }

    updatePolarity();
    window.addEventListener('scroll', schedule, { passive: true });
    window.addEventListener('resize', schedule, { passive: true });
  }

  /* ------------------------------------------------------------------------
     4. Metodo Renove-se (3 Etapas Discretas)
     ------------------------------------------------------------------------ */
  function initMethodSteps() {
    var buttons = Array.prototype.slice.call(document.querySelectorAll('[data-method-step]'));
    var labelEl = document.getElementById('method-stage-label');
    if (!buttons.length) return null;

    var current = 0;

    function setActive(index) {
      var safe = Math.max(0, Math.min(buttons.length - 1, index));
      current = safe;
      buttons.forEach(function (btn, idx) {
        var active = idx === safe;
        btn.classList.toggle('is-active', active);
        btn.setAttribute('aria-selected', active ? 'true' : 'false');
        if (active && labelEl) {
          labelEl.textContent = btn.getAttribute('data-step-label') || '';
        }
      });
    }

    buttons.forEach(function (btn, idx) {
      btn.addEventListener('click', function () {
        setActive(idx);
      });
    });

    setActive(0);
    return { setActive: setActive, getCurrent: function () { return current; } };
  }

  /* ------------------------------------------------------------------------
     5. Os 7 Procedimentos (Holo Active-Dot Desktop + Acordeao Mobile)
     ------------------------------------------------------------------------ */
  function initProcedures() {
    var items = Array.prototype.slice.call(document.querySelectorAll('.proc-item'));
    var layers = Array.prototype.slice.call(document.querySelectorAll('.proc-stage__layer'));
    var stageLabel = document.getElementById('proc-stage-label');
    var stageFrame = document.getElementById('proc-stage-frame');
    if (!items.length) return;

    function activate(index) {
      items.forEach(function (item, idx) {
        var isTarget = idx === index;
        var trigger = item.querySelector('.proc-trigger');
        var panel = item.querySelector('.proc-panel');
        item.classList.toggle('is-active', isTarget);
        if (trigger) trigger.setAttribute('aria-expanded', isTarget ? 'true' : 'false');
        if (panel) panel.hidden = !isTarget;
      });

      layers.forEach(function (layer, idx) {
        var isTarget = idx === index;
        layer.classList.toggle('is-active', isTarget);
        if (isTarget) {
          if (stageLabel) {
            stageLabel.textContent = layer.getAttribute('data-label') || '';
          }
          if (stageFrame) {
            var slotName = layer.getAttribute('data-slot-name') || '';
            if (slotName) {
              stageFrame.setAttribute('data-slot', slotName);
            }
          }
        }
      });
    }

    items.forEach(function (item, idx) {
      var trigger = item.querySelector('.proc-trigger');
      if (!trigger) return;

      trigger.addEventListener('click', function () {
        activate(idx);
      });

      // Desktop hover-to-preview fluido sem hijacking em touch
      trigger.addEventListener('mouseenter', function () {
        if (desktopMq.matches && !isCoarsePointer) {
          activate(idx);
        }
      });
    });

    activate(0);
  }

  /* ------------------------------------------------------------------------
     6. Barra Sticky Mobile — visivel SOMENTE apos sair do Hero CTA
     ------------------------------------------------------------------------ */
  function initMobileStickyBar() {
    var sticky = document.getElementById('mobile-sticky-cta');
    var heroSentinel = document.getElementById('hero-cta-sentinel');
    if (!sticky || !heroSentinel) return;

    var stickyLink = sticky.querySelector('a');

    function setVisible(visible) {
      sticky.classList.toggle('is-visible', visible);
      sticky.setAttribute('aria-hidden', visible ? 'false' : 'true');
      if (stickyLink) {
        stickyLink.setAttribute('tabindex', visible ? '0' : '-1');
      }
    }

    setVisible(false);

    if ('IntersectionObserver' in window) {
      var observer = new IntersectionObserver(
        function (entries) {
          entries.forEach(function (entry) {
            var passedHero = !entry.isIntersecting && entry.boundingClientRect.bottom < 80;
            setVisible(passedHero);
          });
        },
        { threshold: 0.05 }
      );
      observer.observe(heroSentinel);
    } else {
      window.addEventListener(
        'scroll',
        function () {
          setVisible(window.scrollY > window.innerHeight * 0.72);
        },
        { passive: true }
      );
    }
  }

  /* ------------------------------------------------------------------------
     7. Micro-feedback tatil imediato (pointerdown)
     ------------------------------------------------------------------------ */
  function initTactileFeedback() {
    document.addEventListener(
      'pointerdown',
      function (ev) {
        var target = ev.target && ev.target.closest ? ev.target.closest('.cta-btn, .outline-btn') : null;
        if (!target) return;
        target.classList.add('is-pressed');
        window.setTimeout(function () {
          target.classList.remove('is-pressed');
        }, 160);
      },
      { passive: true }
    );
  }

  /* ------------------------------------------------------------------------
     8. Motion & Scrollytelling (GSAP/Lenis + Fallback nativo zero-erro)
     ------------------------------------------------------------------------ */
  function initMotion(methodApi) {
    var revealEls = Array.prototype.slice.call(document.querySelectorAll('[data-reveal]'));

    if (prefersReduced) {
      revealEls.forEach(function (el) {
        el.classList.add('is-in');
      });
      return;
    }

    // Fallback nativo garantido por IntersectionObserver
    if ('IntersectionObserver' in window) {
      var revealObserver = new IntersectionObserver(
        function (entries, obs) {
          entries.forEach(function (entry) {
            if (entry.isIntersecting) {
              entry.target.classList.add('is-in');
              obs.unobserve(entry.target);
            }
          });
        },
        { threshold: 0.14, rootMargin: '0px 0px -40px 0px' }
      );
      revealEls.forEach(function (el) {
        revealObserver.observe(el);
      });
    } else {
      revealEls.forEach(function (el) {
        el.classList.add('is-in');
      });
    }

    // Lenis exclusivamente em desktop com ponteiro fino (nunca trava scroll touch no iOS)
    var lenis = null;
    if (typeof window.Lenis === 'function' && desktopMq.matches && !isCoarsePointer) {
      try {
        lenis = new window.Lenis({
          duration: 1.05,
          easing: function (t) {
            return Math.min(1, 1.001 - Math.pow(2, -10 * t));
          },
          smoothWheel: true,
          smoothTouch: false
        });
      } catch (_err) {
        lenis = null;
      }
    }

    // GSAP + ScrollTrigger (se CDN carregou no browser)
    if (window.gsap && window.ScrollTrigger) {
      var gsap = window.gsap;
      var ScrollTrigger = window.ScrollTrigger;
      gsap.registerPlugin(ScrollTrigger);

      if (lenis) {
        lenis.on('scroll', ScrollTrigger.update);
        gsap.ticker.add(function (time) {
          lenis.raf(time * 1000);
        });
        gsap.ticker.lagSmoothing(0);
      }

      // Entrada sutil do Hero-Poster
      gsap.from('.hero__brand-word, .hero__italic-word, .hero__subtitle, .hero__pillars, .hero__actions', {
        y: 22,
        opacity: 0,
        duration: 0.85,
        stagger: 0.08,
        ease: 'power3.out',
        clearProps: 'transform,opacity'
      });

      // Parallax leve da camada travertino no desktop
      if (desktopMq.matches && !isCoarsePointer) {
        gsap.to('.hero__texture', {
          yPercent: 10,
          ease: 'none',
          scrollTrigger: {
            trigger: '#inicio',
            start: 'top top',
            end: 'bottom top',
            scrub: true
          }
        });

        // Sincronizacao suave de leitura das 3 etapas do Metodo Renove-se sem sobrescrever clique manual
        if (methodApi) {
          var lastScrollIdx = 0;
          ScrollTrigger.create({
            trigger: '#metodo',
            start: 'top 42%',
            end: 'bottom 58%',
            onUpdate: function (self) {
              var idx = self.progress < 0.34 ? 0 : self.progress < 0.68 ? 1 : 2;
              if (idx !== lastScrollIdx) {
                lastScrollIdx = idx;
                methodApi.setActive(idx);
              }
            }
          });
        }
      }
    } else if (lenis) {
      var raf = function (time) {
        lenis.raf(time);
        window.requestAnimationFrame(raf);
      };
      window.requestAnimationFrame(raf);
    }
  }

  document.addEventListener('DOMContentLoaded', function () {
    initPreviewBar();
    initMobileMenu();
    initHeaderPolarity();
    var methodApi = initMethodSteps();
    initProcedures();
    initMobileStickyBar();
    initTactileFeedback();
    initMotion(methodApi);
  });
})();
