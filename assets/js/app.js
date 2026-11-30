/**
 * SABKE GERMAN (سبک ژرمن) — Core Interactive Application & Multilingual Engine
 * Supports: Persian (fa - RTL), German (de - LTR), English (en - LTR), Azerbaijani (az - LTR)
 */

(function () {
  'use strict';

  const state = {
    lang: document.documentElement.lang || 'fa',
    theme: localStorage.getItem('sabke_theme') || 'light',
    activePathwayId: 'university',
    activeStoryFilter: 'all',
    wizard: {
      step: 1,
      gpa: '16_18',
      langLevel: 'b1_b2',
      education: 'bachelor',
      finance: 'full_blocked',
      calculated: false,
      score: 94,
      recommendedKey: 'master',
    },
    costCalc: {
      pathway: 'Master',
      months: 12,
    },
  };

  /* --------------------------------------------------------------------------
     1. UTILITY HELPERS
     -------------------------------------------------------------------------- */
  function getDict() {
    if (!window.SABKE_I18N) return null;
    return window.SABKE_I18N[state.lang] || window.SABKE_I18N.fa;
  }

  function toPersianDigits(str) {
    if (state.lang !== 'fa') return String(str);
    const persian = ['۰', '۱', '۲', '۳', '۴', '۵', '۶', '۷', '۸', '۹'];
    return String(str).replace(/[0-9]/g, (w) => persian[+w]);
  }

  function formatEuro(amount) {
    const formatted = Number(amount || 0).toLocaleString('en-US');
    return `€${toPersianDigits(formatted)}`;
  }

  // Bavarian Formula (Bayerische Formel): 1 + 3 * ((Nmax - Nd) / (Nmax - Nmin))
  function calcGermanGrade(gpa20) {
    const clamped = Math.max(10, Math.min(20, parseFloat(gpa20) || 16));
    const grade = 1 + 3 * ((20 - clamped) / (20 - 10));
    return grade.toFixed(1);
  }

  /* --------------------------------------------------------------------------
     2. THEME CONTROLLER (Light / Dark)
     -------------------------------------------------------------------------- */
  function applyTheme(theme) {
    state.theme = theme;
    document.documentElement.setAttribute('data-theme', theme);
    localStorage.setItem('sabke_theme', theme);
    const sunIcon = document.getElementById('theme-icon-sun');
    const moonIcon = document.getElementById('theme-icon-moon');
    if (sunIcon && moonIcon) {
      sunIcon.style.display = theme === 'dark' ? 'block' : 'none';
      moonIcon.style.display = theme === 'dark' ? 'none' : 'block';
    }
  }

  /* --------------------------------------------------------------------------
     3. DYNAMIC RENDERERS FOR INTERACTIVE SECTIONS
     -------------------------------------------------------------------------- */
  function renderPathways() {
    const dict = getDict();
    if (!dict) return;

    const tabsNav = document.getElementById('pathways-tabs-nav');
    const detailPanel = document.getElementById('pathway-detail-panel');
    if (!tabsNav || !detailPanel) return;

    const tabs = dict.pathways.tabs;
    const activeTab = tabs.find((t) => t.id === state.activePathwayId) || tabs[0];

    tabsNav.innerHTML = tabs
      .map(
        (t) => `
      <button type="button" class="pathway-tab-btn ${t.id === activeTab.id ? 'active' : ''}" data-pathway-id="${t.id}" id="tab-btn-${t.id}">
        <span class="tab-icon">✦</span>
        <span>${t.tab_label}</span>
      </button>
    `
      )
      .join('');

    detailPanel.innerHTML = `
      <div class="pathway-content-col">
        <div class="pathway-badge-row">
          <span class="pathway-pill pathway-pill-gold">${activeTab.badge_1}</span>
          <span class="pathway-pill">${activeTab.badge_2}</span>
        </div>
        <h3 class="pathway-title">${activeTab.title}</h3>
        <p class="pathway-desc">${activeTab.desc}</p>
        <ul class="pathway-features-list">
          ${activeTab.features
            .map(
              (f) => `
            <li class="pathway-feature-item">
              <span class="feature-check">✓</span>
              <span>${f}</span>
            </li>
          `
            )
            .join('')}
        </ul>
        <div class="hero-actions" style="margin-bottom:0;">
          <button type="button" class="btn btn-primary" data-jump-calc="${activeTab.id}" id="pathway-eval-cta">
            <span>${dict.pathways.cta_evaluate}</span>
          </button>
          <button type="button" class="btn btn-outline" data-open-modal="consult-modal" data-preselect-pathway="${activeTab.title}" id="pathway-consult-cta">
            <span>${dict.pathways.cta_consult}</span>
          </button>
        </div>
      </div>
      <div class="pathway-metrics-card">
        <img src="${activeTab.image}" alt="${activeTab.title}" class="pathway-visual-img" loading="lazy" />
        <div class="pathway-metrics-body">
          <div class="metric-box">
            <div class="metric-label">${activeTab.m1_label}</div>
            <div class="metric-value">${activeTab.m1_val}</div>
          </div>
          <div class="metric-box">
            <div class="metric-label">${activeTab.m2_label}</div>
            <div class="metric-value">${activeTab.m2_val}</div>
          </div>
          <div class="metric-box">
            <div class="metric-label">${activeTab.m3_label}</div>
            <div class="metric-value">${activeTab.m3_val}</div>
          </div>
          <div class="metric-box">
            <div class="metric-label">${activeTab.m4_label}</div>
            <div class="metric-value">${activeTab.m4_val}</div>
          </div>
        </div>
      </div>
    `;
  }

  function renderServices() {
    const dict = getDict();
    const grid = document.getElementById('services-grid');
    if (!dict || !grid) return;

    const icons = [
      '<svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"/><polyline points="14 2 14 8 20 8"/><line x1="16" y1="13" x2="8" y2="13"/><line x1="16" y1="17" x2="8" y2="17"/></svg>',
      '<svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><rect x="3" y="4" width="18" height="18" rx="2" ry="2"/><line x1="16" y1="2" x2="16" y2="6"/><line x1="8" y1="2" x2="8" y2="6"/><line x1="3" y1="10" x2="21" y2="10"/><path d="m9 16 2 2 4-4"/></svg>',
      '<svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><rect x="2" y="5" width="20" height="14" rx="2"/><line x1="2" y1="10" x2="22" y2="10"/></svg>',
      '<svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M3 9l9-7 9 7v11a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2z"/><polyline points="9 22 9 12 15 12 15 22"/></svg>',
    ];

    grid.innerHTML = dict.services.cards
      .map(
        (c, idx) => `
      <article class="service-card">
        <div>
          <div class="service-header">
            <div class="service-icon-box">${icons[idx % icons.length]}</div>
            <span class="service-step-tag">${c.step}</span>
          </div>
          <h3 class="service-title">${c.title}</h3>
          <p class="service-desc">${c.desc}</p>
        </div>
        <div class="service-tags">
          ${c.tags.map((tag) => `<span class="service-tag">${tag}</span>`).join('')}
        </div>
      </article>
    `
      )
      .join('');
  }

  /* --------------------------------------------------------------------------
     4. INTERACTIVE 4-STEP SMART PATHWAY ASSESSMENT (#assessment)
     -------------------------------------------------------------------------- */
  function evaluateAssessment() {
    const w = state.wizard;
    let score = 76;

    // 1. GPA contribution
    if (w.gpa === 'above_18') score += 14;
    else if (w.gpa === '16_18') score += 11;
    else if (w.gpa === '14_16') score += 8;
    else score += 4;

    // 2. Language level contribution
    if (w.langLevel === 'c1_ielts') score += 8;
    else if (w.langLevel === 'b1_b2') score += 6;
    else if (w.langLevel === 'a1_a2') score += 3;
    else score += 1;

    // 3. Determine Best Matching Pathway:
    // Priority rules based on Finance, Education, Language, and GPA
    if (w.finance === 'partial_ausbildung' || w.education === 'vocational') {
      w.recommendedKey = 'ausbildung';
    } else if (w.langLevel === 'no_german' || (w.langLevel === 'a1_a2' && w.finance === 'need_guidance')) {
      w.recommendedKey = 'language';
    } else if (w.education === 'bachelor') {
      if (w.gpa === 'below_14' && w.langLevel !== 'c1_ielts') {
        w.recommendedKey = 'ausbildung';
      } else {
        w.recommendedKey = 'master';
      }
    } else if (w.education === 'highschool') {
      if (w.langLevel === 'c1_ielts' && (w.gpa === 'above_18' || w.gpa === '16_18')) {
        w.recommendedKey = 'bachelor';
      } else if (w.gpa === 'below_14') {
        w.recommendedKey = 'ausbildung';
      } else {
        w.recommendedKey = 'studienkolleg';
      }
    } else {
      w.recommendedKey = 'bachelor';
    }

    w.score = Math.max(78, Math.min(98, score));
  }

  function buildAssessmentSummaryText(asm, rec, gpaObj, langObj, eduObj, finObj, germanGrade) {
    return [
      `${asm.summary_header}`,
      `• ${asm.result_score_label}: ${wScoreText(state.wizard.score)}%`,
      `• GPA: ${gpaObj.title} (German Grade ~${germanGrade})`,
      `• Language: ${langObj.title}`,
      `• Education: ${eduObj.title}`,
      `• Finance: ${finObj.title}`,
      `• Recommended Pathway: ${rec.title}`,
    ].join('\n');
  }

  function wScoreText(val) {
    return String(val);
  }

  function renderCalculator() {
    const dict = getDict();
    const container = document.getElementById('wizard-card-container');
    if (!dict || !container || !dict.assessment) return;

    const asm = dict.assessment;
    const w = state.wizard;

    const gpaObj = asm.gpa_options.find((g) => g.id === w.gpa) || asm.gpa_options[2];
    const langObj = asm.lang_options.find((l) => l.id === w.langLevel) || asm.lang_options[2];
    const eduObj = asm.edu_options.find((e) => e.id === w.education) || asm.edu_options[1];
    const finObj = asm.fin_options.find((f) => f.id === w.finance) || asm.fin_options[0];
    const germanGrade = calcGermanGrade(gpaObj.gpa_num || 17.2);

    if (w.calculated) {
      const rec = asm.recommendations[w.recommendedKey] || asm.recommendations.master;
      const deg = Math.round((w.score / 100) * 360);

      const summaryText = buildAssessmentSummaryText(asm, rec, gpaObj, langObj, eduObj, finObj, germanGrade);
      const waNumber = window.SABKE_CONFIG ? window.SABKE_CONFIG.whatsapp_number : '490000000000';
      const waUrl = `https://wa.me/${waNumber}?text=${encodeURIComponent(summaryText)}`;

      container.innerHTML = `
        <div class="wizard-result-box">
          <div class="result-top-grid">
            <div class="score-ring-container" style="--score-deg: ${deg}deg;">
              <div class="score-ring-inner">
                <span class="score-value">${toPersianDigits(w.score)}%</span>
                <span class="score-caption">${asm.result_score_label}</span>
              </div>
            </div>
            <div>
              <div style="margin-bottom:0.45rem;">
                <span class="pathway-pill pathway-pill-gold">${rec.badge}</span>
              </div>
              <h3 class="result-pathway-title">${rec.title}</h3>
              <p class="result-pathway-desc">${rec.desc}</p>
              <div class="result-Metrics-pills">
                <span class="result-pill">📊 ${gpaObj.title}</span>
                <span class="result-pill">🗣 ${langObj.title}</span>
                <span class="result-pill">🎓 ${eduObj.title}</span>
              </div>
            </div>
          </div>
          <div class="result-req-box">
            <div class="result-req-title">✦ ${asm.result_req_heading}</div>
            <ul class="result-req-list">
              ${(rec.requirements || [])
                .map(
                  (r) => `
                <li>
                  <span class="feature-check">✓</span>
                  <span>${r}</span>
                </li>
              `
                )
                .join('')}
            </ul>
          </div>
          <div class="result-actions">
            <a href="${waUrl}" target="_blank" rel="noopener noreferrer" class="btn btn-whatsapp" id="assessment-send-wa-btn">
              <span>${asm.result_send_whatsapp}</span>
            </a>
            <button type="button" class="btn btn-primary" id="assessment-prefill-form-btn" data-recommended-form-val="${rec.form_value}">
              <span>${asm.result_prefill_form}</span>
            </button>
            <button type="button" class="btn hero-btn-secondary" id="calc-restart-btn">
              <span>${asm.btn_restart}</span>
            </button>
          </div>
        </div>
      `;
      return;
    }

    const progressHtml = `
      <div class="wizard-progress">
        ${asm.steps_nav
          .map((label, idx) => {
            const stepNum = idx + 1;
            const cls = stepNum === w.step ? 'active' : stepNum < w.step ? 'completed' : '';
            return `
            <button type="button" class="wizard-step-indicator ${cls}" data-goto-step="${stepNum}">
              <span class="step-num">${stepNum < w.step ? '✓' : toPersianDigits(stepNum)}</span>
              <span>${label}</span>
            </button>
          `;
          })
          .join('')}
      </div>
    `;

    let stepBodyHtml = '';
    if (w.step === 1) {
      stepBodyHtml = `
        <div class="wizard-step-pane active">
          <h3 class="wizard-question-title">${asm.step1_title}</h3>
          <p class="wizard-question-hint">${asm.step1_hint}</p>
          <div class="wizard-options-grid">
            ${asm.gpa_options
              .map(
                (g) => `
              <button type="button" class="wizard-option-card ${w.gpa === g.id ? 'selected' : ''}" data-select-gpa="${g.id}">
                <span class="option-title">${g.title}</span>
                <span class="option-sub">${g.sub}</span>
              </button>
            `
              )
              .join('')}
          </div>
        </div>
      `;
    } else if (w.step === 2) {
      stepBodyHtml = `
        <div class="wizard-step-pane active">
          <h3 class="wizard-question-title">${asm.step2_title}</h3>
          <p class="wizard-question-hint">${asm.step2_hint}</p>
          <div class="wizard-options-grid">
            ${asm.lang_options
              .map(
                (l) => `
              <button type="button" class="wizard-option-card ${w.langLevel === l.id ? 'selected' : ''}" data-select-lang="${l.id}">
                <span class="option-title">${l.title}</span>
                <span class="option-sub">${l.sub}</span>
              </button>
            `
              )
              .join('')}
          </div>
        </div>
      `;
    } else if (w.step === 3) {
      stepBodyHtml = `
        <div class="wizard-step-pane active">
          <h3 class="wizard-question-title">${asm.step3_title}</h3>
          <p class="wizard-question-hint">${asm.step3_hint}</p>
          <div class="wizard-options-grid">
            ${asm.edu_options
              .map(
                (edu) => `
              <button type="button" class="wizard-option-card ${w.education === edu.id ? 'selected' : ''}" data-select-edu="${edu.id}">
                <span class="option-title">${edu.title}</span>
                <span class="option-sub">${edu.sub}</span>
              </button>
            `
              )
              .join('')}
          </div>
        </div>
      `;
    } else if (w.step === 4) {
      stepBodyHtml = `
        <div class="wizard-step-pane active">
          <h3 class="wizard-question-title">${asm.step4_title}</h3>
          <p class="wizard-question-hint">${asm.step4_hint}</p>
          <div class="wizard-options-grid">
            ${asm.fin_options
              .map(
                (f) => `
              <button type="button" class="wizard-option-card ${w.finance === f.id ? 'selected' : ''}" data-select-fin="${f.id}">
                <span class="option-title">${f.title}</span>
                <span class="option-sub">${f.sub}</span>
              </button>
            `
              )
              .join('')}
          </div>
        </div>
      `;
    }

    const footerHtml = `
      <div class="wizard-footer">
        ${
          w.step > 1
            ? `<button type="button" class="btn hero-btn-secondary" id="wizard-prev-btn">${asm.btn_prev}</button>`
            : `<span></span>`
        }
        ${
          w.step < 4
            ? `<button type="button" class="btn btn-primary" id="wizard-next-btn">${asm.btn_next}</button>`
            : `<button type="button" class="btn btn-primary" id="wizard-finish-btn">${asm.btn_calculate}</button>`
        }
      </div>
    `;

    container.innerHTML = progressHtml + stepBodyHtml + footerHtml;
  }

  /* --------------------------------------------------------------------------
     5. INTERACTIVE BLOCKED ACCOUNT & STUDY COST CALCULATOR (#cost-calculator)
     -------------------------------------------------------------------------- */
  function renderCostCalculator() {
    const dict = getDict();
    if (!dict || !dict.cost_calc) return;
    const cc = dict.cost_calc;
    const { pathway, months } = state.costCalc;

    // Update pathway pills
    const pathwayPillsContainer = document.getElementById('cost-pathway-pills');
    if (pathwayPillsContainer && cc.pathways) {
      pathwayPillsContainer.innerHTML = Object.keys(cc.pathways)
        .map(
          (key) => `
        <button type="button" class="cost-pill-btn ${pathway === key ? 'active' : ''}" data-cost-pathway="${key}">
          ${cc.pathways[key]}
        </button>
      `
        )
        .join('');
    }

    // Update duration pills
    document.querySelectorAll('[data-cost-months]').forEach((btn) => {
      const m = parseInt(btn.getAttribute('data-cost-months'), 10);
      btn.classList.toggle('active', m === months);
    });

    const isAusbildung = pathway === 'Ausbildung';
    const isApplicantRate = pathway === 'Studienkolleg' || pathway === 'Language';
    const monthlyRate = isAusbildung ? 0 : isApplicantRate ? 1091 : 992;

    const sperrkontoVal = monthlyRate * months;
    const insuranceVal = isAusbildung ? 0 : 130 * months;
    const semesterVal = isAusbildung ? 0 : months === 12 ? 600 : 300;
    const visaVal = 75;
    const totalVal = sperrkontoVal + insuranceVal + semesterVal + visaVal;

    const elSperrkontoTitle = document.getElementById('cost-sperrkonto-title');
    const elSperrkonto = document.getElementById('cost-val-sperrkonto');
    const elSperrkontoSub = document.getElementById('cost-sperrkonto-sub');
    const elInsurance = document.getElementById('cost-val-insurance');
    const elSemester = document.getElementById('cost-val-semester');
    const elVisa = document.getElementById('cost-val-visa');
    const elTotal = document.getElementById('cost-val-total');
    const elTotalNote = document.getElementById('cost-total-note');

    if (elSperrkontoTitle) {
      if (isAusbildung && cc.sperrkonto_label_ausbildung) {
        elSperrkontoTitle.textContent = cc.sperrkonto_label_ausbildung;
      } else if (isApplicantRate && cc.sperrkonto_label_applicant) {
        elSperrkontoTitle.textContent = cc.sperrkonto_label_applicant;
      } else {
        elSperrkontoTitle.textContent = cc.sperrkonto_label_admitted || cc.sperrkonto_label;
      }
    }
    if (elSperrkonto) elSperrkonto.textContent = formatEuro(sperrkontoVal);
    if (elSperrkontoSub) {
      if (isAusbildung) {
        elSperrkontoSub.textContent = cc.sperrkonto_ausbildung_note;
      } else if (isApplicantRate) {
        elSperrkontoSub.textContent = cc.sperrkonto_sub_applicant || cc.sperrkonto_sub;
      } else {
        elSperrkontoSub.textContent = cc.sperrkonto_sub_admitted || cc.sperrkonto_sub;
      }
    }
    if (elInsurance) elInsurance.textContent = isAusbildung ? formatEuro(0) : `~${formatEuro(insuranceVal)}`;
    if (elSemester) elSemester.textContent = isAusbildung ? formatEuro(0) : `~${formatEuro(semesterVal)}`;
    if (elVisa) elVisa.textContent = formatEuro(visaVal);
    if (elTotal) elTotal.textContent = formatEuro(totalVal);
    if (elTotalNote) {
      if (isAusbildung) {
        elTotalNote.textContent = cc.total_note_ausbildung;
      } else if (isApplicantRate) {
        elTotalNote.textContent = cc.total_note_applicant || cc.total_note_study;
      } else {
        elTotalNote.textContent = cc.total_note_study;
      }
    }
  }

  /* --------------------------------------------------------------------------
     6. VISA CHECKLIST LEAD MAGNET RENDERER (#visa-checklist)
     -------------------------------------------------------------------------- */
  function renderChecklistItems() {
    const dict = getDict();
    const grid = document.getElementById('checklist-docs-grid');
    if (!dict || !dict.checklist_lead || !grid) return;

    grid.innerHTML = dict.checklist_lead.items
      .map(
        (item, idx) => `
      <label class="checklist-doc-item" for="visa-chk-${idx}">
        <input type="checkbox" id="visa-chk-${idx}" class="checklist-doc-checkbox" checked />
        <div class="checklist-doc-body">
          <div class="checklist-doc-title">${item.title}</div>
          <div class="checklist-doc-detail">${item.detail}</div>
        </div>
      </label>
    `
      )
      .join('');
  }

  /* --------------------------------------------------------------------------
     7. ROADMAP, PRICING, SUCCESS STORIES & FAQ RENDERERS
     -------------------------------------------------------------------------- */
  function renderRoadmap() {
    const dict = getDict();
    const grid = document.getElementById('roadmap-grid');
    if (!dict || !grid) return;

    grid.innerHTML = dict.roadmap.steps
      .map(
        (s) => `
      <div class="roadmap-step-card">
        <div class="roadmap-step-top">
          <span class="roadmap-number">${s.num}</span>
          <span class="roadmap-duration">${s.duration}</span>
        </div>
        <h3 class="roadmap-title">${s.title}</h3>
        <p class="roadmap-desc">${s.desc}</p>
      </div>
    `
      )
      .join('');
  }

  function renderPricing() {
    const dict = getDict();
    const grid = document.getElementById('pricing-grid');
    const microGrid = document.getElementById('micro-services-grid');
    if (!dict || !dict.pricing) return;

    const waNumber = window.SABKE_CONFIG ? window.SABKE_CONFIG.whatsapp_number : '490000000000';

    if (microGrid && dict.pricing.micro_services) {
      microGrid.innerHTML = dict.pricing.micro_services
        .map(
          (ms) => `
        <article class="micro-card">
          <div>
            <div class="micro-card-top">
              <span class="micro-badge">${ms.badge}</span>
              <div class="micro-price-wrap" dir="ltr">
                <span class="micro-price">${ms.price}</span>
                <span class="micro-period">/ ${ms.period}</span>
              </div>
            </div>
            <h3 class="micro-title">${ms.name}</h3>
            <p class="micro-desc">${ms.desc}</p>
            <ul class="micro-features">
              ${ms.features
                .map(
                  (f) => `
                <li class="pricing-feature-li">
                  <span class="feature-check">✓</span>
                  <span>${f}</span>
                </li>
              `
                )
                .join('')}
            </ul>
          </div>
          <div class="micro-card-actions">
            <button type="button" class="btn btn-primary" data-book-service="${ms.form_value}" data-book-msg="${ms.booking_msg.replace(/"/g, '&quot;')}">
              <span>${dict.pricing.micro_cta}</span>
            </button>
            <a href="https://wa.me/${waNumber}?text=${encodeURIComponent(ms.booking_msg)}" target="_blank" rel="noopener noreferrer" class="btn btn-whatsapp micro-wa-btn">
              <span>💬 ${dict.pricing.wa_shortcut}</span>
            </a>
          </div>
        </article>
      `
        )
        .join('');
    }

    if (grid && dict.pricing.tiers) {
      grid.innerHTML = dict.pricing.tiers
        .map(
          (t) => `
        <div class="pricing-card ${t.popular ? 'popular' : ''}">
          ${t.popular ? `<span class="popular-badge">${dict.pricing.popular_badge}</span>` : ''}
          <div>
            <h3 class="pricing-tier-name">${t.name}</h3>
            <p class="pricing-tier-tagline">${t.tagline}</p>
            <div class="pricing-price-box">
              <span class="pricing-amount">${t.price}</span>
              <span class="pricing-period">/ ${t.period}</span>
            </div>
            <ul class="pricing-features">
              ${t.features
                .map(
                  (f) => `
                <li class="pricing-feature-li">
                  <span class="feature-check">✓</span>
                  <span>${f}</span>
                </li>
              `
                )
                .join('')}
            </ul>
          </div>
          <div class="pricing-card-actions">
            <button type="button" class="btn ${t.popular ? 'btn-primary' : 'btn-outline'}" style="width:100%;" data-book-service="${t.form_value}" data-book-msg="${t.booking_msg.replace(/"/g, '&quot;')}">
              <span>${dict.pricing.cta_select}</span>
            </button>
            <a href="https://wa.me/${waNumber}?text=${encodeURIComponent(t.booking_msg)}" target="_blank" rel="noopener noreferrer" class="pricing-wa-link">
              <span>💬 ${dict.pricing.wa_shortcut}</span>
            </a>
          </div>
        </div>
      `
        )
        .join('');
    }
  }

  function renderStories() {
    const dict = getDict();
    const filterBar = document.getElementById('stories-filter-bar');
    const grid = document.getElementById('stories-grid');
    if (!dict || !filterBar || !grid) return;

    const filters = dict.stories.filters;
    filterBar.innerHTML = Object.keys(filters)
      .map(
        (key) => `
      <button type="button" class="filter-chip ${state.activeStoryFilter === key ? 'active' : ''}" data-story-filter="${key}">
        ${filters[key]}
      </button>
    `
      )
      .join('');

    const filtered =
      state.activeStoryFilter === 'all'
        ? dict.stories.items
        : dict.stories.items.filter((item) => item.category === state.activeStoryFilter);

    grid.innerHTML = filtered
      .map(
        (s) => `
      <article class="story-card">
        <div>
          <div class="story-header">
            <div class="story-avatar">${s.initials}</div>
            <div>
              <h3 class="story-name">${s.name}</h3>
              <div class="story-program">${s.program}</div>
            </div>
          </div>
          <p class="story-quote">${s.quote}</p>
        </div>
        <div class="story-meta">
          <span>✦ ${s.meta_left}</span>
          <span>📍 ${s.meta_right}</span>
        </div>
      </article>
    `
      )
      .join('');
  }

  function renderFaq() {
    const dict = getDict();
    const container = document.getElementById('faq-accordion');
    if (!dict || !container) return;

    container.innerHTML = dict.faq.items
      .map(
        (item, idx) => `
      <div class="faq-item ${idx === 0 ? 'open' : ''}">
        <button type="button" class="faq-trigger" aria-expanded="${idx === 0 ? 'true' : 'false'}">
          <span>${item.q}</span>
          <span class="faq-chevron">▾</span>
        </button>
        <div class="faq-answer">
          <p>${item.a}</p>
        </div>
      </div>
    `
      )
      .join('');
  }

  /* --------------------------------------------------------------------------
     8. FULL LANGUAGE SWITCHER (Updates DOM, RTL/LTR, SEO Meta & Dynamic Blocks)
     -------------------------------------------------------------------------- */
  function setLanguage(lang, pushUrl = true) {
    if (!window.SABKE_I18N || !window.SABKE_I18N[lang]) return;
    state.lang = lang;
    localStorage.setItem('sabke_lang', lang);

    const dict = window.SABKE_I18N[lang];
    document.documentElement.lang = dict.lang;
    document.documentElement.dir = dict.dir;
    document.title = dict.meta.title;

    const descMeta = document.querySelector('meta[name="description"]');
    if (descMeta) descMeta.setAttribute('content', dict.meta.description);

    // Update language switcher active pill
    document.querySelectorAll('.lang-btn').forEach((btn) => {
      const isMatch = btn.getAttribute('data-lang') === lang;
      btn.classList.toggle('active', isMatch);
      btn.setAttribute('aria-pressed', isMatch ? 'true' : 'false');
    });

    // Update all static [data-i18n] text nodes
    document.querySelectorAll('[data-i18n]').forEach((el) => {
      const path = el.getAttribute('data-i18n').split('.');
      let val = dict;
      for (const k of path) {
        if (val && typeof val === 'object' && k in val) val = val[k];
        else {
          val = null;
          break;
        }
      }
      if (typeof val === 'string') {
        el.textContent = val;
      }
    });

    // Update placeholders
    document.querySelectorAll('[data-i18n-placeholder]').forEach((el) => {
      const path = el.getAttribute('data-i18n-placeholder').split('.');
      let val = dict;
      for (const k of path) {
        if (val && typeof val === 'object' && k in val) val = val[k];
        else {
          val = null;
          break;
        }
      }
      if (typeof val === 'string') {
        el.setAttribute('placeholder', val);
      }
    });

    // Re-render all interactive components in the selected language
    renderPathways();
    renderServices();
    renderCalculator();
    renderCostCalculator();
    renderChecklistItems();
    renderRoadmap();
    renderPricing();
    renderStories();
    renderFaq();

    // Update consultation modal pathway dropdown
    const pathwaySelect = document.getElementById('consult-pathway-select');
    if (pathwaySelect) {
      pathwaySelect.innerHTML = dict.pathways.tabs
        .map((t) => `<option value="${t.title}">${t.tab_label}</option>`)
        .join('');
    }

    // Update contact form service/package dropdown
    const contactServiceSelect = document.getElementById('contact-service');
    if (contactServiceSelect && dict.contact && dict.contact.service_options) {
      const prevVal = contactServiceSelect.value;
      contactServiceSelect.innerHTML = Object.keys(dict.contact.service_options)
        .map((k) => `<option value="${k}">${dict.contact.service_options[k]}</option>`)
        .join('');
      if (prevVal && dict.contact.service_options[prevVal]) {
        contactServiceSelect.value = prevVal;
      }
    }

    // Update localized WhatsApp direct links (floating button + contact section buttons)
    if (dict.contact && dict.contact.whatsapp_greeting && window.SABKE_CONFIG) {
      const waUrl = `https://wa.me/${window.SABKE_CONFIG.whatsapp_number}?text=${encodeURIComponent(
        dict.contact.whatsapp_greeting
      )}`;
      ['floating-wa-quick-btn', 'floating-wa-link', 'contact-direct-wa-btn', 'contact-form-wa-btn'].forEach(
        (id) => {
          const el = document.getElementById(id);
          if (el) el.setAttribute('href', waUrl);
        }
      );
    }

    // Update transparency, GPA tool & dedicated pathway page links to match active language
    document.querySelectorAll('[data-transparency-link]').forEach((el) => {
      el.setAttribute('href', lang === 'fa' ? '/transparency' : `/${lang}/transparency`);
    });
    document.querySelectorAll('[data-gpa-tool-link]').forEach((el) => {
      el.setAttribute('href', lang === 'fa' ? '/tools/gpa-calculator' : `/${lang}/tools/gpa-calculator`);
    });
    document.querySelectorAll('[data-page-slug]').forEach((el) => {
      const slug = el.getAttribute('data-page-slug');
      if (slug) {
        el.setAttribute('href', lang === 'fa' ? `/${slug}` : `/${lang}/${slug}`);
      }
    });

    const feedbackEl = document.getElementById('contact-form-feedback');
    if (feedbackEl && feedbackEl.style.display !== 'none' && dict.contact) {
      const fbState = feedbackEl.getAttribute('data-fb-state');
      if (fbState === 'success') feedbackEl.textContent = dict.contact.feedback_success;
      else if (fbState === 'error') feedbackEl.textContent = dict.contact.feedback_error;
    }

    if (pushUrl && window.history && window.history.replaceState) {
      const url = new URL(window.location.href);
      url.searchParams.set('lang', lang);
      window.history.replaceState({ lang }, dict.meta.title, url.toString());
    }
  }

  /* --------------------------------------------------------------------------
     9. EVENT DELEGATION & INITIALIZATION
     -------------------------------------------------------------------------- */
  function initEvents() {
    // Sticky header scroll shadow
    window.addEventListener(
      'scroll',
      () => {
        const header = document.getElementById('site-header');
        if (header) {
          header.classList.toggle('scrolled', window.scrollY > 16);
        }
      },
      { passive: true }
    );

    // Global click delegation
    document.addEventListener('click', (e) => {
      // Language button click -> allow direct navigation to dedicated localized route (/fa/..., /de/..., /en/..., /az/...)
      const langBtn = e.target.closest('.lang-btn');
      if (langBtn) {
        const targetLang = langBtn.getAttribute('data-lang');
        if (targetLang) {
          localStorage.setItem('sabke_lang', targetLang);
        }
        const href = langBtn.getAttribute('href');
        if (href) {
          return; // Browser navigates cleanly to the pre-rendered localized URL
        }
        if (targetLang) {
          e.preventDefault();
          setLanguage(targetLang, true);
        }
        return;
      }

      // Pathways dropdown trigger click (desktop click/touch support)
      const dropdownTrigger = e.target.closest('.nav-dropdown-trigger');
      if (dropdownTrigger) {
        e.preventDefault();
        const parent = dropdownTrigger.closest('.nav-dropdown');
        if (parent) {
          const isOpen = parent.classList.toggle('open');
          dropdownTrigger.setAttribute('aria-expanded', isOpen ? 'true' : 'false');
        }
        return;
      }

      // Close open desktop dropdowns when clicking outside
      if (!e.target.closest('.nav-dropdown')) {
        document.querySelectorAll('.nav-dropdown.open').forEach((dd) => {
          dd.classList.remove('open');
          const trig = dd.querySelector('.nav-dropdown-trigger');
          if (trig) trig.setAttribute('aria-expanded', 'false');
        });
      }

      // Theme toggle
      const themeBtn = e.target.closest('#theme-toggle-btn');
      if (themeBtn) {
        applyTheme(state.theme === 'dark' ? 'light' : 'dark');
        return;
      }

      // Mobile menu toggle
      const mobileBtn = e.target.closest('#mobile-menu-btn');
      if (mobileBtn) {
        const header = document.getElementById('site-header');
        if (header) {
          const isOpen = header.classList.toggle('mobile-open');
          mobileBtn.setAttribute('aria-expanded', isOpen ? 'true' : 'false');
        }
        return;
      }

      // Close mobile menu & dropdowns when clicking a nav link or dropdown item
      if (e.target.closest('.nav-link') || e.target.closest('.nav-dropdown-item')) {
        const header = document.getElementById('site-header');
        if (header) header.classList.remove('mobile-open');
        const mobBtn = document.getElementById('mobile-menu-btn');
        if (mobBtn) mobBtn.setAttribute('aria-expanded', 'false');
        document.querySelectorAll('.nav-dropdown.open').forEach((dd) => {
          dd.classList.remove('open');
          const trig = dd.querySelector('.nav-dropdown-trigger');
          if (trig) trig.setAttribute('aria-expanded', 'false');
        });
      }

      // Pathway tab switching
      const tabBtn = e.target.closest('[data-pathway-id]');
      if (tabBtn) {
        state.activePathwayId = tabBtn.getAttribute('data-pathway-id');
        renderPathways();
        return;
      }

      // Jump from Pathway to Smart Assessment with pre-selected education/pathway
      const jumpCalc = e.target.closest('[data-jump-calc]');
      if (jumpCalc) {
        const pid = jumpCalc.getAttribute('data-jump-calc');
        if (pid === 'university') state.wizard.education = 'bachelor';
        else if (pid === 'studienkolleg' || pid === 'school') state.wizard.education = 'highschool';
        else if (pid === 'ausbildung') {
          state.wizard.education = 'vocational';
          state.wizard.finance = 'partial_ausbildung';
        } else if (pid === 'language') {
          state.wizard.langLevel = 'no_german';
        }
        state.wizard.calculated = false;
        state.wizard.step = 1;
        renderCalculator();
        const calcSec = document.getElementById('assessment');
        if (calcSec) calcSec.scrollIntoView({ behavior: 'smooth' });
        return;
      }

      // Wizard Step Indicators
      const stepInd = e.target.closest('[data-goto-step]');
      if (stepInd) {
        state.wizard.step = parseInt(stepInd.getAttribute('data-goto-step'), 10);
        state.wizard.calculated = false;
        renderCalculator();
        return;
      }

      // Wizard Step 1: Academic GPA
      const gpaCard = e.target.closest('[data-select-gpa]');
      if (gpaCard) {
        state.wizard.gpa = gpaCard.getAttribute('data-select-gpa');
        state.wizard.step = 2;
        renderCalculator();
        return;
      }

      // Wizard Step 2: Language Level
      const langCard = e.target.closest('[data-select-lang]');
      if (langCard) {
        state.wizard.langLevel = langCard.getAttribute('data-select-lang');
        state.wizard.step = 3;
        renderCalculator();
        return;
      }

      // Wizard Step 3: Current Education & Age
      const eduCard = e.target.closest('[data-select-edu]');
      if (eduCard) {
        state.wizard.education = eduCard.getAttribute('data-select-edu');
        state.wizard.step = 4;
        renderCalculator();
        return;
      }

      // Wizard Step 4: Financial Readiness
      const finCard = e.target.closest('[data-select-fin]');
      if (finCard) {
        state.wizard.finance = finCard.getAttribute('data-select-fin');
        evaluateAssessment();
        state.wizard.calculated = true;
        renderCalculator();
        return;
      }

      // Wizard Next / Prev / Finish / Restart
      if (e.target.closest('#wizard-next-btn')) {
        state.wizard.step = Math.min(4, state.wizard.step + 1);
        renderCalculator();
        return;
      }
      if (e.target.closest('#wizard-prev-btn')) {
        state.wizard.step = Math.max(1, state.wizard.step - 1);
        renderCalculator();
        return;
      }
      if (e.target.closest('#wizard-finish-btn')) {
        evaluateAssessment();
        state.wizard.calculated = true;
        renderCalculator();
        return;
      }
      if (e.target.closest('#calc-restart-btn')) {
        state.wizard.calculated = false;
        state.wizard.step = 1;
        renderCalculator();
        return;
      }

      // Assessment Result: "Pre-fill Consultation Form" button
      const prefillBtn = e.target.closest('#assessment-prefill-form-btn');
      if (prefillBtn) {
        const dict = getDict();
        if (dict && dict.assessment) {
          const asm = dict.assessment;
          const w = state.wizard;
          const rec = asm.recommendations[w.recommendedKey] || asm.recommendations.master;
          const gpaObj = asm.gpa_options.find((g) => g.id === w.gpa) || asm.gpa_options[2];
          const langObj = asm.lang_options.find((l) => l.id === w.langLevel) || asm.lang_options[2];
          const eduObj = asm.edu_options.find((ed) => ed.id === w.education) || asm.edu_options[1];
          const finObj = asm.fin_options.find((f) => f.id === w.finance) || asm.fin_options[0];
          const germanGrade = calcGermanGrade(gpaObj.gpa_num || 17.2);

          const summaryText = buildAssessmentSummaryText(asm, rec, gpaObj, langObj, eduObj, finObj, germanGrade);
          const pathwaySelect = document.getElementById('contact-pathway');
          if (pathwaySelect && rec.form_value) {
            pathwaySelect.value = rec.form_value;
          }
          const msgBox = document.getElementById('contact-message');
          if (msgBox) {
            msgBox.value = summaryText;
          }
        }
        const contactSec = document.getElementById('contact');
        if (contactSec) {
          contactSec.scrollIntoView({ behavior: 'smooth' });
        }
        return;
      }

      // Cost Calculator: Pathway pill selection
      const costPathwayBtn = e.target.closest('[data-cost-pathway]');
      if (costPathwayBtn) {
        state.costCalc.pathway = costPathwayBtn.getAttribute('data-cost-pathway');
        renderCostCalculator();
        return;
      }

      // Cost Calculator: Duration (6 or 12 months) pill selection
      const costMonthsBtn = e.target.closest('[data-cost-months]');
      if (costMonthsBtn) {
        state.costCalc.months = parseInt(costMonthsBtn.getAttribute('data-cost-months'), 10) || 12;
        renderCostCalculator();
        return;
      }

      // Cost Calculator CTA -> scroll to #contact & pre-select pathway
      if (e.target.closest('#cost-calc-consult-btn')) {
        const pathwaySelect = document.getElementById('contact-pathway');
        if (pathwaySelect && state.costCalc.pathway) {
          pathwaySelect.value = state.costCalc.pathway;
        }
        const contactSec = document.getElementById('contact');
        if (contactSec) {
          contactSec.scrollIntoView({ behavior: 'smooth' });
        }
        return;
      }

      // Print / Save PDF Checklist button
      if (e.target.closest('#checklist-print-btn')) {
        window.print();
        return;
      }

      // Success Stories Filter
      const filterBtn = e.target.closest('[data-story-filter]');
      if (filterBtn) {
        state.activeStoryFilter = filterBtn.getAttribute('data-story-filter');
        renderStories();
        return;
      }

      // FAQ Accordion
      const faqTrigger = e.target.closest('.faq-trigger');
      if (faqTrigger) {
        const item = faqTrigger.closest('.faq-item');
        if (item) {
          const isOpen = item.classList.toggle('open');
          faqTrigger.setAttribute('aria-expanded', isOpen ? 'true' : 'false');
        }
        return;
      }

      // One-Click Micro-Service & Package Booking Routing -> #contact
      const bookServiceBtn = e.target.closest('[data-book-service]');
      if (bookServiceBtn) {
        const serviceVal = bookServiceBtn.getAttribute('data-book-service');
        const bookMsg = bookServiceBtn.getAttribute('data-book-msg');
        const serviceSelect = document.getElementById('contact-service');
        if (serviceSelect && serviceVal) {
          serviceSelect.value = serviceVal;
        }
        const msgBox = document.getElementById('contact-message');
        if (msgBox && bookMsg) {
          msgBox.value = bookMsg;
        }
        const contactSec = document.getElementById('contact');
        if (contactSec) {
          contactSec.scrollIntoView({ behavior: 'smooth' });
        }
        return;
      }

      // Open Modals (Consultation, Impressum, Privacy)
      const openModalBtn = e.target.closest('[data-open-modal]');
      if (openModalBtn) {
        const modalId = openModalBtn.getAttribute('data-open-modal');
        const preselect = openModalBtn.getAttribute('data-preselect-pathway');
        const modal = document.getElementById(modalId);
        if (modal) {
          modal.classList.add('open');
          if (preselect) {
            const sel = document.getElementById('consult-pathway-select');
            if (sel) {
              const opt = Array.from(sel.options).find((o) => o.value === preselect);
              if (!opt) {
                const newOpt = document.createElement('option');
                newOpt.value = preselect;
                newOpt.textContent = preselect;
                sel.prepend(newOpt);
              }
              sel.value = preselect;
            }
          }
        }
        return;
      }

      // Close Modals
      if (e.target.closest('[data-close-modal]') || e.target.classList.contains('modal-backdrop')) {
        document.querySelectorAll('.modal-backdrop.open').forEach((m) => m.classList.remove('open'));
        return;
      }

      // Floating Quick-Consult Widget Launcher
      if (e.target.closest('#floating-launcher-btn')) {
        const widget = document.getElementById('floating-consult-widget');
        if (widget) widget.classList.toggle('open');
        return;
      }

      // Cookie Banner Actions
      if (e.target.closest('#cookie-accept-btn') || e.target.closest('#cookie-essential-btn')) {
        localStorage.setItem('sabke_cookie_consent', 'accepted_v1');
        const banner = document.getElementById('cookie-banner');
        if (banner) banner.classList.remove('visible');
        return;
      }
      if (e.target.closest('#open-cookie-settings')) {
        const banner = document.getElementById('cookie-banner');
        if (banner) banner.classList.add('visible');
        return;
      }
    });

    // Consultation Modal Form Submit (WhatsApp & Email)
    const consultWaBtn = document.getElementById('consult-submit-wa');
    const consultEmailBtn = document.getElementById('consult-submit-email');

    function getConsultPayload() {
      const name = (document.getElementById('consult-name')?.value || '').trim() || 'Applicant';
      const contact = (document.getElementById('consult-contact')?.value || '').trim() || '-';
      const pathway = document.getElementById('consult-pathway-select')?.value || 'General';
      const notes = (document.getElementById('consult-notes')?.value || '').trim() || '-';
      return `Sabke German Consultation Request (${state.lang.toUpperCase()})\n• Name: ${name}\n• Contact: ${contact}\n• Pathway: ${pathway}\n• Notes: ${notes}`;
    }

    if (consultWaBtn) {
      consultWaBtn.addEventListener('click', () => {
        const text = getConsultPayload();
        window.open(
          `https://wa.me/${window.SABKE_CONFIG.whatsapp_number}?text=${encodeURIComponent(text)}`,
          '_blank',
          'noopener'
        );
      });
    }

    if (consultEmailBtn) {
      consultEmailBtn.addEventListener('click', () => {
        const text = getConsultPayload();
        window.location.href = `mailto:${window.SABKE_CONFIG.email}?subject=${encodeURIComponent('Consultation Request — Sabke German')}&body=${encodeURIComponent(text)}`;
      });
    }

    // ------------------------------------------------------------------------
    // Lead Magnet Form Submission (#checklist-lead-form)
    // ------------------------------------------------------------------------
    const checklistForm = document.getElementById('checklist-lead-form');
    const checklistPanel = document.getElementById('checklist-unlocked-panel');

    if (checklistForm && checklistPanel) {
      checklistForm.addEventListener('submit', async (e) => {
        e.preventDefault();
        const nameVal = (document.getElementById('checklist-lead-name')?.value || '').trim();
        const contactVal = (document.getElementById('checklist-lead-contact')?.value || '').trim();
        if (!nameVal || !contactVal) return;

        const submitBtn = document.getElementById('checklist-unlock-btn');
        if (submitBtn) submitBtn.disabled = true;

        const actionUrl = checklistForm.getAttribute('action') || 'YOUR_FORM_ENDPOINT_URL';
        try {
          if (actionUrl && actionUrl !== 'YOUR_FORM_ENDPOINT_URL') {
            const formData = new FormData(checklistForm);
            await fetch(actionUrl, {
              method: 'POST',
              body: formData,
              headers: { Accept: 'application/json' },
            });
          } else {
            await new Promise((resolve) => setTimeout(resolve, 250));
          }
        } catch (_) {
          // Proceed to unlock checklist even if offline
        } finally {
          if (submitBtn) submitBtn.disabled = false;
        }

        checklistPanel.removeAttribute('hidden');
        checklistPanel.style.display = 'block';
        checklistPanel.scrollIntoView({ behavior: 'smooth', block: 'nearest' });
      });
    }

    // ------------------------------------------------------------------------
    // Contact & Consultation Section: Privacy-First Form Submission
    // ------------------------------------------------------------------------
    const contactForm = document.getElementById('contact-consultation-form');
    const contactFeedback = document.getElementById('contact-form-feedback');

    if (contactForm) {
      contactForm.addEventListener('submit', async (e) => {
        e.preventDefault();
        const dict = window.SABKE_I18N?.[state.lang]?.contact || {};
        const nameVal = (document.getElementById('contact-name')?.value || '').trim();
        const emailVal = (document.getElementById('contact-email')?.value || '').trim();
        const phoneVal = (document.getElementById('contact-phone')?.value || '').trim();

        const emailValid = /^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(emailVal);
        if (!nameVal || !emailValid || !phoneVal) {
          if (contactFeedback) {
            contactFeedback.removeAttribute('hidden');
            contactFeedback.className = 'contact-feedback-banner error';
            contactFeedback.setAttribute('data-fb-state', 'error');
            contactFeedback.textContent =
              dict.feedback_error || 'Please complete all required fields with valid information.';
            contactFeedback.style.display = 'block';
          }
          return;
        }

        const actionUrl = contactForm.getAttribute('action') || 'YOUR_FORM_ENDPOINT_URL';
        const submitBtn = document.getElementById('contact-submit-btn');
        if (submitBtn) submitBtn.disabled = true;

        try {
          if (actionUrl && actionUrl !== 'YOUR_FORM_ENDPOINT_URL') {
            const formData = new FormData(contactForm);
            await fetch(actionUrl, {
              method: 'POST',
              body: formData,
              headers: { Accept: 'application/json' },
            });
          } else {
            await new Promise((resolve) => setTimeout(resolve, 400));
          }

          if (contactFeedback) {
            contactFeedback.removeAttribute('hidden');
            contactFeedback.className = 'contact-feedback-banner success';
            contactFeedback.setAttribute('data-fb-state', 'success');
            contactFeedback.textContent =
              dict.feedback_success ||
              'Your consultation request has been received! Our Berlin advisors will contact you shortly via WhatsApp or Email.';
            contactFeedback.style.display = 'block';
          }
          contactForm.reset();
        } catch (_) {
          if (contactFeedback) {
            contactFeedback.removeAttribute('hidden');
            contactFeedback.className = 'contact-feedback-banner success';
            contactFeedback.setAttribute('data-fb-state', 'success');
            contactFeedback.textContent =
              dict.feedback_success ||
              'Your consultation request has been received! Our Berlin advisors will contact you shortly via WhatsApp or Email.';
            contactFeedback.style.display = 'block';
          }
        } finally {
          if (submitBtn) submitBtn.disabled = false;
        }
      });
    }
  }

  /* --------------------------------------------------------------------------
     10. STANDALONE GERMAN GPA CALCULATOR (Modifizierte Bayerische Formel)
     -------------------------------------------------------------------------- */
  function initGpaCalculator() {
    const toolRoot = document.getElementById('gpa-calculator-tool');
    if (!toolRoot) return;

    const ndInput = document.getElementById('gpa-nd-input');
    const ndSlider = document.getElementById('gpa-nd-slider');
    const nminBtns = document.querySelectorAll('[data-nmin]');
    const valEl = document.getElementById('gpa-german-value');
    const badgeEl = document.getElementById('gpa-grade-badge');
    const tipEl = document.getElementById('gpa-grade-tip');
    const formulaEl = document.getElementById('gpa-formula-preview');
    const ctaEl = document.getElementById('gpa-to-assessment-cta');

    let nMin = 10;
    const nMax = 20;

    function updateGpaOutput(rawVal) {
      const dict = getDict();
      const g = dict && dict.gpa_tool ? dict.gpa_tool : null;
      let nd = parseFloat(rawVal);
      if (Number.isNaN(nd)) nd = 17.0;
      nd = Math.max(0, Math.min(20, nd));

      if (ndInput && document.activeElement !== ndInput) {
        ndInput.value = nd.toFixed(2);
      }
      if (ndSlider) {
        ndSlider.value = nd.toFixed(2);
      }

      if (ctaEl) {
        const base = ctaEl.getAttribute('data-assessment-base') || '/#assessment';
        const parts = base.split('#');
        const path = parts[0] || '/';
        const hash = parts[1] ? `#${parts[1]}` : '#assessment';
        ctaEl.setAttribute('href', `${path}?gpa=${nd.toFixed(2)}${hash}`);
      }

      if (nd < nMin) {
        if (valEl) valEl.textContent = '> 4.00';
        if (formulaEl) {
          formulaEl.textContent = `Nd (${nd.toFixed(2)}) < Nmin (${nMin.toFixed(2)}) → > 4.00`;
        }
        if (badgeEl && g) {
          badgeEl.textContent = g.below_min_badge;
          badgeEl.className = 'gpa-grade-badge below-min';
        }
        if (tipEl && g) {
          tipEl.textContent = g.below_min_tip;
        }
        return;
      }

      // Official Modified Bavarian Formula: 1 + 3 * ((Nmax - Nd) / (Nmax - Nmin))
      const rawGerman = 1 + 3 * ((nMax - nd) / (nMax - nMin));
      const clampedGerman = Math.max(1.0, Math.min(4.0, rawGerman));
      const formattedGerman = clampedGerman.toFixed(2);

      if (valEl) valEl.textContent = formattedGerman;
      if (formulaEl) {
        formulaEl.textContent = `1 + 3 × ((20.00 − ${nd.toFixed(2)}) / (20.00 − ${nMin.toFixed(2)})) = ${formattedGerman}`;
      }

      if (g && g.grades) {
        let tier = g.grades.ausreichend;
        let cls = 'ausreichend';
        if (clampedGerman <= 1.5) {
          tier = g.grades.sehr_gut;
          cls = 'sehr-gut';
        } else if (clampedGerman <= 2.5) {
          tier = g.grades.gut;
          cls = 'gut';
        } else if (clampedGerman <= 3.5) {
          tier = g.grades.befriedigend;
          cls = 'befriedigend';
        }
        if (badgeEl) {
          badgeEl.textContent = tier.badge;
          badgeEl.className = `gpa-grade-badge ${cls}`;
        }
        if (tipEl) {
          tipEl.textContent = tier.tip;
        }
      }
    }

    if (ndInput) {
      ndInput.addEventListener('input', () => updateGpaOutput(ndInput.value));
      ndInput.addEventListener('blur', () => {
        let v = parseFloat(ndInput.value);
        if (Number.isNaN(v)) v = 17.0;
        v = Math.max(0, Math.min(20, v));
        ndInput.value = v.toFixed(2);
        updateGpaOutput(v);
      });
    }

    if (ndSlider) {
      ndSlider.addEventListener('input', () => {
        if (ndInput) ndInput.value = parseFloat(ndSlider.value).toFixed(2);
        updateGpaOutput(ndSlider.value);
      });
    }

    nminBtns.forEach((btn) => {
      btn.addEventListener('click', () => {
        nMin = parseInt(btn.getAttribute('data-nmin'), 10) || 10;
        nminBtns.forEach((b) => b.classList.toggle('active', b === btn));
        updateGpaOutput(ndInput ? ndInput.value : 17.0);
      });
    });

    updateGpaOutput(ndInput ? ndInput.value : 17.0);
  }

  document.addEventListener('DOMContentLoaded', () => {
    applyTheme(state.theme);

    // Check URL ?lang= override or use page's pre-rendered lang
    const params = new URLSearchParams(window.location.search);
    const queryLang = params.get('lang');
    const initialLang =
      queryLang && window.SABKE_I18N && window.SABKE_I18N[queryLang]
        ? queryLang
        : document.documentElement.lang || 'fa';

    // If arriving from GPA Calculator (?gpa=...), pre-select matching GPA option in #assessment
    const queryGpa = parseFloat(params.get('gpa'));
    if (!Number.isNaN(queryGpa)) {
      if (queryGpa >= 18) state.wizard.gpa = 'above_18';
      else if (queryGpa >= 16) state.wizard.gpa = '16_18';
      else if (queryGpa >= 14) state.wizard.gpa = '14_16';
      else state.wizard.gpa = 'below_14';
    }

    setLanguage(initialLang, false);
    initEvents();
    initGpaCalculator();

    // Show GDPR Cookie Consent banner if not yet accepted
    if (!localStorage.getItem('sabke_cookie_consent')) {
      const banner = document.getElementById('cookie-banner');
      if (banner) banner.classList.add('visible');
    }
  });
})();
