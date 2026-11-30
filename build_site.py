#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Sabke German (سبک ژرمن) — Static Multilingual Jamstack Builder
Generates:
  - /index.html (Persian default, RTL)
  - /fa/index.html (Persian, RTL)
  - /de/index.html (German, LTR)
  - /en/index.html (English, LTR)
  - /az/index.html (Azerbaijani, LTR)
  - /impressum/index.html (German § 5 DDG / TMG Legal Notice)
  - /datenschutz/index.html (GDPR / DSGVO Privacy Policy covering forms, WhatsApp & PDF uploads)
  - /assets/js/i18n-data.js
  - /sitemap.xml
  - /robots.txt
  - /llms.txt (AEO / AI Search Engine Optimization)
"""

import json
import os
from html import escape
from urllib.parse import quote
from i18n.translations import SITE_CONFIG, TRANSLATIONS

ROOT_DIR = os.path.dirname(os.path.abspath(__file__))

with open(os.path.join(ROOT_DIR, "data", "universities.json"), "r", encoding="utf-8") as _uni_file:
    UNIVERSITIES_DATA = json.load(_uni_file)

UNIVERSITY_SLUGS = tuple(u["slug"] for u in UNIVERSITIES_DATA["universities"])


def build_json_ld(lang_code: str, d: dict, is_root: bool = False) -> str:
    domain = SITE_CONFIG["domain"]
    page_url = f"{domain}/" if is_root else f"{domain}/{lang_code}"
    org_name = "Sabke German (سبک ژرمن)" if lang_code == "fa" else "Sabke German"
    alt_names = (
        ["Sabke German", "سبک ژرمن", "Sabke German Bildungsberatung"]
        if lang_code == "fa"
        else ["Sabke German", "Sabke German Bildungsberatung"]
    )
    org_schema = {
        "@context": "https://schema.org",
        "@type": "EducationalOrganization",
        "@id": f"{domain}/#organization",
        "name": org_name,
        "legalName": SITE_CONFIG["legal_name"],
        "alternateName": alt_names,
        "url": page_url,
        "logo": f"{domain}/assets/images/favicon.svg",
        "image": f"{domain}/assets/images/hero-campus.jpg",
        "description": d["meta"]["description"],
        "email": SITE_CONFIG["email"],
        "telephone": SITE_CONFIG["phone"],
        "address": {
            "@type": "PostalAddress",
            "streetAddress": SITE_CONFIG["street_address"],
            "addressLocality": "Berlin",
            "postalCode": "10707",
            "addressCountry": "DE",
        },
        "areaServed": ["DE", "IR", "AZ", "AT", "CH"],
        "availableLanguage": ["Persian", "German", "English", "Azerbaijani"],
        "sameAs": [
            f"https://t.me/{SITE_CONFIG['telegram_handle']}",
            f"https://wa.me/{SITE_CONFIG['whatsapp_number']}",
        ],
    }

    breadcrumb_schema = {
        "@context": "https://schema.org",
        "@type": "BreadcrumbList",
        "itemListElement": [
            {
                "@type": "ListItem",
                "position": 1,
                "name": d["nav"]["brand_name"],
                "item": page_url,
            }
        ],
    }

    faq_schema = {
        "@context": "https://schema.org",
        "@type": "FAQPage",
        "mainEntity": [
            {
                "@type": "Question",
                "name": item["q"],
                "acceptedAnswer": {
                    "@type": "Answer",
                    "text": item["a"],
                },
            }
            for item in d["faq"]["items"]
        ],
    }

    howto_schema = {
        "@context": "https://schema.org",
        "@type": "HowTo",
        "name": d["roadmap"]["title"],
        "description": d["roadmap"]["subtitle"],
        "step": [
            {
                "@type": "HowToStep",
                "position": idx + 1,
                "name": s["title"],
                "text": s["desc"],
            }
            for idx, s in enumerate(d["roadmap"]["steps"])
        ],
    }

    return "\n  ".join(
        f'<script type="application/ld+json">\n{json.dumps(s, ensure_ascii=False, indent=2)}\n</script>'
        for s in (org_schema, breadcrumb_schema, faq_schema, howto_schema)
    )


def render_page_html(lang_code: str, is_root: bool = False) -> str:
    d = TRANSLATIONS[lang_code]
    domain = SITE_CONFIG["domain"]
    canonical_url = f"{domain}/" if is_root else f"{domain}/{lang_code}"
    active_tab = d["pathways"]["tabs"][0]
    wa_direct_url = f"https://wa.me/{SITE_CONFIG['whatsapp_number']}?text={quote(d['contact']['whatsapp_greeting'])}"

    # Pre-render pathway tabs
    pathway_tabs_html = "\n".join(
        [
            f'''          <button type="button" class="pathway-tab-btn {'active' if idx == 0 else ''}" data-pathway-id="{t['id']}" id="tab-btn-{t['id']}">
            <span class="tab-icon">✦</span>
            <span>{escape(t['tab_label'])}</span>
          </button>'''
            for idx, t in enumerate(d["pathways"]["tabs"])
        ]
    )

    pathway_features_html = "\n".join(
        [
            f'''              <li class="pathway-feature-item">
                <span class="feature-check">✓</span>
                <span>{escape(feat)}</span>
              </li>'''
            for feat in active_tab["features"]
        ]
    )

    # Pre-render services cards
    service_icons = [
        '<svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"/><polyline points="14 2 14 8 20 8"/><line x1="16" y1="13" x2="8" y2="13"/><line x1="16" y1="17" x2="8" y2="17"/></svg>',
        '<svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><rect x="3" y="4" width="18" height="18" rx="2" ry="2"/><line x1="16" y1="2" x2="16" y2="6"/><line x1="8" y1="2" x2="8" y2="6"/><line x1="3" y1="10" x2="21" y2="10"/><path d="m9 16 2 2 4-4"/></svg>',
        '<svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><rect x="2" y="5" width="20" height="14" rx="2"/><line x1="2" y1="10" x2="22" y2="10"/></svg>',
        '<svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M3 9l9-7 9 7v11a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2z"/><polyline points="9 22 9 12 15 12 15 22"/></svg>',
    ]
    services_html = "\n".join(
        [
            f'''          <article class="service-card">
            <div>
              <div class="service-header">
                <div class="service-icon-box">{service_icons[i % len(service_icons)]}</div>
                <span class="service-step-tag">{escape(c['step'])}</span>
              </div>
              <h3 class="service-title">{escape(c['title'])}</h3>
              <p class="service-desc">{escape(c['desc'])}</p>
            </div>
            <div class="service-tags">
              {''.join(f'<span class="service-tag">{escape(tag)}</span>' for tag in c['tags'])}
            </div>
          </article>'''
            for i, c in enumerate(d["services"]["cards"])
        ]
    )

    # Pre-render Roadmap
    roadmap_html = "\n".join(
        [
            f'''          <div class="roadmap-step-card">
            <div class="roadmap-step-top">
              <span class="roadmap-number">{escape(s['num'])}</span>
              <span class="roadmap-duration">{escape(s['duration'])}</span>
            </div>
            <h3 class="roadmap-title">{escape(s['title'])}</h3>
            <p class="roadmap-desc">{escape(s['desc'])}</p>
          </div>'''
            for s in d["roadmap"]["steps"]
        ]
    )

    # Pre-render Initial & Micro-Services (€29, €59, €99)
    micro_services_html = "\n".join(
        [
            f'''          <article class="micro-card">
            <div>
              <div class="micro-card-top">
                <span class="micro-badge">{escape(ms['badge'])}</span>
                <div class="micro-price-wrap" dir="ltr">
                  <span class="micro-price">{escape(ms['price'])}</span>
                  <span class="micro-period">/ {escape(ms['period'])}</span>
                </div>
              </div>
              <h3 class="micro-title">{escape(ms['name'])}</h3>
              <p class="micro-desc">{escape(ms['desc'])}</p>
              <ul class="micro-features">
                {''.join(f'<li class="pricing-feature-li"><span class="feature-check">✓</span><span>{escape(feat)}</span></li>' for feat in ms['features'])}
              </ul>
            </div>
            <div class="micro-card-actions">
              <button type="button" class="btn btn-primary" data-book-service="{escape(ms['form_value'])}" data-book-msg="{escape(ms['booking_msg'])}">
                <span>{escape(d['pricing']['micro_cta'])}</span>
              </button>
              <a href="https://wa.me/{SITE_CONFIG['whatsapp_number']}?text={quote(ms['booking_msg'])}" target="_blank" rel="noopener noreferrer" class="btn btn-whatsapp micro-wa-btn">
                <span>💬 {escape(d['pricing']['wa_shortcut'])}</span>
              </a>
            </div>
          </article>'''
            for ms in d["pricing"]["micro_services"]
        ]
    )

    # Pre-render Full Pricing Tiers (€950, €1,850, €2,950)
    pricing_html = "\n".join(
        [
            f'''          <div class="pricing-card {'popular' if t['popular'] else ''}">
            {f'<span class="popular-badge">{escape(d["pricing"]["popular_badge"])}</span>' if t['popular'] else ''}
            <div>
              <h3 class="pricing-tier-name">{escape(t['name'])}</h3>
              <p class="pricing-tier-tagline">{escape(t['tagline'])}</p>
              <div class="pricing-price-box">
                <span class="pricing-amount">{escape(t['price'])}</span>
                <span class="pricing-period">/ {escape(t['period'])}</span>
              </div>
              <ul class="pricing-features">
                {''.join(f'<li class="pricing-feature-li"><span class="feature-check">✓</span><span>{escape(feat)}</span></li>' for feat in t['features'])}
              </ul>
            </div>
            <div class="pricing-card-actions">
              <button type="button" class="btn {'btn-primary' if t['popular'] else 'btn-outline'}" style="width:100%;" data-book-service="{escape(t['form_value'])}" data-book-msg="{escape(t['booking_msg'])}">
                <span>{escape(d['pricing']['cta_select'])}</span>
              </button>
              <a href="https://wa.me/{SITE_CONFIG['whatsapp_number']}?text={quote(t['booking_msg'])}" target="_blank" rel="noopener noreferrer" class="pricing-wa-link">
                <span>💬 {escape(d['pricing']['wa_shortcut'])}</span>
              </a>
            </div>
          </div>'''
            for t in d["pricing"]["tiers"]
        ]
    )

    # Pre-render Success Stories
    stories_filters_html = "\n".join(
        [
            f'''          <button type="button" class="filter-chip {'active' if k == 'all' else ''}" data-story-filter="{k}">{escape(v)}</button>'''
            for k, v in d["stories"]["filters"].items()
        ]
    )
    stories_cards_html = "\n".join(
        [
            f'''          <article class="story-card">
            <div>
              <div class="story-header">
                <div class="story-avatar">{escape(s['initials'])}</div>
                <div>
                  <h3 class="story-name">{escape(s['name'])}</h3>
                  <div class="story-program">{escape(s['program'])}</div>
                </div>
              </div>
              <p class="story-quote">{escape(s['quote'])}</p>
            </div>
            <div class="story-meta">
              <span>✦ {escape(s['meta_left'])}</span>
              <span>📍 {escape(s['meta_right'])}</span>
            </div>
          </article>'''
            for s in d["stories"]["items"]
        ]
    )

    # Pre-render FAQ Accordion
    faq_html = "\n".join(
        [
            f'''          <div class="faq-item {'open' if idx == 0 else ''}">
            <button type="button" class="faq-trigger" aria-expanded="{'true' if idx == 0 else 'false'}">
              <span>{escape(item['q'])}</span>
              <span class="faq-chevron">▾</span>
            </button>
            <div class="faq-answer">
              <p>{escape(item['a'])}</p>
            </div>
          </div>'''
            for idx, item in enumerate(d["faq"]["items"])
        ]
    )

    # Pre-render 4-Step Smart Assessment Step 1 (Academic GPA)
    asm = d["assessment"]
    asm_steps_html = "\n".join(
        [
            f'''            <button type="button" class="wizard-step-indicator {'active' if i == 0 else ''}" data-goto-step="{i + 1}">
              <span class="step-num">{i + 1}</span>
              <span>{escape(lbl)}</span>
            </button>'''
            for i, lbl in enumerate(asm["steps_nav"])
        ]
    )
    asm_gpa_html = "\n".join(
        [
            f'''              <button type="button" class="wizard-option-card {'selected' if g['id'] == '16_18' else ''}" data-select-gpa="{g['id']}">
                <span class="option-title">{escape(g['title'])}</span>
                <span class="option-sub">{escape(g['sub'])}</span>
              </button>'''
            for g in asm["gpa_options"]
        ]
    )

    # Pre-render Cost Calculator (Default: Master, 12 Months)
    cc = d["cost_calc"]
    cost_pathway_btns_html = "\n".join(
        [
            f'''              <button type="button" class="cost-pill-btn {'active' if k == 'Master' else ''}" data-cost-pathway="{k}">{escape(v)}</button>'''
            for k, v in cc["pathways"].items()
        ]
    )

    # Pre-render Visa Checklist Items
    cl = d["checklist_lead"]
    checklist_items_html = "\n".join(
        [
            f'''              <label class="checklist-doc-item">
                <input type="checkbox" class="checklist-doc-checkbox" checked />
                <div class="checklist-doc-body">
                  <div class="checklist-doc-title">{escape(item['title'])}</div>
                  <div class="checklist-doc-detail">{escape(item['detail'])}</div>
                </div>
              </label>'''
            for item in cl["items"]
        ]
    )

    json_ld_block = build_json_ld(lang_code, d, is_root=is_root)
    p_prefix = "" if lang_code == "fa" else f"/{lang_code}"

    return f"""<!DOCTYPE html>
<html lang="{d['lang']}" dir="{d['dir']}" data-theme="light">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>{escape(d['meta']['title'])}</title>
  <meta name="description" content="{escape(d['meta']['description'])}" />
  <meta name="keywords" content="{escape(d['meta']['keywords'])}" />
  <meta name="robots" content="index, follow, max-image-preview:large" />
  <meta name="theme-color" content="#0F172A" />

  <!-- Canonical & Multilingual Hreflang Annotations -->
  <link rel="canonical" href="{canonical_url}" />
  <link rel="alternate" hreflang="fa" href="{domain}/fa" />
  <link rel="alternate" hreflang="de" href="{domain}/de" />
  <link rel="alternate" hreflang="en" href="{domain}/en" />
  <link rel="alternate" hreflang="az" href="{domain}/az" />
  <link rel="alternate" hreflang="x-default" href="{domain}/" />

  <!-- OpenGraph / Social Metadata -->
  <meta property="og:type" content="website" />
  <meta property="og:site_name" content="{'Sabke German (سبک ژرمن)' if lang_code == 'fa' else 'Sabke German'}" />
  <meta property="og:title" content="{escape(d['meta']['title'])}" />
  <meta property="og:description" content="{escape(d['meta']['description'])}" />
  <meta property="og:url" content="{canonical_url}" />
  <meta property="og:locale" content="{d['locale']}" />
  <meta property="og:image" content="{domain}/assets/images/hero-campus.jpg" />
  <meta name="twitter:card" content="summary_large_image" />
  <meta name="twitter:title" content="{escape(d['meta']['title'])}" />
  <meta name="twitter:description" content="{escape(d['meta']['description'])}" />
  <meta name="twitter:image" content="{domain}/assets/images/hero-campus.jpg" />

  <!-- Favicon & AI Discovery -->
  <link rel="icon" type="image/svg+xml" href="/assets/images/favicon.svg" />
  <link rel="alternate" type="text/plain" href="/llms.txt" title="LLMs.txt AI Summary" />
  <link rel="alternate" type="text/plain" href="/llms-full.txt" title="LLMs-Full.txt Complete AI Knowledge Base" />

  <!-- Google Fonts: Vazirmatn (Persian RTL) + Plus Jakarta Sans & Inter (DE/EN/AZ LTR) -->
  <link rel="preconnect" href="https://fonts.googleapis.com" />
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
  <link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=Plus+Jakarta+Sans:wght@500;600;700;800&family=Vazirmatn:wght@400;500;600;700;800&display=swap" rel="stylesheet" />

  <!-- Stylesheet -->
  <link rel="stylesheet" href="/assets/css/styles.css" />

  <!-- JSON-LD Structured Data (EducationalOrganization + BreadcrumbList + FAQPage + HowTo) -->
  {json_ld_block}

  <!-- Vercel Web Analytics -->
  <script defer src="/_vercel/insights/script.js"></script>
</head>
<body>
  <!-- Subtle German Flag Top Accent Bar -->
  <div class="german-tricolor-bar" aria-hidden="true"></div>

  <!-- ========================================================================
       STICKY HEADER & MULTILINGUAL NAVIGATION (Single-Row 5-Item Desktop Bar)
       ======================================================================== -->
  <header class="site-header" id="site-header">
    <div class="container header-inner">
      <a href="/{'' if lang_code == 'fa' else lang_code}" class="brand-logo" aria-label="Sabke German Home">
        <img src="/assets/images/favicon.svg" alt="Sabke German Crest" class="brand-crest" width="42" height="42" />
        <div class="brand-text">
          <span class="brand-name" data-i18n="nav.brand_name">{escape(d['nav']['brand_name'])}</span>
          <span class="brand-tagline" data-i18n="nav.brand_tagline">{escape(d['nav']['brand_tagline'])}</span>
        </div>
      </a>

      <nav class="main-nav nav-links" aria-label="Primary Navigation">
        <div class="nav-dropdown">
          <button type="button" class="nav-link nav-dropdown-trigger" aria-expanded="false" aria-haspopup="true">
            <span data-i18n="nav.pathways">{escape(d['nav']['pathways'])}</span>
            <span class="nav-caret" aria-hidden="true">▾</span>
          </button>
          <div class="nav-dropdown-menu" role="menu">
            <a href="{p_prefix}/studienkolleg" class="nav-dropdown-item" data-page-slug="studienkolleg" data-i18n="nav.studienkolleg" role="menuitem">{escape(d['nav']['studienkolleg'])}</a>
            <a href="{p_prefix}/ausbildung" class="nav-dropdown-item" data-page-slug="ausbildung" data-i18n="nav.ausbildung" role="menuitem">{escape(d['nav']['ausbildung'])}</a>
            <a href="{p_prefix}/university-study" class="nav-dropdown-item" data-page-slug="university-study" data-i18n="nav.university_study" role="menuitem">{escape(d['nav']['university_study'])}</a>
            <a href="{p_prefix}/visa-guide" class="nav-dropdown-item" data-page-slug="visa-guide" data-i18n="nav.visa_guide" role="menuitem">{escape(d['nav']['visa_guide'])}</a>
          </div>
        </div>
        <a href="{p_prefix}/universities" class="nav-link" data-page-slug="universities" data-i18n="nav.universities">{escape(d['nav']['universities'])}</a>
        <a href="{p_prefix}/tools/gpa-calculator" class="nav-link" data-gpa-tool-link data-i18n="nav.gpa_tool">{escape(d['nav']['gpa_tool'])}</a>
        <a href="#pricing" class="nav-link" data-i18n="nav.pricing">{escape(d['nav']['pricing'])}</a>
        <a href="{p_prefix}/transparency" class="nav-link" data-transparency-link data-i18n="nav.transparency">{escape(d['nav']['transparency'])}</a>
      </nav>

      <div class="header-controls">
        <!-- Single Horizontal Pill Language Bar (FA | DE | EN | AZ) -->
        <div class="lang-switcher" role="group" aria-label="Language Switcher">
          <a href="/fa" class="lang-btn {'active' if lang_code == 'fa' else ''}" data-lang="fa" id="lang-switch-fa" title="{'فارسی (Persian)' if lang_code == 'fa' else 'Persian (FA)'}">
            <span class="lang-flag">🇮🇷</span><span>FA</span>
          </a>
          <a href="/de" class="lang-btn {'active' if lang_code == 'de' else ''}" data-lang="de" id="lang-switch-de" title="Deutsch (German)">
            <span class="lang-flag">🇩🇪</span><span>DE</span>
          </a>
          <a href="/en" class="lang-btn {'active' if lang_code == 'en' else ''}" data-lang="en" id="lang-switch-en" title="English">
            <span class="lang-flag">🇬🇧</span><span>EN</span>
          </a>
          <a href="/az" class="lang-btn {'active' if lang_code == 'az' else ''}" data-lang="az" id="lang-switch-az" title="Azərbaycan">
            <span class="lang-flag">🇦🇿</span><span>AZ</span>
          </a>
        </div>

        <!-- Dark / Light Mode Toggle -->
        <button type="button" class="theme-toggle" id="theme-toggle-btn" aria-label="Toggle Dark or Light Mode">
          <svg id="theme-icon-moon" width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
            <path d="M21 12.79A9 9 0 1 1 11.21 3 7 7 0 0 0 21 12.79z"></path>
          </svg>
          <svg id="theme-icon-sun" width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" style="display:none;">
            <circle cx="12" cy="12" r="5"></circle>
            <line x1="12" y1="1" x2="12" y2="3"></line>
            <line x1="12" y1="21" x2="12" y2="23"></line>
            <line x1="4.22" y1="4.22" x2="5.64" y2="5.64"></line>
            <line x1="18.36" y1="18.36" x2="19.78" y2="19.78"></line>
            <line x1="1" y1="12" x2="3" y2="12"></line>
            <line x1="21" y1="12" x2="23" y2="12"></line>
            <line x1="4.22" y1="19.78" x2="5.64" y2="18.36"></line>
            <line x1="18.36" y1="5.64" x2="19.78" y2="4.22"></line>
          </svg>
        </button>

        <button type="button" class="btn btn-primary header-cta" data-open-modal="consult-modal" id="header-book-btn">
          <span data-i18n="nav.cta_book">{escape(d['nav']['cta_book'])}</span>
        </button>

        <button type="button" class="mobile-menu-btn" id="mobile-menu-btn" aria-label="Open Navigation Menu" aria-expanded="false">
          <svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
            <line x1="3" y1="6" x2="21" y2="6"></line>
            <line x1="3" y1="12" x2="21" y2="12"></line>
            <line x1="3" y1="18" x2="21" y2="18"></line>
          </svg>
        </button>
      </div>
    </div>
  </header>

  <main>
    <!-- ======================================================================
         A. HIGH-IMPACT HERO SECTION & LIVE TRUST BAR
         ====================================================================== -->
    <section class="hero-section" id="hero">
      <div class="hero-backdrop" aria-hidden="true"></div>
      <div class="container">
        <div class="hero-grid">
          <div class="hero-copy">
            <div class="hero-kicker">
              <span>🏛</span>
              <span data-i18n="hero.kicker">{escape(d['hero']['kicker'])}</span>
            </div>
            <h1 class="hero-title" data-i18n="hero.title">{escape(d['hero']['title'])}</h1>
            <p class="hero-subtitle" data-i18n="hero.subtitle">{escape(d['hero']['subtitle'])}</p>

            <div class="hero-actions">
              <a href="#assessment" class="btn btn-primary" id="hero-cta-eligibility">
                <span data-i18n="hero.cta_primary">{escape(d['hero']['cta_primary'])}</span>
                <span class="dir-flip">→</span>
              </a>
              <button type="button" class="btn hero-btn-secondary" data-open-modal="consult-modal" id="hero-cta-consult">
                <span data-i18n="hero.cta_secondary">{escape(d['hero']['cta_secondary'])}</span>
              </button>
            </div>

            <div class="hero-highlights">
              <div class="hero-highlight-item">
                <span class="hero-highlight-icon">✦</span>
                <span data-i18n="hero.h1">{escape(d['hero']['h1'])}</span>
              </div>
              <div class="hero-highlight-item">
                <span class="hero-highlight-icon">✦</span>
                <span data-i18n="hero.h2">{escape(d['hero']['h2'])}</span>
              </div>
              <div class="hero-highlight-item">
                <span class="hero-highlight-icon">✦</span>
                <span data-i18n="hero.h3">{escape(d['hero']['h3'])}</span>
              </div>
            </div>
          </div>

          <div class="hero-visual">
            <div class="hero-image-frame">
              <img src="/assets/images/hero-campus.jpg" alt="German University Campus Architecture" width="960" height="640" fetchpriority="high" />
              <div class="hero-image-overlay"></div>
            </div>

            <div class="hero-floating-card hero-card-top">
              <div class="floating-badge-icon">🎓</div>
              <div>
                <div class="floating-card-title" data-i18n="hero.card_top_title">{escape(d['hero']['card_top_title'])}</div>
                <div class="floating-card-sub" data-i18n="hero.card_top_sub">{escape(d['hero']['card_top_sub'])}</div>
              </div>
            </div>

            <div class="hero-floating-card hero-card-bottom">
              <div>
                <div class="floating-card-title" data-i18n="hero.card_bottom_title">{escape(d['hero']['card_bottom_title'])}</div>
                <div class="floating-card-sub" data-i18n="hero.card_bottom_sub">{escape(d['hero']['card_bottom_sub'])}</div>
              </div>
              <span class="pathway-pill pathway-pill-gold" data-i18n="hero.card_bottom_badge">{escape(d['hero']['card_bottom_badge'])}</span>
            </div>
          </div>
        </div>

        <!-- Live Trust Bar -->
        <div class="trust-bar-wrapper">
          <div class="trust-bar">
            <div class="trust-stat">
              <div class="trust-number" data-i18n="trust.s1_num">{escape(d['trust']['s1_num'])}</div>
              <div class="trust-label" data-i18n="trust.s1_label">{escape(d['trust']['s1_label'])}</div>
            </div>
            <div class="trust-stat">
              <div class="trust-number" data-i18n="trust.s2_num">{escape(d['trust']['s2_num'])}</div>
              <div class="trust-label" data-i18n="trust.s2_label">{escape(d['trust']['s2_label'])}</div>
            </div>
            <div class="trust-stat">
              <div class="trust-number" data-i18n="trust.s3_num">{escape(d['trust']['s3_num'])}</div>
              <div class="trust-label" data-i18n="trust.s3_label">{escape(d['trust']['s3_label'])}</div>
            </div>
            <div class="trust-stat">
              <div class="trust-number" data-i18n="trust.s4_num">{escape(d['trust']['s4_num'])}</div>
              <div class="trust-label" data-i18n="trust.s4_label">{escape(d['trust']['s4_label'])}</div>
            </div>
          </div>
        </div>
      </div>
    </section>

    <!-- ======================================================================
         B. 5 CORE EDUCATIONAL & MIGRATION PATHWAYS (Interactive Tabs + Dedicated Guides)
         ====================================================================== -->
    <section class="section" id="pathways">
      <div class="container">
        <div class="section-header">
          <div class="eyebrow" data-i18n="pathways.eyebrow">{escape(d['pathways']['eyebrow'])}</div>
          <h2 class="section-title" data-i18n="pathways.title">{escape(d['pathways']['title'])}</h2>
          <p class="section-subtitle" data-i18n="pathways.subtitle">{escape(d['pathways']['subtitle'])}</p>
          <div class="pathway-guides-bar" style="display:flex; flex-wrap:wrap; justify-content:center; gap:0.6rem; margin-top:1.15rem;">
            <a href="{p_prefix}/studienkolleg" data-page-slug="studienkolleg" class="pathway-pill pathway-pill-gold">🏛 <span data-i18n="nav.studienkolleg">{escape(d['nav']['studienkolleg'])}</span> →</a>
            <a href="{p_prefix}/ausbildung" data-page-slug="ausbildung" class="pathway-pill pathway-pill-gold">⚙️ <span data-i18n="nav.ausbildung">{escape(d['nav']['ausbildung'])}</span> →</a>
            <a href="{p_prefix}/university-study" data-page-slug="university-study" class="pathway-pill pathway-pill-gold">🎓 <span data-i18n="nav.university_study">{escape(d['nav']['university_study'])}</span> →</a>
            <a href="{p_prefix}/visa-guide" data-page-slug="visa-guide" class="pathway-pill pathway-pill-gold">🛂 <span data-i18n="nav.visa_guide">{escape(d['nav']['visa_guide'])}</span> →</a>
            <a href="{p_prefix}/universities" data-page-slug="universities" class="pathway-pill pathway-pill-gold">🏫 <span data-i18n="nav.universities">{escape(d['nav']['universities'])}</span> →</a>
          </div>
        </div>

        <div class="pathways-tabs-nav" id="pathways-tabs-nav" role="tablist">
{pathway_tabs_html}
        </div>

        <div class="pathway-detail-panel" id="pathway-detail-panel">
          <div class="pathway-content-col">
            <div class="pathway-badge-row">
              <span class="pathway-pill pathway-pill-gold">{escape(active_tab['badge_1'])}</span>
              <span class="pathway-pill">{escape(active_tab['badge_2'])}</span>
            </div>
            <h3 class="pathway-title">{escape(active_tab['title'])}</h3>
            <p class="pathway-desc">{escape(active_tab['desc'])}</p>
            <ul class="pathway-features-list">
{pathway_features_html}
            </ul>
            <div class="hero-actions" style="margin-bottom:0;">
              <button type="button" class="btn btn-primary" data-jump-calc="{active_tab['id']}" id="pathway-eval-cta">
                <span data-i18n="pathways.cta_evaluate">{escape(d['pathways']['cta_evaluate'])}</span>
              </button>
              <button type="button" class="btn btn-outline" data-open-modal="consult-modal" data-preselect-pathway="{escape(active_tab['title'])}" id="pathway-consult-cta">
                <span data-i18n="pathways.cta_consult">{escape(d['pathways']['cta_consult'])}</span>
              </button>
            </div>
          </div>

          <div class="pathway-metrics-card">
            <img src="{active_tab['image']}" alt="{escape(active_tab['title'])}" class="pathway-visual-img" loading="lazy" />
            <div class="pathway-metrics-body">
              <div class="metric-box">
                <div class="metric-label">{escape(active_tab['m1_label'])}</div>
                <div class="metric-value">{escape(active_tab['m1_val'])}</div>
              </div>
              <div class="metric-box">
                <div class="metric-label">{escape(active_tab['m2_label'])}</div>
                <div class="metric-value">{escape(active_tab['m2_val'])}</div>
              </div>
              <div class="metric-box">
                <div class="metric-label">{escape(active_tab['m3_label'])}</div>
                <div class="metric-value">{escape(active_tab['m3_val'])}</div>
              </div>
              <div class="metric-box">
                <div class="metric-label">{escape(active_tab['m4_label'])}</div>
                <div class="metric-value">{escape(active_tab['m4_val'])}</div>
              </div>
            </div>
          </div>
        </div>
      </div>
    </section>

    <!-- ======================================================================
         C. END-TO-END VISA & SETTLEMENT SERVICES
         ====================================================================== -->
    <section class="section section-alt" id="services">
      <div class="container">
        <div class="section-header">
          <div class="eyebrow" data-i18n="services.eyebrow">{escape(d['services']['eyebrow'])}</div>
          <h2 class="section-title" data-i18n="services.title">{escape(d['services']['title'])}</h2>
          <p class="section-subtitle" data-i18n="services.subtitle">{escape(d['services']['subtitle'])}</p>
        </div>

        <div class="services-grid" id="services-grid">
{services_html}
        </div>
      </div>
    </section>

    <!-- ======================================================================
         D.1 INTERACTIVE 4-STEP SMART PATHWAY ASSESSMENT
         ====================================================================== -->
    <section class="section calculator-section" id="assessment">
      <span id="calculator" aria-hidden="true"></span>
      <div class="container">
        <div class="section-header">
          <div class="eyebrow" data-i18n="assessment.eyebrow">{escape(asm['eyebrow'])}</div>
          <h2 class="section-title" data-i18n="assessment.title">{escape(asm['title'])}</h2>
          <p class="section-subtitle" data-i18n="assessment.subtitle">{escape(asm['subtitle'])}</p>
          <div style="margin-top:1rem;">
            <a href="/{'tools/gpa-calculator' if lang_code == 'fa' else f'{lang_code}/tools/gpa-calculator'}" data-gpa-tool-link class="pathway-pill pathway-pill-gold" style="display:inline-flex; align-items:center; gap:0.45rem;">
              <span>🎓</span>
              <span data-i18n="nav.gpa_tool">{escape(d['nav']['gpa_tool'])}</span>
              <span class="dir-flip">→</span>
            </a>
          </div>
        </div>

        <div class="wizard-card" id="wizard-card-container">
          <div class="wizard-progress">
{asm_steps_html}
          </div>
          <div class="wizard-step-pane active">
            <h3 class="wizard-question-title">{escape(asm['step1_title'])}</h3>
            <p class="wizard-question-hint">{escape(asm['step1_hint'])}</p>
            <div class="wizard-options-grid">
{asm_gpa_html}
            </div>
          </div>
          <div class="wizard-footer">
            <span></span>
            <button type="button" class="btn btn-primary" id="wizard-next-btn">{escape(asm['btn_next'])}</button>
          </div>
        </div>
      </div>
    </section>

    <!-- ======================================================================
         D.2 INTERACTIVE BLOCKED ACCOUNT & GERMANY STUDY COST CALCULATOR
         ====================================================================== -->
    <section class="section section-alt cost-calc-section" id="cost-calculator">
      <div class="container">
        <div class="section-header">
          <div class="eyebrow" data-i18n="cost_calc.eyebrow">{escape(cc['eyebrow'])}</div>
          <h2 class="section-title" data-i18n="cost_calc.title">{escape(cc['title'])}</h2>
          <p class="section-subtitle" data-i18n="cost_calc.subtitle">{escape(cc['subtitle'])}</p>
          <div class="cost-calc-header-meta">
            <span class="cost-updated-badge">
              <span>✓</span>
              <span data-i18n="cost_calc.updated_badge">{escape(cc['updated_badge'])}</span>
            </span>
          </div>
        </div>

        <div class="cost-calc-card" id="cost-calc-card">
          <div class="cost-controls-grid">
            <div class="cost-control-group">
              <label class="cost-control-label" data-i18n="cost_calc.pathway_label">{escape(cc['pathway_label'])}</label>
              <div class="cost-pills-row" id="cost-pathway-pills">
{cost_pathway_btns_html}
              </div>
            </div>

            <div class="cost-control-group">
              <label class="cost-control-label" data-i18n="cost_calc.duration_label">{escape(cc['duration_label'])}</label>
              <div class="cost-pills-row" id="cost-duration-pills">
                <button type="button" class="cost-pill-btn" data-cost-months="6" data-i18n="cost_calc.months_6">{escape(cc['months_6'])}</button>
                <button type="button" class="cost-pill-btn active" data-cost-months="12" data-i18n="cost_calc.months_12">{escape(cc['months_12'])}</button>
              </div>
            </div>
          </div>

          <div class="cost-breakdown-panel" id="cost-breakdown-panel">
            <div class="cost-items-list">
              <div class="cost-line-item highlight">
                <div>
                  <div class="cost-line-title" id="cost-sperrkonto-title" data-i18n="cost_calc.sperrkonto_label_admitted">{escape(cc['sperrkonto_label_admitted'])}</div>
                  <div class="cost-line-sub" id="cost-sperrkonto-sub" data-i18n="cost_calc.sperrkonto_sub_admitted">{escape(cc['sperrkonto_sub_admitted'])}</div>
                </div>
                <div class="cost-line-amount" id="cost-val-sperrkonto" dir="ltr">€11,904</div>
              </div>

              <div class="cost-line-item">
                <div>
                  <div class="cost-line-title" data-i18n="cost_calc.insurance_label">{escape(cc['insurance_label'])}</div>
                  <div class="cost-line-sub" data-i18n="cost_calc.insurance_sub">{escape(cc['insurance_sub'])}</div>
                </div>
                <div class="cost-line-amount" id="cost-val-insurance" dir="ltr">€1,560</div>
              </div>

              <div class="cost-line-item">
                <div>
                  <div class="cost-line-title" data-i18n="cost_calc.semester_label">{escape(cc['semester_label'])}</div>
                  <div class="cost-line-sub" data-i18n="cost_calc.semester_sub">{escape(cc['semester_sub'])}</div>
                </div>
                <div class="cost-line-amount" id="cost-val-semester" dir="ltr">€600</div>
              </div>

              <div class="cost-line-item">
                <div>
                  <div class="cost-line-title" data-i18n="cost_calc.visa_fee_label">{escape(cc['visa_fee_label'])}</div>
                  <div class="cost-line-sub" data-i18n="cost_calc.visa_fee_sub">{escape(cc['visa_fee_sub'])}</div>
                </div>
                <div class="cost-line-amount" id="cost-val-visa" dir="ltr">€75</div>
              </div>
            </div>

            <div class="cost-summary-box">
              <div>
                <div class="cost-total-caption" data-i18n="cost_calc.total_label">{escape(cc['total_label'])}</div>
                <div class="cost-total-number" id="cost-val-total" dir="ltr">€14,139</div>
                <p class="cost-total-note" id="cost-total-note" data-i18n="cost_calc.total_note_study">{escape(cc['total_note_study'])}</p>
              </div>
              <a href="#contact" class="btn btn-primary" id="cost-calc-cta-btn" style="width:100%; justify-content:center;">
                <span data-i18n="cost_calc.cta_btn">{escape(cc['cta_btn'])}</span>
              </a>
            </div>
          </div>

          <div class="cost-source-note" data-i18n="cost_calc.source_citation">
            {escape(cc['source_citation'])}
          </div>
        </div>
      </div>
    </section>

    <!-- ======================================================================
         E. VISUAL 6-STEP ROADMAP (Tehran / Baku to Germany)
         ====================================================================== -->
    <section class="section" id="roadmap">
      <div class="container">
        <div class="section-header">
          <div class="eyebrow" data-i18n="roadmap.eyebrow">{escape(d['roadmap']['eyebrow'])}</div>
          <h2 class="section-title" data-i18n="roadmap.title">{escape(d['roadmap']['title'])}</h2>
          <p class="section-subtitle" data-i18n="roadmap.subtitle">{escape(d['roadmap']['subtitle'])}</p>
        </div>

        <div class="roadmap-grid" id="roadmap-grid">
{roadmap_html}
        </div>
      </div>
    </section>

    <!-- ======================================================================
         F. INITIAL MICRO-SERVICES & TRANSPARENT PRICING PACKAGES
         ====================================================================== -->
    <section class="section section-alt" id="pricing">
      <div class="container">
        <div class="section-header">
          <div class="eyebrow" data-i18n="pricing.eyebrow">{escape(d['pricing']['eyebrow'])}</div>
          <h2 class="section-title" data-i18n="pricing.title">{escape(d['pricing']['title'])}</h2>
          <p class="section-subtitle" data-i18n="pricing.subtitle">{escape(d['pricing']['subtitle'])}</p>
        </div>

        <!-- Entry-Level Micro-Services (€29, €59, €99) -->
        <div class="micro-services-block">
          <div class="micro-services-header">
            <div class="eyebrow" data-i18n="pricing.micro_eyebrow">{escape(d['pricing']['micro_eyebrow'])}</div>
            <h3 class="micro-section-title" data-i18n="pricing.micro_title">{escape(d['pricing']['micro_title'])}</h3>
            <p class="micro-section-subtitle" data-i18n="pricing.micro_subtitle">{escape(d['pricing']['micro_subtitle'])}</p>
          </div>
          <div class="micro-services-grid" id="micro-services-grid">
{micro_services_html}
          </div>
        </div>

        <div class="pricing-section-divider">
          <h3 class="pricing-sub-heading" data-i18n="pricing.full_packages_title">{escape(d['pricing']['full_packages_title'])}</h3>
        </div>

        <div class="pricing-grid" id="pricing-grid">
{pricing_html}
        </div>
      </div>
    </section>

    <!-- ======================================================================
         G.1 STUDENT SUCCESS STORIES (Filterable)
         ====================================================================== -->
    <section class="section" id="stories">
      <div class="container">
        <div class="section-header">
          <div class="eyebrow" data-i18n="stories.eyebrow">{escape(d['stories']['eyebrow'])}</div>
          <h2 class="section-title" data-i18n="stories.title">{escape(d['stories']['title'])}</h2>
          <p class="section-subtitle" data-i18n="stories.subtitle">{escape(d['stories']['subtitle'])}</p>
        </div>

        <div class="stories-filter-bar" id="stories-filter-bar">
{stories_filters_html}
        </div>

        <div class="stories-grid" id="stories-grid">
{stories_cards_html}
        </div>
      </div>
    </section>

    <!-- ======================================================================
         G.2 INTERACTIVE FAQ ACCORDION
         ====================================================================== -->
    <section class="section section-alt" id="faq">
      <div class="container">
        <div class="section-header">
          <div class="eyebrow" data-i18n="faq.eyebrow">{escape(d['faq']['eyebrow'])}</div>
          <h2 class="section-title" data-i18n="faq.title">{escape(d['faq']['title'])}</h2>
          <p class="section-subtitle" data-i18n="faq.subtitle">{escape(d['faq']['subtitle'])}</p>
        </div>

        <div class="faq-container" id="faq-accordion">
{faq_html}
        </div>
      </div>
    </section>

    <!-- ======================================================================
         G.3 LEAD MAGNET: FREE GERMANY STUDENT VISA DOCUMENT CHECKLIST
         ====================================================================== -->
    <section class="section checklist-lead-section" id="visa-checklist">
      <div class="container">
        <div class="checklist-lead-card">
          <div class="checklist-lead-top">
            <div class="checklist-lead-copy">
              <div class="eyebrow" data-i18n="checklist_lead.eyebrow">{escape(cl['eyebrow'])}</div>
              <h2 class="section-title" style="margin-bottom:0.75rem;" data-i18n="checklist_lead.title">{escape(cl['title'])}</h2>
              <p class="section-subtitle" style="margin-bottom:1rem;" data-i18n="checklist_lead.subtitle">{escape(cl['subtitle'])}</p>
              <span class="pathway-pill pathway-pill-gold" data-i18n="checklist_lead.badge">✦ {escape(cl['badge'])}</span>
            </div>

            <form id="checklist-lead-form" class="checklist-lead-form" action="{escape(SITE_CONFIG['form_endpoint'])}" method="POST" novalidate>
              <input type="hidden" name="lead_type" value="visa_checklist" />
              <div class="contact-field-group">
                <label class="contact-label" for="checklist-lead-name" data-i18n="checklist_lead.name_label">{escape(cl['name_label'])}</label>
                <input type="text" id="checklist-lead-name" name="full_name" class="contact-input" required placeholder="{escape(cl['name_placeholder'])}" data-i18n-placeholder="checklist_lead.name_placeholder" />
              </div>
              <div class="contact-field-group">
                <label class="contact-label" for="checklist-lead-contact" data-i18n="checklist_lead.contact_label">{escape(cl['contact_label'])}</label>
                <input type="text" id="checklist-lead-contact" name="email_or_whatsapp" class="contact-input" required dir="ltr" placeholder="{escape(cl['contact_placeholder'])}" data-i18n-placeholder="checklist_lead.contact_placeholder" />
              </div>
              <button type="submit" class="btn btn-primary" id="checklist-unlock-btn" style="width:100%; justify-content:center;">
                <span data-i18n="checklist_lead.submit_btn">{escape(cl['submit_btn'])}</span>
              </button>
              <p class="contact-privacy-note" style="text-align:center;" data-i18n="checklist_lead.privacy_hint">{escape(cl['privacy_hint'])}</p>
            </form>
          </div>

          <!-- Unlocked Printable / PDF-Ready Checklist Panel -->
          <div class="checklist-unlocked-panel" id="checklist-unlocked-panel" hidden>
            <div class="checklist-unlocked-header">
              <div>
                <h3 class="checklist-unlocked-title" data-i18n="checklist_lead.unlocked_title">{escape(cl['unlocked_title'])}</h3>
                <p class="checklist-unlocked-sub" data-i18n="checklist_lead.unlocked_subtitle">{escape(cl['unlocked_subtitle'])}</p>
              </div>
              <button type="button" class="btn btn-primary" id="checklist-print-btn">
                <span data-i18n="checklist_lead.print_btn">{escape(cl['print_btn'])}</span>
              </button>
            </div>
            <div class="checklist-docs-grid" id="checklist-docs-grid">
{checklist_items_html}
            </div>
          </div>
        </div>
      </div>
    </section>

    <!-- ======================================================================
         H. CONTACT & PRIVACY-FIRST INITIAL CONSULTATION SECTION
         ====================================================================== -->
    <section class="section section-alt contact-section" id="contact">
      <div class="container">
        <div class="section-header">
          <div class="eyebrow" data-i18n="contact.eyebrow">{escape(d['contact']['eyebrow'])}</div>
          <h2 class="section-title" data-i18n="contact.title">{escape(d['contact']['title'])}</h2>
          <p class="section-subtitle" data-i18n="contact.subtitle">{escape(d['contact']['subtitle'])}</p>
        </div>

        <div class="contact-grid">
          <!-- Direct WhatsApp & Berlin Advisory Card -->
          <aside class="contact-direct-card">
            <div>
              <div class="wa-status-pill">
                <span class="wa-status-dot" aria-hidden="true"></span>
                <span data-i18n="contact.wa_card_badge">{escape(d['contact']['wa_card_badge'])}</span>
              </div>
              <h3 class="contact-direct-title" data-i18n="contact.info_card_title">{escape(d['contact']['info_card_title'])}</h3>
              <p class="contact-direct-desc" data-i18n="contact.info_card_desc">{escape(d['contact']['info_card_desc'])}</p>

              <a href="{wa_direct_url}" target="_blank" rel="noopener noreferrer" class="btn btn-whatsapp btn-lg contact-wa-main-btn" id="contact-direct-wa-btn">
                <svg width="22" height="22" viewBox="0 0 24 24" fill="currentColor" aria-hidden="true">
                  <path d="M12.031 2c-5.516 0-9.969 4.453-9.969 9.969 0 1.766.469 3.484 1.359 5.016L2 22l5.156-1.359c1.484.813 3.172 1.25 4.875 1.25 5.516 0 9.969-4.453 9.969-9.969S17.547 2 12.031 2zm5.828 14.125c-.25.703-1.453 1.344-2.016 1.422-.531.078-1.203.109-1.953-.125-.453-.141-1.047-.344-1.797-.672-3.156-1.359-5.219-4.547-5.375-4.766-.156-.203-1.281-1.703-1.281-3.25s.813-2.313 1.094-2.625c.281-.313.625-.391.828-.391.203 0 .406.016.594.016.188.016.438-.078.688.531.25.609.859 2.094.938 2.25.078.156.125.344.031.547-.094.203-.141.328-.297.5-.156.172-.313.391-.453.516-.141.141-.297.297-.125.594.172.297.766 1.266 1.641 2.047 1.125 1.016 2.078 1.328 2.375 1.484.297.156.469.125.641-.078.172-.203.75-.875.953-1.172.203-.297.406-.25.688-.141.281.109 1.766.828 2.063.984.297.156.5.234.578.359.078.125.078.734-.172 1.438z"/>
                </svg>
                <span data-i18n="contact.wa_cta_btn">{escape(d['contact']['wa_cta_btn'])}</span>
              </a>
            </div>

            <div class="contact-info-list">
              <div class="contact-info-item">
                <span class="contact-info-icon">🇩🇪</span>
                <div>
                  <div class="contact-info-label">Berlin Headquarters</div>
                  <div class="contact-info-val">{escape(SITE_CONFIG['street_address'])}, {escape(SITE_CONFIG['postal_city'])}</div>
                </div>
              </div>
              <div class="contact-info-item">
                <span class="contact-info-icon">📞</span>
                <div>
                  <div class="contact-info-label">WhatsApp &amp; Direct Line</div>
                  <div class="contact-info-val" dir="ltr">+49 000 0000000 • {escape(SITE_CONFIG['phone'])}</div>
                </div>
              </div>
              <div class="contact-info-item">
                <span class="contact-info-icon">✉️</span>
                <div>
                  <div class="contact-info-label">Official Admissions Desk</div>
                  <div class="contact-info-val" dir="ltr">{escape(SITE_CONFIG['email'])}</div>
                </div>
              </div>
              <div class="contact-info-item">
                <span class="contact-info-icon">🕒</span>
                <div>
                  <div class="contact-info-label" data-i18n="contact.office_hours_label">{escape(d['contact']['office_hours_label'])}</div>
                  <div class="contact-info-val" data-i18n="contact.office_hours_val">{escape(d['contact']['office_hours_val'])}</div>
                </div>
              </div>
            </div>
          </aside>

          <!-- Privacy-First Lightweight Consultation Form (No Public Raw File Upload) -->
          <div class="contact-form-card">
            <h3 class="contact-form-heading" data-i18n="contact.form_title">{escape(d['contact']['form_title'])}</h3>

            <form id="contact-consultation-form" class="consultation-form" action="{escape(SITE_CONFIG['form_endpoint'])}" method="POST" novalidate>
              <div class="contact-form-row">
                <div class="contact-field-group">
                  <label class="contact-label" for="contact-name" data-i18n="contact.name_label">{escape(d['contact']['name_label'])}</label>
                  <input type="text" id="contact-name" name="full_name" class="contact-input" required placeholder="{escape(d['contact']['name_placeholder'])}" data-i18n-placeholder="contact.name_placeholder" autocomplete="name" />
                </div>
                <div class="contact-field-group">
                  <label class="contact-label" for="contact-email" data-i18n="contact.email_label">{escape(d['contact']['email_label'])}</label>
                  <input type="email" id="contact-email" name="email" class="contact-input" required dir="ltr" placeholder="{escape(d['contact']['email_placeholder'])}" data-i18n-placeholder="contact.email_placeholder" autocomplete="email" />
                </div>
              </div>

              <div class="contact-form-row">
                <div class="contact-field-group">
                  <label class="contact-label" for="contact-phone" data-i18n="contact.phone_label">{escape(d['contact']['phone_label'])}</label>
                  <input type="tel" id="contact-phone" name="whatsapp_phone" class="contact-input" required dir="ltr" placeholder="{escape(d['contact']['phone_placeholder'])}" data-i18n-placeholder="contact.phone_placeholder" autocomplete="tel" />
                </div>
                <div class="contact-field-group">
                  <label class="contact-label" for="contact-pathway" data-i18n="contact.pathway_label">{escape(d['contact']['pathway_label'])}</label>
                  <select id="contact-pathway" name="target_pathway" class="contact-select" required>
                    <option value="Studienkolleg" data-i18n="contact.pathway_options.studienkolleg">{escape(d['contact']['pathway_options']['studienkolleg'])}</option>
                    <option value="Bachelor" data-i18n="contact.pathway_options.bachelor">{escape(d['contact']['pathway_options']['bachelor'])}</option>
                    <option value="Master" selected data-i18n="contact.pathway_options.master">{escape(d['contact']['pathway_options']['master'])}</option>
                    <option value="Ausbildung" data-i18n="contact.pathway_options.ausbildung">{escape(d['contact']['pathway_options']['ausbildung'])}</option>
                    <option value="Language Course" data-i18n="contact.pathway_options.language">{escape(d['contact']['pathway_options']['language'])}</option>
                  </select>
                </div>
              </div>

              <div class="contact-field-group">
                <label class="contact-label" for="contact-service" data-i18n="contact.service_label">{escape(d['contact']['service_label'])}</label>
                <select id="contact-service" name="selected_service" class="contact-select">
                  {''.join(f'<option value="{escape(k)}">{escape(v)}</option>' for k, v in d['contact']['service_options'].items())}
                </select>
              </div>

              <div class="contact-field-group">
                <label class="contact-label" for="contact-message" data-i18n="contact.message_label">{escape(d['contact']['message_label'])}</label>
                <textarea id="contact-message" name="academic_language_summary" rows="3" class="contact-input contact-textarea" placeholder="{escape(d['contact']['message_placeholder'])}" data-i18n-placeholder="contact.message_placeholder"></textarea>
              </div>

              <!-- Optional Cloud Folder Link -->
              <div class="contact-field-group">
                <label class="contact-label" for="contact-cloud-link" data-i18n="contact.cloud_link_label">{escape(d['contact']['cloud_link_label'])}</label>
                <input type="url" id="contact-cloud-link" name="cloud_folder_link" class="contact-input" dir="ltr" placeholder="{escape(d['contact']['cloud_link_placeholder'])}" data-i18n-placeholder="contact.cloud_link_placeholder" />
              </div>

              <!-- GDPR / DSGVO Encrypted Channel Notice -->
              <div class="gdpr-security-box" role="note">
                <span class="gdpr-security-icon" aria-hidden="true">🛡️</span>
                <div>
                  <strong class="gdpr-security-title" data-i18n="contact.gdpr_box_title">{escape(d['contact']['gdpr_box_title'])}</strong>
                  <span data-i18n="contact.gdpr_box_text">{escape(d['contact']['gdpr_box_text'])}</span>
                </div>
              </div>

              <!-- Submit & Direct WhatsApp CTA Row -->
              <div class="contact-form-actions">
                <button type="submit" class="btn btn-primary btn-lg contact-submit-btn" id="contact-submit-btn">
                  <span data-i18n="contact.submit_btn">{escape(d['contact']['submit_btn'])}</span>
                </button>
                <a href="{wa_direct_url}" target="_blank" rel="noopener noreferrer" class="btn btn-whatsapp btn-lg contact-wa-inline-btn" id="contact-form-wa-btn">
                  <svg width="20" height="20" viewBox="0 0 24 24" fill="currentColor" aria-hidden="true">
                    <path d="M12.031 2c-5.516 0-9.969 4.453-9.969 9.969 0 1.766.469 3.484 1.359 5.016L2 22l5.156-1.359c1.484.813 3.172 1.25 4.875 1.25 5.516 0 9.969-4.453 9.969-9.969S17.547 2 12.031 2zm5.828 14.125c-.25.703-1.453 1.344-2.016 1.422-.531.078-1.203.109-1.953-.125-.453-.141-1.047-.344-1.797-.672-3.156-1.359-5.219-4.547-5.375-4.766-.156-.203-1.281-1.703-1.281-3.25s.813-2.313 1.094-2.625c.281-.313.625-.391.828-.391.203 0 .406.016.594.016.188.016.438-.078.688.531.25.609.859 2.094.938 2.25.078.156.125.344.031.547-.094.203-.141.328-.297.5-.156.172-.313.391-.453.516-.141.141-.297.297-.125.594.172.297.766 1.266 1.641 2.047 1.125 1.016 2.078 1.328 2.375 1.484.297.156.469.125.641-.078.172-.203.75-.875.953-1.172.203-.297.406-.25.688-.141.281.109 1.766.828 2.063.984.297.156.5.234.578.359.078.125.078.734-.172 1.438z"/>
                  </svg>
                  <span data-i18n="contact.direct_wa_btn">{escape(d['contact']['direct_wa_btn'])}</span>
                </a>
              </div>

              <!-- Smooth Submission Feedback Message -->
              <div class="contact-feedback-banner" id="contact-form-feedback" role="status" aria-live="polite" hidden></div>

              <p class="contact-privacy-note" data-i18n="contact.privacy_note">{escape(d['contact']['privacy_note'])}</p>
            </form>
          </div>
        </div>
      </div>
    </section>
  </main>

  <!-- ========================================================================
       FOOTER & GERMAN LEGAL COMPLIANCE LINKS (Transparency, Impressum & Datenschutzerklärung)
       ======================================================================== -->
  <footer class="site-footer">
    <div class="container">
      <div class="footer-grid">
        <div>
          <div class="brand-logo" style="margin-bottom:1rem;">
            <img src="/assets/images/favicon.svg" alt="Sabke German" class="brand-crest" width="40" height="40" />
            <div class="brand-text">
              <span class="brand-name" style="color:#FFFFFF;" data-i18n="nav.brand_name">{escape(d['nav']['brand_name'])}</span>
              <span class="brand-tagline">BERLIN • TEHRAN • BAKU</span>
            </div>
          </div>
          <p style="font-size:0.9rem; line-height:1.7; color:#94A3B8; margin-bottom:1.25rem;" data-i18n="footer.about">
            {escape(d['footer']['about'])}
          </p>
          <div style="display:flex; gap:0.65rem; flex-wrap:wrap;">
            <a href="/fa" class="pathway-pill">🇮🇷 {'فارسی' if lang_code == 'fa' else 'Persian (FA)'}</a>
            <a href="/de" class="pathway-pill">🇩🇪 Deutsch</a>
            <a href="/en" class="pathway-pill">🇬🇧 English</a>
            <a href="/az" class="pathway-pill">🇦🇿 Azərbaycan</a>
          </div>
        </div>

        <div>
          <h3 class="footer-title" data-i18n="footer.col_links">{escape(d['footer']['col_links'])}</h3>
          <div class="footer-links">
            <a href="#pathways" data-i18n="nav.pathways">{escape(d['nav']['pathways'])}</a>
            <a href="#services" data-i18n="nav.services">{escape(d['nav']['services'])}</a>
            <a href="#assessment" data-i18n="nav.calculator">{escape(d['nav']['calculator'])}</a>
            <a href="#cost-calculator" data-i18n="cost_calc.title">{escape(cc['title'])}</a>
            <a href="/{'tools/gpa-calculator' if lang_code == 'fa' else f'{lang_code}/tools/gpa-calculator'}" data-gpa-tool-link data-i18n="footer.gpa_tool_btn">{escape(d['footer']['gpa_tool_btn'])}</a>
            <a href="#visa-checklist" data-i18n="checklist_lead.title">{escape(cl['title'])}</a>
            <a href="#contact" data-i18n="nav.contact">{escape(d['nav']['contact'])}</a>
            <a href="/{'transparency' if lang_code == 'fa' else f'{lang_code}/transparency'}" data-transparency-link data-i18n="footer.transparency_btn">{escape(d['footer']['transparency_btn'])}</a>
            <a href="/impressum" data-i18n="footer.impressum_btn">{escape(d['footer']['impressum_btn'])}</a>
            <a href="/datenschutz" data-i18n="footer.privacy_btn">{escape(d['footer']['privacy_btn'])}</a>
          </div>
        </div>

        <div>
          <h3 class="footer-title" data-i18n="footer.col_pathways">{escape(d['footer']['col_pathways'])}</h3>
          <div class="footer-links">
            <a href="{p_prefix}/universities" data-page-slug="universities" data-i18n="footer.universities_btn">{escape(d['footer']['universities_btn'])}</a>
            <a href="{p_prefix}/university-study" data-page-slug="university-study" data-i18n="nav.university_study">{escape(d['nav']['university_study'])}</a>
            <a href="{p_prefix}/studienkolleg" data-page-slug="studienkolleg" data-i18n="nav.studienkolleg">{escape(d['nav']['studienkolleg'])}</a>
            <a href="{p_prefix}/ausbildung" data-page-slug="ausbildung" data-i18n="nav.ausbildung">{escape(d['nav']['ausbildung'])}</a>
            <a href="{p_prefix}/visa-guide" data-page-slug="visa-guide" data-i18n="nav.visa_guide">{escape(d['nav']['visa_guide'])}</a>
            <a href="{p_prefix}/tools/gpa-calculator" data-gpa-tool-link data-i18n="nav.gpa_tool">{escape(d['nav']['gpa_tool'])}</a>
            <a href="{p_prefix}/transparency" data-transparency-link data-i18n="nav.transparency">{escape(d['nav']['transparency'])}</a>
          </div>
        </div>

        <div>
          <h3 class="footer-title" data-i18n="footer.col_offices">{escape(d['footer']['col_offices'])}</h3>
          <div class="footer-office-box">
            <strong style="color:#FFFFFF;">🇩🇪 Berlin Headquarters:</strong><br />
            {escape(SITE_CONFIG['street_address'])}, {escape(SITE_CONFIG['postal_city'])}<br />
            Tel: <span dir="ltr">{escape(SITE_CONFIG['phone'])}</span>
          </div>
          <div class="footer-office-box">
            <strong style="color:#FFFFFF;">🌍 Regional Desks (Tehran &amp; Baku):</strong><br />
            {escape(SITE_CONFIG['address_tehran_baku'])}<br />
            Email: <span dir="ltr">{escape(SITE_CONFIG['email'])}</span>
          </div>
        </div>
      </div>

      <div class="footer-bottom">
        <div data-i18n="footer.rights">{escape(d['footer']['rights'])}</div>
        <div class="footer-legal-links">
          <a href="/{'universities' if lang_code == 'fa' else f'{lang_code}/universities'}" data-page-slug="universities" data-i18n="footer.universities_btn">{escape(d['footer']['universities_btn'])}</a>
          <a href="/{'transparency' if lang_code == 'fa' else f'{lang_code}/transparency'}" id="footer-transparency-link" data-transparency-link data-i18n="footer.transparency_btn">{escape(d['footer']['transparency_btn'])}</a>
          <a href="/impressum" id="footer-impressum-link" data-i18n="footer.impressum_btn">{escape(d['footer']['impressum_btn'])}</a>
          <a href="/datenschutz" id="footer-privacy-link" data-i18n="footer.privacy_btn">{escape(d['footer']['privacy_btn'])}</a>
          <button type="button" id="open-cookie-settings" data-i18n="footer.cookie_settings_btn">{escape(d['footer']['cookie_settings_btn'])}</button>
        </div>
      </div>
    </div>
  </footer>

  <!-- ========================================================================
       FLOATING WHATSAPP & TELEGRAM QUICK-CONSULT WIDGET
       ======================================================================== -->
  <div class="floating-consult-widget" id="floating-consult-widget">
    <div class="floating-channels">
      <a href="{wa_direct_url}" target="_blank" rel="noopener noreferrer" class="channel-link" id="floating-wa-link">
        <span>💬</span>
        <span data-i18n="floating.whatsapp">{escape(d['floating']['whatsapp'])}</span>
      </a>
      <a href="https://t.me/{SITE_CONFIG['telegram_handle']}" target="_blank" rel="noopener noreferrer" class="channel-link" id="floating-tg-link">
        <span>✈️</span>
        <span data-i18n="floating.telegram">{escape(d['floating']['telegram'])}</span>
      </a>
      <a href="#contact" class="channel-link" id="floating-book-link">
        <span>📄</span>
        <span data-i18n="floating.book">{escape(d['floating']['book'])}</span>
      </a>
    </div>
    <div class="floating-bar-row">
      <a href="{wa_direct_url}" target="_blank" rel="noopener noreferrer" class="floating-wa-quick-btn" id="floating-wa-quick-btn">
        <svg width="22" height="22" viewBox="0 0 24 24" fill="currentColor" aria-hidden="true">
          <path d="M12.031 2c-5.516 0-9.969 4.453-9.969 9.969 0 1.766.469 3.484 1.359 5.016L2 22l5.156-1.359c1.484.813 3.172 1.25 4.875 1.25 5.516 0 9.969-4.453 9.969-9.969S17.547 2 12.031 2zm5.828 14.125c-.25.703-1.453 1.344-2.016 1.422-.531.078-1.203.109-1.953-.125-.453-.141-1.047-.344-1.797-.672-3.156-1.359-5.219-4.547-5.375-4.766-.156-.203-1.281-1.703-1.281-3.25s.813-2.313 1.094-2.625c.281-.313.625-.391.828-.391.203 0 .406.016.594.016.188.016.438-.078.688.531.25.609.859 2.094.938 2.25.078.156.125.344.031.547-.094.203-.141.328-.297.5-.156.172-.313.391-.453.516-.141.141-.297.297-.125.594.172.297.766 1.266 1.641 2.047 1.125 1.016 2.078 1.328 2.375 1.484.297.156.469.125.641-.078.172-.203.75-.875.953-1.172.203-.297.406-.25.688-.141.281.109 1.766.828 2.063.984.297.156.5.234.578.359.078.125.078.734-.172 1.438z"/>
        </svg>
        <span data-i18n="floating.launcher">{escape(d['floating']['launcher'])}</span>
      </a>
      <button type="button" class="floating-more-btn" id="floating-launcher-btn" aria-label="More Contact Channels" title="More Channels">
        <span>▾</span>
      </button>
    </div>
  </div>

  <!-- ========================================================================
       MODAL 1: CONSULTATION BOOKING
       ======================================================================== -->
  <div class="modal-backdrop" id="consult-modal" role="dialog" aria-modal="true" aria-labelledby="consult-modal-title">
    <div class="modal-dialog">
      <div class="modal-header">
        <h3 class="modal-title" id="consult-modal-title" data-i18n="modals.consult_title">{escape(d['modals']['consult_title'])}</h3>
        <button type="button" class="modal-close" data-close-modal aria-label="Close">✕</button>
      </div>
      <p style="font-size:0.92rem; color:var(--text-secondary); margin-bottom:1.25rem;" data-i18n="modals.consult_sub">
        {escape(d['modals']['consult_sub'])}
      </p>
      <form id="consult-form" onsubmit="return false;" style="display:flex; flex-direction:column; gap:1rem;">
        <div class="form-group">
          <label class="form-label" style="color:var(--text-primary);" for="consult-name" data-i18n="modals.name_label">{escape(d['modals']['name_label'])}</label>
          <input type="text" id="consult-name" class="form-input" style="background:var(--bg-subtle); color:var(--text-primary); border-color:var(--border-strong);" placeholder="{escape(d['modals']['name_placeholder'])}" data-i18n-placeholder="modals.name_placeholder" />
        </div>
        <div class="form-group">
          <label class="form-label" style="color:var(--text-primary);" for="consult-contact" data-i18n="modals.contact_label">{escape(d['modals']['contact_label'])}</label>
          <input type="text" id="consult-contact" class="form-input" style="background:var(--bg-subtle); color:var(--text-primary); border-color:var(--border-strong);" placeholder="{escape(d['modals']['contact_placeholder'])}" data-i18n-placeholder="modals.contact_placeholder" dir="ltr" />
        </div>
        <div class="form-group">
          <label class="form-label" style="color:var(--text-primary);" for="consult-pathway-select" data-i18n="modals.pathway_label">{escape(d['modals']['pathway_label'])}</label>
          <select id="consult-pathway-select" class="form-select" style="background:var(--bg-subtle); color:var(--text-primary); border-color:var(--border-strong);">
            {''.join(f'<option value="{escape(t["title"])}">{escape(t["tab_label"])}</option>' for t in d['pathways']['tabs'])}
          </select>
        </div>
        <div class="form-group">
          <label class="form-label" style="color:var(--text-primary);" for="consult-notes" data-i18n="modals.notes_label">{escape(d['modals']['notes_label'])}</label>
          <textarea id="consult-notes" rows="3" class="form-input" style="background:var(--bg-subtle); color:var(--text-primary); border-color:var(--border-strong);" placeholder="{escape(d['modals']['notes_placeholder'])}" data-i18n-placeholder="modals.notes_placeholder"></textarea>
        </div>
        <div style="display:flex; flex-wrap:wrap; gap:0.75rem; margin-top:0.5rem;">
          <button type="button" class="btn btn-whatsapp" id="consult-submit-wa" style="flex:1;">
            <span data-i18n="modals.submit_whatsapp">{escape(d['modals']['submit_whatsapp'])}</span>
          </button>
          <button type="button" class="btn btn-primary" id="consult-submit-email" style="flex:1;">
            <span data-i18n="modals.submit_email">{escape(d['modals']['submit_email'])}</span>
          </button>
        </div>
      </form>
    </div>
  </div>

  <!-- ========================================================================
       GDPR COOKIE CONSENT BANNER
       ======================================================================== -->
  <aside class="cookie-banner" id="cookie-banner" aria-label="Cookie Consent Banner">
    <div class="cookie-title" data-i18n="cookie.title">{escape(d['cookie']['title'])}</div>
    <p class="cookie-text" data-i18n="cookie.text">{escape(d['cookie']['text'])}</p>
    <div class="cookie-actions">
      <button type="button" class="cookie-btn btn-primary" id="cookie-accept-btn" data-i18n="cookie.accept">{escape(d['cookie']['accept'])}</button>
      <button type="button" class="cookie-btn hero-btn-secondary" id="cookie-essential-btn" data-i18n="cookie.essential">{escape(d['cookie']['essential'])}</button>
    </div>
  </aside>

  <!-- Scripts -->
  <script src="/assets/js/i18n-data.js"></script>
  <script src="/assets/js/app.js"></script>
</body>
</html>
"""


def build_subpage_json_ld(
    lang_code: str,
    d: dict,
    canonical_url: str,
    page_title: str,
    page_desc: str,
    breadcrumb_name: str,
    faqs: list = None,
    howto_name: str = None,
    howto_steps: list = None,
    extra_breadcrumbs: list = None,
    extra_schemas: list = None,
) -> str:
    domain = SITE_CONFIG["domain"]
    home_url = f"{domain}/" if lang_code == "fa" else f"{domain}/{lang_code}"

    org_name = "Sabke German (سبک ژرمن)" if lang_code == "fa" else "Sabke German"
    org_schema = {
        "@context": "https://schema.org",
        "@type": "EducationalOrganization",
        "@id": f"{domain}/#organization",
        "name": org_name,
        "legalName": SITE_CONFIG["legal_name"],
        "url": home_url,
        "logo": f"{domain}/assets/images/favicon.svg",
        "description": page_desc,
        "email": SITE_CONFIG["email"],
        "telephone": SITE_CONFIG["phone"],
        "address": {
            "@type": "PostalAddress",
            "streetAddress": SITE_CONFIG["street_address"],
            "addressLocality": "Berlin",
            "postalCode": "10707",
            "addressCountry": "DE",
        },
        "areaServed": ["DE", "IR", "AZ", "AT", "CH"],
        "availableLanguage": ["Persian", "German", "English", "Azerbaijani"],
    }

    bc_items = [
        {
            "@type": "ListItem",
            "position": 1,
            "name": d["nav"]["brand_name"],
            "item": home_url,
        }
    ]
    if extra_breadcrumbs:
        for idx, b in enumerate(extra_breadcrumbs):
            bc_items.append(
                {
                    "@type": "ListItem",
                    "position": idx + 2,
                    "name": b["name"],
                    "item": b["item"],
                }
            )
    else:
        bc_items.append(
            {
                "@type": "ListItem",
                "position": 2,
                "name": breadcrumb_name,
                "item": canonical_url,
            }
        )

    breadcrumb_schema = {
        "@context": "https://schema.org",
        "@type": "BreadcrumbList",
        "itemListElement": bc_items,
    }

    schemas = [org_schema, breadcrumb_schema]

    if extra_schemas:
        schemas.extend(extra_schemas)

    if faqs:
        schemas.append(
            {
                "@context": "https://schema.org",
                "@type": "FAQPage",
                "mainEntity": [
                    {
                        "@type": "Question",
                        "name": item["q"],
                        "acceptedAnswer": {"@type": "Answer", "text": item["a"]},
                    }
                    for item in faqs
                ],
            }
        )

    if howto_name and howto_steps:
        schemas.append(
            {
                "@context": "https://schema.org",
                "@type": "HowTo",
                "name": howto_name,
                "description": page_desc,
                "step": [
                    {
                        "@type": "HowToStep",
                        "position": idx + 1,
                        "name": st["name"],
                        "text": st["text"],
                    }
                    for idx, st in enumerate(howto_steps)
                ],
            }
        )

    return "\n  ".join(
        f'<script type="application/ld+json">\n{json.dumps(s, ensure_ascii=False, indent=2)}\n</script>'
        for s in schemas
    )


def build_shared_subpage_header(lang_code: str, d: dict, slug_path: str) -> str:
    """Renders the responsive header with 5-item desktop nav + Pathways dropdown + language switcher + mobile drawer."""
    home_href = "/" if lang_code == "fa" else f"/{lang_code}"
    p_prefix = "" if lang_code == "fa" else f"/{lang_code}"
    contact_href = f"{home_href}#contact"
    pricing_href = f"{home_href}#pricing"
    fa_title = "فارسی (Persian)" if lang_code == "fa" else "Persian (FA)"

    return f"""  <header class="site-header" id="site-header">
    <div class="container header-inner">
      <a href="{home_href}" class="brand-logo" aria-label="Sabke German Home">
        <img src="/assets/images/favicon.svg" alt="Sabke German Crest" class="brand-crest" width="42" height="42" />
        <div class="brand-text">
          <span class="brand-name">{escape(d['nav']['brand_name'])}</span>
          <span class="brand-tagline">{escape(d['nav']['brand_tagline'])}</span>
        </div>
      </a>

      <nav class="main-nav nav-links" aria-label="Primary Navigation">
        <div class="nav-dropdown">
          <button type="button" class="nav-link nav-dropdown-trigger" aria-expanded="false" aria-haspopup="true">
            <span>{escape(d['nav']['pathways'])}</span>
            <span class="nav-caret" aria-hidden="true">▾</span>
          </button>
          <div class="nav-dropdown-menu" role="menu">
            <a href="{p_prefix}/studienkolleg" class="nav-dropdown-item" role="menuitem">{escape(d['nav']['studienkolleg'])}</a>
            <a href="{p_prefix}/ausbildung" class="nav-dropdown-item" role="menuitem">{escape(d['nav']['ausbildung'])}</a>
            <a href="{p_prefix}/university-study" class="nav-dropdown-item" role="menuitem">{escape(d['nav']['university_study'])}</a>
            <a href="{p_prefix}/visa-guide" class="nav-dropdown-item" role="menuitem">{escape(d['nav']['visa_guide'])}</a>
          </div>
        </div>
        <a href="{p_prefix}/universities" class="nav-link">{escape(d['nav']['universities'])}</a>
        <a href="{p_prefix}/tools/gpa-calculator" class="nav-link">{escape(d['nav']['gpa_tool'])}</a>
        <a href="{pricing_href}" class="nav-link">{escape(d['nav']['pricing'])}</a>
        <a href="{p_prefix}/transparency" class="nav-link">{escape(d['nav']['transparency'])}</a>
      </nav>

      <div class="header-controls">
        <div class="lang-switcher" role="group" aria-label="Language Switcher">
          <a href="/fa/{slug_path}" class="lang-btn {'active' if lang_code == 'fa' else ''}" data-lang="fa" title="{fa_title}"><span class="lang-flag">🇮🇷</span><span>FA</span></a>
          <a href="/de/{slug_path}" class="lang-btn {'active' if lang_code == 'de' else ''}" data-lang="de" title="Deutsch"><span class="lang-flag">🇩🇪</span><span>DE</span></a>
          <a href="/en/{slug_path}" class="lang-btn {'active' if lang_code == 'en' else ''}" data-lang="en" title="English"><span class="lang-flag">🇬🇧</span><span>EN</span></a>
          <a href="/az/{slug_path}" class="lang-btn {'active' if lang_code == 'az' else ''}" data-lang="az" title="Azərbaycan"><span class="lang-flag">🇦🇿</span><span>AZ</span></a>
        </div>

        <button type="button" class="theme-toggle" id="theme-toggle-btn" aria-label="Toggle Dark or Light Mode">
          <svg id="theme-icon-moon" width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
            <path d="M21 12.79A9 9 0 1 1 11.21 3 7 7 0 0 0 21 12.79z"></path>
          </svg>
          <svg id="theme-icon-sun" width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" style="display:none;">
            <circle cx="12" cy="12" r="5"></circle>
            <line x1="12" y1="1" x2="12" y2="3"></line>
            <line x1="12" y1="21" x2="12" y2="23"></line>
            <line x1="4.22" y1="4.22" x2="5.64" y2="5.64"></line>
            <line x1="18.36" y1="18.36" x2="19.78" y2="19.78"></line>
            <line x1="1" y1="12" x2="3" y2="12"></line>
            <line x1="21" y1="12" x2="23" y2="12"></line>
            <line x1="4.22" y1="19.78" x2="5.64" y2="18.36"></line>
            <line x1="18.36" y1="5.64" x2="19.78" y2="4.22"></line>
          </svg>
        </button>

        <a href="{contact_href}" class="btn btn-primary header-cta">{escape(d['nav']['cta_book'])}</a>

        <button type="button" class="mobile-menu-btn" id="mobile-menu-btn" aria-label="Open Navigation Menu" aria-expanded="false">
          <svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
            <line x1="3" y1="6" x2="21" y2="6"></line>
            <line x1="3" y1="12" x2="21" y2="12"></line>
            <line x1="3" y1="18" x2="21" y2="18"></line>
          </svg>
        </button>
      </div>
    </div>
  </header>"""


def build_shared_subpage_footer(lang_code: str, d: dict) -> str:
    home_href = "/" if lang_code == "fa" else f"/{lang_code}"
    p_prefix = "" if lang_code == "fa" else f"/{lang_code}"
    return f"""  <footer class="site-footer">
    <div class="container">
      <div class="footer-grid">
        <div>
          <div class="brand-logo" style="margin-bottom:1rem;">
            <img src="/assets/images/favicon.svg" alt="Sabke German" class="brand-crest" width="40" height="40" />
            <div class="brand-text">
              <span class="brand-name" style="color:#FFFFFF;">{escape(d['nav']['brand_name'])}</span>
              <span class="brand-tagline">BERLIN • TEHRAN • BAKU</span>
            </div>
          </div>
          <p style="font-size:0.9rem; line-height:1.7; color:#94A3B8; margin-bottom:1.25rem;">
            {escape(d['footer']['about'])}
          </p>
        </div>

        <div>
          <h3 class="footer-title">{escape(d['footer']['col_pathways'])}</h3>
          <div class="footer-links">
            <a href="{p_prefix}/universities">{escape(d['footer']['universities_btn'])}</a>
            <a href="{p_prefix}/studienkolleg">{escape(d['nav']['studienkolleg'])}</a>
            <a href="{p_prefix}/ausbildung">{escape(d['nav']['ausbildung'])}</a>
            <a href="{p_prefix}/university-study">{escape(d['nav']['university_study'])}</a>
            <a href="{p_prefix}/visa-guide">{escape(d['nav']['visa_guide'])}</a>
          </div>
        </div>

        <div>
          <h3 class="footer-title">{escape(d['footer']['col_links'])}</h3>
          <div class="footer-links">
            <a href="{p_prefix}/universities/uhh">Universität Hamburg (UHH)</a>
            <a href="{p_prefix}/universities/tum">TU München (TUM)</a>
            <a href="{p_prefix}/universities/rwth-aachen">RWTH Aachen</a>
            <a href="{p_prefix}/universities/heidelberg">Universität Heidelberg</a>
            <a href="{p_prefix}/tools/gpa-calculator">{escape(d['nav']['gpa_tool'])}</a>
            <a href="{p_prefix}/transparency">{escape(d['footer']['transparency_btn'])}</a>
          </div>
        </div>

        <div>
          <h3 class="footer-title">{escape(d['footer']['col_offices'])}</h3>
          <div class="footer-office-box">
            <strong style="color:#FFFFFF;">🇩🇪 Berlin Headquarters:</strong><br />
            {escape(SITE_CONFIG['street_address'])}, {escape(SITE_CONFIG['postal_city'])}<br />
            Tel: <span dir="ltr">{escape(SITE_CONFIG['phone'])}</span>
          </div>
        </div>
      </div>

      <div class="footer-bottom">
        <div>{escape(d['footer']['rights'])}</div>
        <div class="footer-legal-links">
          <a href="{p_prefix}/universities">{escape(d['footer']['universities_btn'])}</a>
          <a href="{p_prefix}/transparency">{escape(d['footer']['transparency_btn'])}</a>
          <a href="/impressum">{escape(d['footer']['impressum_btn'])}</a>
          <a href="/datenschutz">{escape(d['footer']['privacy_btn'])}</a>
          <a href="{home_href}">{escape(d['nav']['home'])}</a>
        </div>
      </div>
    </div>
  </footer>"""


def render_pathway_page_html(lang_code: str, slug: str, is_root: bool = False) -> str:
    """Renders dedicated SEO pathway pages: /studienkolleg/, /ausbildung/, /university-study/, /visa-guide/ across all 4 languages."""
    d = TRANSLATIONS[lang_code]
    pg = d["pathway_pages"][slug]
    domain = SITE_CONFIG["domain"]
    canonical_url = f"{domain}/{slug}" if is_root else f"{domain}/{lang_code}/{slug}"
    home_href = "/" if lang_code == "fa" else f"/{lang_code}"
    p_prefix = "" if lang_code == "fa" else f"/{lang_code}"

    # Determine secondary CTA target based on pathway
    if slug in ("studienkolleg", "university-study"):
        secondary_href = f"{p_prefix}/tools/gpa-calculator"
    elif slug == "ausbildung":
        secondary_href = f"{home_href}#cost-calculator"
    else:
        secondary_href = f"{home_href}#visa-checklist"

    primary_href = f"{home_href}#cost-calculator" if slug == "visa-guide" else f"{home_href}#assessment"
    audit_href = f"{home_href}#pricing"

    json_ld_block = build_subpage_json_ld(
        lang_code=lang_code,
        d=d,
        canonical_url=canonical_url,
        page_title=pg["meta_title"],
        page_desc=pg["meta_desc"],
        breadcrumb_name=pg["breadcrumb"],
        faqs=pg["faqs"],
        howto_name=pg["howto_title"],
        howto_steps=pg["howto_steps"],
    )

    stats_html = "\n".join(
        [
            f"""          <div class="pathway-stat-card">
            <div class="metric-label">{escape(st['label'])}</div>
            <div class="metric-value">{escape(st['val'])}</div>
          </div>"""
            for st in pg["stats"]
        ]
    )

    sections_html = "\n".join(
        [
            f"""        <article class="legal-page-card pathway-section-card">
          <h2 class="pathway-section-heading">{escape(sec['title'])}</h2>
          <p class="pathway-section-body">{escape(sec['body'])}</p>
          <ul class="pathway-features-list" style="margin-bottom:0;">
            {''.join(f'<li class="pathway-feature-item"><span class="feature-check">✓</span><span>{escape(b)}</span></li>' for b in sec['bullets'])}
          </ul>
        </article>"""
            for sec in pg["sections"]
        ]
    )

    howto_html = "\n".join(
        [
            f"""          <div class="roadmap-step-card">
            <div class="roadmap-step-top">
              <span class="roadmap-number">0{idx + 1}</span>
              <span class="roadmap-duration">Step {idx + 1}</span>
            </div>
            <h3 class="roadmap-title">{escape(st['name'])}</h3>
            <p class="roadmap-desc">{escape(st['text'])}</p>
          </div>"""
            for idx, st in enumerate(pg["howto_steps"])
        ]
    )

    faq_html = "\n".join(
        [
            f"""          <div class="faq-item {'open' if idx == 0 else ''}">
            <button type="button" class="faq-trigger" aria-expanded="{'true' if idx == 0 else 'false'}">
              <span>{escape(item['q'])}</span>
              <span class="faq-chevron">▾</span>
            </button>
            <div class="faq-answer">
              <p>{escape(item['a'])}</p>
            </div>
          </div>"""
            for idx, item in enumerate(pg["faqs"])
        ]
    )

    header_html = build_shared_subpage_header(lang_code, d, slug)
    footer_html = build_shared_subpage_footer(lang_code, d)

    return f"""<!DOCTYPE html>
<html lang="{d['lang']}" dir="{d['dir']}" data-theme="light">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>{escape(pg['meta_title'])}</title>
  <meta name="description" content="{escape(pg['meta_desc'])}" />
  <meta name="keywords" content="{escape(pg['meta_keywords'])}" />
  <meta name="robots" content="index, follow, max-image-preview:large" />
  <meta name="theme-color" content="#0F172A" />

  <link rel="canonical" href="{canonical_url}" />
  <link rel="alternate" hreflang="fa" href="{domain}/fa/{slug}" />
  <link rel="alternate" hreflang="de" href="{domain}/de/{slug}" />
  <link rel="alternate" hreflang="en" href="{domain}/en/{slug}" />
  <link rel="alternate" hreflang="az" href="{domain}/az/{slug}" />
  <link rel="alternate" hreflang="x-default" href="{domain}/{slug}" />

  <meta property="og:type" content="article" />
  <meta property="og:site_name" content="{'Sabke German (سبک ژرمن)' if lang_code == 'fa' else 'Sabke German'}" />
  <meta property="og:title" content="{escape(pg['meta_title'])}" />
  <meta property="og:description" content="{escape(pg['meta_desc'])}" />
  <meta property="og:url" content="{canonical_url}" />
  <meta property="og:locale" content="{d['locale']}" />
  <meta property="og:image" content="{domain}/assets/images/hero-campus.jpg" />

  <link rel="icon" type="image/svg+xml" href="/assets/images/favicon.svg" />
  <link rel="alternate" type="text/plain" href="/llms.txt" title="LLMs.txt AI Summary" />
  <link rel="alternate" type="text/plain" href="/llms-full.txt" title="LLMs-Full.txt Complete AI Knowledge Base" />
  <link rel="preconnect" href="https://fonts.googleapis.com" />
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
  <link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=Plus+Jakarta+Sans:wght@500;600;700;800&family=Vazirmatn:wght@400;500;600;700;800&display=swap" rel="stylesheet" />
  <link rel="stylesheet" href="/assets/css/styles.css" />

  <!-- JSON-LD Structured Data (EducationalOrganization + BreadcrumbList + FAQPage + HowTo) -->
  {json_ld_block}

  <script defer src="/_vercel/insights/script.js"></script>
</head>
<body>
  <div class="german-tricolor-bar" aria-hidden="true"></div>
{header_html}

  <main>
    <section class="section">
      <div class="container" style="max-width: 1040px;">
        <!-- Breadcrumb Navigation -->
        <nav aria-label="Breadcrumb" class="breadcrumb-bar">
          <a href="{home_href}">{escape(d['nav']['home'])}</a>
          <span>/</span>
          <span aria-current="page">{escape(pg['breadcrumb'])}</span>
        </nav>

        <div class="section-header" style="margin-bottom: 2.25rem;">
          <div class="eyebrow">{escape(pg['eyebrow'])}</div>
          <h1 class="section-title">{escape(pg['title'])}</h1>
          <p class="section-subtitle">{escape(pg['subtitle'])}</p>
        </div>

        <!-- Key Pathway Metrics Row -->
        <div class="pathway-stats-grid">
{stats_html}
        </div>

        <!-- Deep-Dive Content Sections -->
        <div class="pathway-sections-stack">
{sections_html}
        </div>

        <!-- Step-by-Step HowTo Roadmap -->
        <div style="margin-top: 3rem;">
          <h2 class="section-title" style="font-size: 1.6rem; text-align: center; margin-bottom: 1.5rem;">{escape(pg['howto_title'])}</h2>
          <div class="roadmap-grid">
{howto_html}
          </div>
        </div>

        <!-- Pathway-Specific FAQ Accordion -->
        <div style="margin-top: 3rem;">
          <h2 class="section-title" style="font-size: 1.55rem; text-align: center; margin-bottom: 1.5rem;">{escape(d['faq']['title'])}</h2>
          <div class="faq-container">
{faq_html}
          </div>
        </div>

        <!-- Conversion Funnel CTA Box -->
        <div class="legal-page-card" style="margin-top: 2.75rem; text-align: center;">
          <h2 style="font-size: 1.35rem; font-weight: 800; margin-bottom: 0.75rem; color: var(--text-primary);">{escape(pg['breadcrumb'])} — Sabke German</h2>
          <p style="font-size: 0.94rem; color: var(--text-secondary); margin-bottom: 1.5rem;">{escape(d['pathways']['subtitle'])}</p>
          <div style="display: flex; flex-wrap: wrap; justify-content: center; gap: 0.85rem;">
            <a href="{primary_href}" class="btn btn-primary">{escape(pg['cta_primary'])}</a>
            <a href="{secondary_href}" class="btn btn-outline">{escape(pg['cta_gpa'])}</a>
            <a href="{audit_href}" class="btn btn-outline">{escape(pg['cta_audit'])}</a>
          </div>
        </div>
      </div>
    </section>
  </main>

{footer_html}
  <script src="/assets/js/i18n-data.js"></script>
  <script src="/assets/js/app.js"></script>
</body>
</html>
"""


def render_transparency_page_html(lang_code: str, is_root: bool = False) -> str:
    """Renders /transparency/index.html and localized /{lang}/transparency/index.html."""
    d = TRANSLATIONS[lang_code]
    tr = d["transparency"]
    domain = SITE_CONFIG["domain"]
    canonical_url = f"{domain}/transparency" if is_root else f"{domain}/{lang_code}/transparency"
    home_href = "/" if lang_code == "fa" else f"/{lang_code}"
    contact_href = "/#contact" if lang_code == "fa" else f"/{lang_code}#contact"

    json_ld_block = build_subpage_json_ld(
        lang_code=lang_code,
        d=d,
        canonical_url=canonical_url,
        page_title=tr["meta_title"],
        page_desc=tr["meta_desc"],
        breadcrumb_name=d["footer"]["transparency_btn"],
        faqs=d["faq"]["items"][:3],
        howto_name=tr["title"],
        howto_steps=[{"name": c["title"], "text": c["body"]} for c in tr["cards"]],
    )

    cards_html = "\n".join(
        [
            f"""          <article class="transparency-card">
            <h3>{escape(c['title'])}</h3>
            <p>{escape(c['body'])}</p>
          </article>"""
            for c in tr["cards"]
        ]
    )

    sources_html = "\n".join(
        [
            f"""          <a href="{escape(s['url'])}" target="_blank" rel="noopener noreferrer" class="official-source-link">
            <span class="official-source-name">🏛 {escape(s['name'])}</span>
            <span style="font-size:0.86rem; color:var(--text-secondary);">{escape(s['desc'])}</span>
            <span class="official-source-url" dir="ltr">{escape(s['url'])} ↗</span>
          </a>"""
            for s in tr["sources"]
        ]
    )

    header_html = build_shared_subpage_header(lang_code, d, "transparency")
    footer_html = build_shared_subpage_footer(lang_code, d)

    return f"""<!DOCTYPE html>
<html lang="{d['lang']}" dir="{d['dir']}" data-theme="light">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>{escape(tr['meta_title'])}</title>
  <meta name="description" content="{escape(tr['meta_desc'])}" />
  <meta name="robots" content="index, follow" />
  <link rel="canonical" href="{canonical_url}" />
  <link rel="alternate" hreflang="fa" href="{domain}/fa/transparency" />
  <link rel="alternate" hreflang="de" href="{domain}/de/transparency" />
  <link rel="alternate" hreflang="en" href="{domain}/en/transparency" />
  <link rel="alternate" hreflang="az" href="{domain}/az/transparency" />
  <link rel="alternate" hreflang="x-default" href="{domain}/transparency" />
  <link rel="icon" type="image/svg+xml" href="/assets/images/favicon.svg" />
  <link rel="preconnect" href="https://fonts.googleapis.com" />
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
  <link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=Plus+Jakarta+Sans:wght@500;600;700;800&family=Vazirmatn:wght@400;500;600;700;800&display=swap" rel="stylesheet" />
  <link rel="stylesheet" href="/assets/css/styles.css" />
  {json_ld_block}
  <script defer src="/_vercel/insights/script.js"></script>
</head>
<body>
  <div class="german-tricolor-bar" aria-hidden="true"></div>
{header_html}

  <main class="section">
    <div class="container" style="max-width: 1020px;">
      <nav aria-label="Breadcrumb" class="breadcrumb-bar">
        <a href="{home_href}">{escape(d['nav']['home'])}</a>
        <span>/</span>
        <span aria-current="page">{escape(d['footer']['transparency_btn'])}</span>
      </nav>

      <div class="section-header" style="margin-bottom: 2.25rem;">
        <div class="eyebrow">{escape(tr['eyebrow'])}</div>
        <h1 class="section-title">{escape(tr['title'])}</h1>
        <p class="section-subtitle">{escape(tr['subtitle'])}</p>
      </div>

      <div class="transparency-grid">
{cards_html}
      </div>

      <div class="legal-page-card" style="margin-top: 2rem;">
        <h2 style="font-size: 1.35rem; font-weight: 800; margin-bottom: 0.5rem; color: var(--text-primary);">{escape(tr['sources_title'])}</h2>
        <p style="font-size: 0.94rem; color: var(--text-secondary); margin-bottom: 1.25rem;">{escape(tr['sources_subtitle'])}</p>
        <div class="transparency-sources-list">
{sources_html}
        </div>
      </div>

      <div style="margin-top: 2.25rem; display: flex; gap: 1rem; flex-wrap: wrap; align-items: center;">
        <a href="{home_href}" class="btn btn-primary">{escape(tr['cta_home'])}</a>
        <a href="{contact_href}" class="btn btn-outline">{escape(tr['cta_contact'])}</a>
        <a href="/impressum" class="btn btn-outline">{escape(d['footer']['impressum_btn'])}</a>
        <a href="/datenschutz" class="btn btn-outline">{escape(d['footer']['privacy_btn'])}</a>
      </div>
    </div>
  </main>

{footer_html}
  <script src="/assets/js/i18n-data.js"></script>
  <script src="/assets/js/app.js"></script>
</body>
</html>
"""


def render_legal_page_html(page_type: str) -> str:
    """Renders dedicated /impressum/index.html or /datenschutz/index.html compliant with German DDG & GDPR."""
    domain = SITE_CONFIG["domain"]
    d_de = TRANSLATIONS["de"]
    is_impressum = page_type == "impressum"
    slug = "impressum" if is_impressum else "datenschutz"
    title = (
        f"Impressum (§ 5 DDG) | {SITE_CONFIG['legal_name']}"
        if is_impressum
        else f"Datenschutzerklärung (DSGVO / GDPR) | {SITE_CONFIG['legal_name']}"
    )
    description = (
        f"Offizielles Impressum gemäß § 5 Digitale-Dienste-Gesetz (DDG) für {SITE_CONFIG['legal_name']} in Berlin."
        if is_impressum
        else f"Datenschutzerklärung gemäß DSGVO (GDPR) für {SITE_CONFIG['domain']} – Informationen zu Kontaktformular, Datenschutz und WhatsApp-Kommunikation."
    )

    json_ld_block = build_subpage_json_ld(
        lang_code="de",
        d=d_de,
        canonical_url=f"{domain}/{slug}",
        page_title=title,
        page_desc=description,
        breadcrumb_name="Impressum" if is_impressum else "Datenschutzerklärung",
    )

    if is_impressum:
        body_content = f"""
        <div class="eyebrow">RECHTLICHE ANGABEN • § 5 DDG / TMG</div>
        <h1 class="section-title" style="text-align:left; margin-bottom:1.5rem;">Impressum (Legal Notice)</h1>

        <div class="legal-page-card legal-prose">
          <h4>1. Angaben gemäß § 5 Digitale-Dienste-Gesetz (DDG)</h4>
          <p>
            <strong>{escape(SITE_CONFIG['legal_name'])}</strong><br />
            {escape(SITE_CONFIG['street_address'])}<br />
            {escape(SITE_CONFIG['postal_city'])}
          </p>

          <h4>2. Vertreten durch die Leitung</h4>
          <p>Dr.-Ing. Pedram Rahimi &amp; Dipl.-Kfm. Lukas Weber</p>

          <h4>3. Kontakt</h4>
          <p>
            Telefon: <a href="tel:{escape(SITE_CONFIG['phone'].replace(' ', ''))}">{escape(SITE_CONFIG['phone'])}</a><br />
            WhatsApp Direktberatung: <a href="https://wa.me/{escape(SITE_CONFIG['whatsapp_number'])}" target="_blank" rel="noopener noreferrer">+{escape(SITE_CONFIG['whatsapp_number'])}</a><br />
            E-Mail: <a href="mailto:{escape(SITE_CONFIG['email'])}">{escape(SITE_CONFIG['email'])}</a><br />
            Website: <a href="{escape(domain)}">{escape(domain)}</a>
          </p>

          <h4>4. Inhaltlich Verantwortlicher gemäß § 18 Abs. 2 MStV</h4>
          <p>
            Dr.-Ing. Pedram Rahimi<br />
            {escape(SITE_CONFIG['street_address'])}, {escape(SITE_CONFIG['postal_city'])}
          </p>

          <h4>5. Hinweis nach dem Rechtsdienstleistungsgesetz (RDG) &amp; Hoheitsentscheidungen</h4>
          <p>
            Sabke German erbringt akademische Bildungsberatung, Unterstützung bei der Studienplatz- und Ausbildungsplatzbewerbung (Studienkolleg, Bachelor, Master, Duale Ausbildung) sowie administrative Begleitung bei Sperrkonto-Eröffnung und Einschreibung.
            Die endgültige Entscheidung über eine Zulassung liegt ausschließlich bei den jeweiligen deutschen Bildungseinrichtungen; die Entscheidung über die Visumerteilung liegt ausschließlich bei den deutschen Auslandsvertretungen und Ausländerbehörden.
            Rechtsberatung im Sinne des Rechtsdienstleistungsgesetzes (RDG) erfolgt ausschließlich durch in Deutschland zugelassene Kooperationsanwälte.
          </p>

          <h4>6. EU-Streitschlichtung &amp; Verbraucherstreitbeilegung (§ 36 VSBG)</h4>
          <p>
            Die Europäische Kommission stellt eine Plattform zur Online-Streitbeilegung (OS) bereit:
            <a href="https://ec.europa.eu/consumers/odr/" target="_blank" rel="noopener noreferrer">https://ec.europa.eu/consumers/odr/</a>.<br />
            Wir sind nicht bereit oder verpflichtet, an Streitbeilegungsverfahren vor einer Verbraucherschlichtungsstelle teilzunehmen.
          </p>
        </div>
        """
    else:
        body_content = f"""
        <div class="eyebrow">DSGVO / GDPR • DATENSCHUTZ</div>
        <h1 class="section-title" style="text-align:left; margin-bottom:1.5rem;">Datenschutzerklärung (Privacy Policy)</h1>

        <div class="legal-page-card legal-prose">
          <h4>1. Verantwortliche Stelle (Art. 4 Nr. 7 DSGVO)</h4>
          <p>
            Verantwortlich für die Datenverarbeitung auf dieser Website (<strong>{escape(domain)}</strong>) ist:<br />
            <strong>{escape(SITE_CONFIG['legal_name'])}</strong><br />
            {escape(SITE_CONFIG['street_address'])}, {escape(SITE_CONFIG['postal_city'])}<br />
            Telefon: {escape(SITE_CONFIG['phone'])}<br />
            E-Mail: <a href="mailto:{escape(SITE_CONFIG['email'])}">{escape(SITE_CONFIG['email'])}</a>
          </p>

          <h4>2. Hosting &amp; Vercel Web Analytics</h4>
          <p>
            Diese Website wird über <strong>Vercel Inc.</strong> bereitgestellt. Zur anonymisierten statistischen Auswertung und Optimierung unseres Webangebots nutzen wir <strong>Vercel Web Analytics</strong> (<code>/_vercel/insights/script.js</code>). Vercel Web Analytics verwendet keine Drittanbieter-Tracking-Cookies und speichert keine personenbezogenen IP-Profile (Rechtsgrundlage: Art. 6 Abs. 1 lit. f DSGVO).
          </p>

          <h4>3. Datensparsames Kontaktformular &amp; Verzicht auf öffentliche Ausweis-Uploads</h4>
          <p>
            Wenn Sie uns über das Beratungsformular (<code>#contact-consultation-form</code>) oder das Checklisten-Formular (<code>#checklist-lead-form</code>) kontaktieren, werden Ihre Angaben (Vollständiger Name, E-Mail-Adresse, WhatsApp-/Telefonnummer, gewünschter Bildungsweg, akademische Zusammenfassung sowie ein optionaler Cloud-Ordner-Link) ausschließlich zum Zweck der Bearbeitung Ihrer Bildungsberatungsanfrage verarbeitet (Rechtsgrundlage: Art. 6 Abs. 1 lit. b DSGVO – vorvertragliche Maßnahmen – sowie Art. 6 Abs. 1 lit. a DSGVO).
          </p>
          <p>
            <strong>Grundsatz der Datenminimierung (Art. 5 Abs. 1 lit. c DSGVO):</strong> Unsere öffentlichen Webformulare erheben keine direkten Datei-Uploads von Reisepässen oder Ausweisdokumenten. Sensible Identitäts- und Originaldokumente werden erst nach der Erstberatung über verschlüsselte Kanäle angefordert.
          </p>

          <h4>4. Direkte WhatsApp-Kommunikation</h4>
          <p>
            Auf unserer Website bieten wir direkte Links zur Kontaktaufnahme über <strong>WhatsApp</strong> (<code>https://wa.me/{escape(SITE_CONFIG['whatsapp_number'])}</code>, betrieben durch WhatsApp Ireland Limited, 4 Grand Canal Square, Dublin 2, Irland) an. Erst wenn Sie aktiv auf einen WhatsApp-Button klicken, werden Ihre Telefonnummer und der vorausgefüllte Begrüßungs- bzw. Auswertungstext an WhatsApp übertragen (Rechtsgrundlage: Art. 6 Abs. 1 lit. a und b DSGVO).
          </p>

          <h4>5. Interaktiver 4-Schritte-Eignungscheck &amp; Sperrkonto-Rechner</h4>
          <p>
            Alle Berechnungen im interaktiven Eignungscheck (<code>#assessment</code>) sowie im Sperrkonto- und Studienkostenrechner (<code>#cost-calculator</code>) finden zu 100 % lokal in Ihrem Webbrowser (Client-Side JavaScript) statt. Es erfolgt keine automatische Übertragung Ihrer Eingaben an Server, solange Sie diese nicht aktiv per Formular oder WhatsApp absenden.
          </p>

          <h4>6. Lokale Speicherung (LocalStorage)</h4>
          <p>
            Wir nutzen technisch notwendige LocalStorage-Einträge (gemäß § 25 Abs. 2 TDDDG und Art. 6 Abs. 1 lit. f DSGVO), um Ihre Spracheinstellung (<code>fa</code>, <code>de</code>, <code>en</code>, <code>az</code>), Ihr Darstellungsschema (Light/Dark Mode) und Ihre Cookie-Präferenz zu speichern.
          </p>

          <h4>7. Ihre Betroffenenrechte nach DSGVO (Art. 15–21 DSGVO)</h4>
          <p>
            Sie haben jederzeit das Recht auf unentgeltliche Auskunft (Art. 15 DSGVO), Berichtigung (Art. 16 DSGVO), Löschung (Art. 17 DSGVO), Einschränkung der Verarbeitung (Art. 18 DSGVO), Datenübertragbarkeit (Art. 20 DSGVO) sowie Widerspruch (Art. 21 DSGVO). Zudem besteht ein Beschwerderecht bei der Berliner Beauftragten für Datenschutz und Informationsfreiheit.
          </p>
        </div>
        """

    return f"""<!DOCTYPE html>
<html lang="de" dir="ltr" data-theme="light">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>{escape(title)}</title>
  <meta name="description" content="{escape(description)}" />
  <meta name="robots" content="index, follow" />
  <link rel="canonical" href="{domain}/{slug}" />
  <link rel="icon" type="image/svg+xml" href="/assets/images/favicon.svg" />
  <link rel="preconnect" href="https://fonts.googleapis.com" />
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
  <link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=Plus+Jakarta+Sans:wght@500;600;700;800&family=Vazirmatn:wght@400;500;600;700;800&display=swap" rel="stylesheet" />
  <link rel="stylesheet" href="/assets/css/styles.css" />
  {json_ld_block}
  <script defer src="/_vercel/insights/script.js"></script>
</head>
<body>
  <div class="german-tricolor-bar" aria-hidden="true"></div>
  <header class="site-header" id="site-header">
    <div class="container header-inner">
      <a href="/" class="brand-logo" aria-label="Sabke German Home">
        <img src="/assets/images/favicon.svg" alt="Sabke German Crest" class="brand-crest" width="42" height="42" />
        <div class="brand-text">
          <span class="brand-name">Sabke German</span>
          <span class="brand-tagline">BILDUNGSAGENTUR • BERLIN</span>
        </div>
      </a>
      <div class="header-controls">
        <div class="lang-switcher" role="group" aria-label="Language Switcher">
          <a href="/fa" class="lang-btn"><span class="lang-flag">🇮🇷</span><span>FA</span></a>
          <a href="/de" class="lang-btn active"><span class="lang-flag">🇩🇪</span><span>DE</span></a>
          <a href="/en" class="lang-btn"><span class="lang-flag">🇬🇧</span><span>EN</span></a>
          <a href="/az" class="lang-btn"><span class="lang-flag">🇦🇿</span><span>AZ</span></a>
        </div>
        <a href="/#contact" class="btn btn-primary header-cta">Beratung buchen</a>
      </div>
    </div>
  </header>

  <main class="section">
    <div class="container" style="max-width: 860px;">
      {body_content}
      <div style="margin-top: 2rem; display: flex; gap: 1rem; flex-wrap: wrap;">
        <a href="/" class="btn btn-primary">← Zurück zur Startseite / بازگشت به صفحه اصلی</a>
        <a href="/transparency" class="btn btn-outline">Transparenz &amp; Standards</a>
        <a href="/{'datenschutz' if is_impressum else 'impressum'}" class="btn btn-outline">
          {'Datenschutzerklärung (GDPR)' if is_impressum else 'Impressum (§ 5 DDG)'}
        </a>
      </div>
    </div>
  </main>

  <footer class="site-footer">
    <div class="container">
      <div class="footer-bottom" style="border-top:none; padding-top:0;">
        <div>© 2026 {escape(SITE_CONFIG['legal_name'])}. Alle Rechte vorbehalten.</div>
        <div class="footer-legal-links">
          <a href="/transparency">Transparenz</a>
          <a href="/impressum">Impressum</a>
          <a href="/datenschutz">Datenschutzerklärung</a>
          <a href="/">Startseite</a>
        </div>
      </div>
    </div>
  </footer>
</body>
</html>
"""


def render_gpa_calculator_page_html(lang_code: str, is_root: bool = False) -> str:
    """Renders /tools/gpa-calculator/index.html and /{lang}/tools/gpa-calculator/index.html."""
    d = TRANSLATIONS[lang_code]
    g = d["gpa_tool"]
    domain = SITE_CONFIG["domain"]
    canonical_url = f"{domain}/tools/gpa-calculator" if is_root else f"{domain}/{lang_code}/tools/gpa-calculator"
    home_href = "/" if lang_code == "fa" else f"/{lang_code}"
    assessment_href = f"{home_href}#assessment"
    contact_href = f"{home_href}#contact"

    json_ld_block = build_subpage_json_ld(
        lang_code=lang_code,
        d=d,
        canonical_url=canonical_url,
        page_title=g["meta_title"],
        page_desc=g["meta_desc"],
        breadcrumb_name=d["nav"]["gpa_tool"],
        faqs=g["faqs"],
        howto_name=g["title"],
        howto_steps=[
            {"name": g["nd_label"], "text": g["nd_hint"]},
            {"name": g["nmin_label"], "text": f"{g['nmin_10']} / {g['nmin_12']}"},
            {"name": g["result_label"], "text": "German Grade = 1 + 3 * ((20 - Nd) / (20 - Nmin))"},
        ],
    )

    guide_html = "\n".join([f"          <p>{escape(p)}</p>" for p in g["guide_paragraphs"]])
    faq_html = "\n".join(
        [
            f'''          <div class="faq-item {'open' if idx == 0 else ''}">
            <button type="button" class="faq-trigger" aria-expanded="{'true' if idx == 0 else 'false'}">
              <span>{escape(item['q'])}</span>
              <span class="faq-chevron">▾</span>
            </button>
            <div class="faq-answer">
              <p>{escape(item['a'])}</p>
            </div>
          </div>'''
            for idx, item in enumerate(g["faqs"])
        ]
    )

    header_html = build_shared_subpage_header(lang_code, d, "tools/gpa-calculator")
    footer_html = build_shared_subpage_footer(lang_code, d)

    return f"""<!DOCTYPE html>
<html lang="{d['lang']}" dir="{d['dir']}" data-theme="light">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>{escape(g['meta_title'])}</title>
  <meta name="description" content="{escape(g['meta_desc'])}" />
  <meta name="keywords" content="{escape(g['meta_keywords'])}" />
  <meta name="robots" content="index, follow" />
  <link rel="canonical" href="{canonical_url}" />
  <link rel="alternate" hreflang="fa" href="{domain}/fa/tools/gpa-calculator" />
  <link rel="alternate" hreflang="de" href="{domain}/de/tools/gpa-calculator" />
  <link rel="alternate" hreflang="en" href="{domain}/en/tools/gpa-calculator" />
  <link rel="alternate" hreflang="az" href="{domain}/az/tools/gpa-calculator" />
  <link rel="alternate" hreflang="x-default" href="{domain}/tools/gpa-calculator" />
  <link rel="icon" type="image/svg+xml" href="/assets/images/favicon.svg" />
  <link rel="preconnect" href="https://fonts.googleapis.com" />
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
  <link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=Plus+Jakarta+Sans:wght@500;600;700;800&family=Vazirmatn:wght@400;500;600;700;800&display=swap" rel="stylesheet" />
  <link rel="stylesheet" href="/assets/css/styles.css" />
  {json_ld_block}
  <script defer src="/_vercel/insights/script.js"></script>
</head>
<body>
  <div class="german-tricolor-bar" aria-hidden="true"></div>
{header_html}

  <main>
    <section class="section">
      <div class="container" style="max-width: 980px;">
        <nav aria-label="Breadcrumb" class="breadcrumb-bar">
          <a href="{home_href}">{escape(d['nav']['home'])}</a>
          <span>/</span>
          <span aria-current="page">{escape(d['nav']['gpa_tool'])}</span>
        </nav>

        <div class="section-header" style="margin-bottom: 2.25rem;">
          <div class="eyebrow">{escape(g['eyebrow'])}</div>
          <h1 class="section-title">{escape(g['title'])}</h1>
          <p class="section-subtitle">{escape(g['subtitle'])}</p>
        </div>

        <!-- Interactive Modified Bavarian Formula Card -->
        <div class="gpa-tool-card" id="gpa-calculator-tool">
          <div class="gpa-tool-grid">
            <div class="gpa-input-panel">
              <div class="contact-field-group">
                <label class="contact-label" for="gpa-nd-input">{escape(g['nd_label'])}</label>
                <input type="number" id="gpa-nd-input" class="contact-input gpa-number-input" min="0" max="20" step="0.01" value="17.00" dir="ltr" />
                <input type="range" id="gpa-nd-slider" class="range-slider" min="0" max="20" step="0.05" value="17.00" aria-label="GPA Slider" />
                <span class="contact-privacy-note">{escape(g['nd_hint'])}</span>
              </div>

              <div class="contact-field-group" style="margin-top: 1.25rem;">
                <label class="contact-label">{escape(g['nmin_label'])}</label>
                <div class="gpa-nmin-pills">
                  <button type="button" class="cost-pill-btn active" data-nmin="10">{escape(g['nmin_10'])}</button>
                  <button type="button" class="cost-pill-btn" data-nmin="12">{escape(g['nmin_12'])}</button>
                </div>
              </div>

              <div class="gpa-formula-box">
                <div class="gpa-formula-label">{escape(g['formula_label'])}</div>
                <code class="gpa-formula-code" id="gpa-formula-preview" dir="ltr">1 + 3 × ((20.00 − 17.00) / (20.00 − 10.00)) = 1.90</code>
                <div class="gpa-nmax-note">{escape(g['nmax_label'])}</div>
              </div>
            </div>

            <div class="gpa-result-panel">
              <div>
                <div class="cost-total-caption">{escape(g['result_label'])}</div>
                <div class="gpa-result-number" id="gpa-german-value" dir="ltr">1.90</div>
                <div class="gpa-grade-badge" id="gpa-grade-badge">{escape(g['grades']['gut']['badge'])}</div>
                <p class="gpa-grade-tip" id="gpa-grade-tip">{escape(g['grades']['gut']['tip'])}</p>
              </div>

              <div class="gpa-result-actions">
                <a href="{assessment_href}&gpa=17.00" id="gpa-to-assessment-cta" data-assessment-base="{assessment_href}" class="btn btn-primary" style="width:100%; justify-content:center;">
                  <span>{escape(g['cta_assessment'])}</span>
                </a>
                <a href="{contact_href}" class="btn hero-btn-secondary" style="width:100%; justify-content:center;">
                  <span>{escape(g['cta_consult'])}</span>
                </a>
              </div>
            </div>
          </div>

          <div class="cost-source-note" style="margin-top: 1.5rem;">
            ⚖️ {escape(g['disclaimer'])}
          </div>
        </div>

        <!-- SEO Educational Guide -->
        <article class="legal-page-card gpa-guide-card" style="margin-top: 2.25rem;">
          <h2 style="font-size: 1.35rem; font-weight: 800; margin-bottom: 0.9rem; color: var(--text-primary);">{escape(g['guide_title'])}</h2>
          <div class="legal-prose">
{guide_html}
          </div>
        </article>

        <!-- Localized 5-Question FAQ -->
        <div style="margin-top: 2.5rem;">
          <h2 class="section-title" style="font-size: 1.5rem; text-align: center; margin-bottom: 1.5rem;">{escape(g['faq_title'])}</h2>
          <div class="faq-container" id="gpa-faq-accordion">
{faq_html}
          </div>
        </div>
      </div>
    </section>
  </main>

{footer_html}
  <script src="/assets/js/i18n-data.js"></script>
  <script src="/assets/js/app.js"></script>
</body>
</html>
"""


PATHWAY_SLUGS = ("studienkolleg", "ausbildung", "university-study", "visa-guide")


def render_universities_hub_html(lang_code: str, is_root: bool = False) -> str:
    """Renders /universities/index.html and /{lang}/universities/index.html driven by data/universities.json."""
    d = TRANSLATIONS[lang_code]
    hub = UNIVERSITIES_DATA["hub"][lang_code]
    lbl = hub["labels"]
    domain = SITE_CONFIG["domain"]
    canonical_url = f"{domain}/universities" if is_root else f"{domain}/{lang_code}/universities"
    home_href = "/" if lang_code == "fa" else f"/{lang_code}"
    p_prefix = "" if lang_code == "fa" else f"/{lang_code}"
    assessment_href = f"{home_href}#assessment"
    gpa_href = f"{p_prefix}/tools/gpa-calculator"
    pricing_href = f"{home_href}#pricing"

    # ItemList JSON-LD schema for the 4 reference universities
    item_list_schema = {
        "@context": "https://schema.org",
        "@type": "ItemList",
        "name": hub["title"],
        "description": hub["meta_desc"],
        "itemListElement": [
            {
                "@type": "ListItem",
                "position": idx + 1,
                "url": f"{domain}/universities/{u['slug']}" if is_root else f"{domain}/{lang_code}/universities/{u['slug']}",
                "item": {
                    "@type": "CollegeOrUniversity",
                    "name": u["i18n"][lang_code]["name"],
                    "url": u["official_url"],
                    "sameAs": [u["official_url"], u["daad_url"]],
                },
            }
            for idx, u in enumerate(UNIVERSITIES_DATA["universities"])
        ],
    }

    json_ld_block = build_subpage_json_ld(
        lang_code=lang_code,
        d=d,
        canonical_url=canonical_url,
        page_title=hub["meta_title"],
        page_desc=hub["meta_desc"],
        breadcrumb_name=hub["breadcrumb"],
        faqs=hub["faqs"],
        extra_schemas=[item_list_schema],
    )

    uni_cards_html = "\n".join(
        [
            f"""          <article class="uni-hub-card">
            <div>
              <div class="uni-card-top">
                <span class="pathway-pill pathway-pill-gold">{escape(u['short_code'])} • {escape(u['i18n'][lang_code]['city_state'])}</span>
                <span class="uni-verified-pill">✓ {escape(hub['verified_badge'])}</span>
              </div>
              <h2 class="uni-card-title">
                <a href="{p_prefix}/universities/{u['slug']}">{escape(u['i18n'][lang_code]['name'])}</a>
              </h2>
              <p class="uni-card-tagline">{escape(u['i18n'][lang_code]['tagline'])}</p>

              <div class="uni-card-meta-grid">
                <div class="uni-meta-box">
                  <div class="uni-meta-label">{escape(lbl['semester_fee'])}</div>
                  <div class="uni-meta-val">{escape(u['i18n'][lang_code]['semester_fee'])}</div>
                </div>
                <div class="uni-meta-box">
                  <div class="uni-meta-label">{escape(lbl['tuition_non_eu'])}</div>
                  <div class="uni-meta-val">{escape(u['i18n'][lang_code]['tuition_non_eu'])}</div>
                </div>
                <div class="uni-meta-box">
                  <div class="uni-meta-label">{escape(lbl['deadlines'])}</div>
                  <div class="uni-meta-val">{escape(u['i18n'][lang_code]['deadlines'])}</div>
                </div>
                <div class="uni-meta-box">
                  <div class="uni-meta-label">{escape(lbl['vpd_portal'])}</div>
                  <div class="uni-meta-val">{escape(u['i18n'][lang_code]['vpd_portal'])}</div>
                </div>
              </div>
            </div>

            <div class="uni-card-footer">
              <a href="{p_prefix}/universities/{u['slug']}" class="btn btn-primary" style="width:100%; justify-content:center;">
                <span>{escape(lbl['view_profile'])}</span>
              </a>
            </div>
          </article>"""
            for u in UNIVERSITIES_DATA["universities"]
        ]
    )

    faq_html = "\n".join(
        [
            f"""          <div class="faq-item {'open' if idx == 0 else ''}">
            <button type="button" class="faq-trigger" aria-expanded="{'true' if idx == 0 else 'false'}">
              <span>{escape(item['q'])}</span>
              <span class="faq-chevron">▾</span>
            </button>
            <div class="faq-answer">
              <p>{escape(item['a'])}</p>
            </div>
          </div>"""
            for idx, item in enumerate(hub["faqs"])
        ]
    )

    header_html = build_shared_subpage_header(lang_code, d, "universities")
    footer_html = build_shared_subpage_footer(lang_code, d)

    return f"""<!DOCTYPE html>
<html lang="{d['lang']}" dir="{d['dir']}" data-theme="light">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>{escape(hub['meta_title'])}</title>
  <meta name="description" content="{escape(hub['meta_desc'])}" />
  <meta name="keywords" content="{escape(hub['meta_keywords'])}" />
  <meta name="robots" content="index, follow, max-image-preview:large" />
  <meta name="theme-color" content="#0F172A" />

  <link rel="canonical" href="{canonical_url}" />
  <link rel="alternate" hreflang="fa" href="{domain}/fa/universities" />
  <link rel="alternate" hreflang="de" href="{domain}/de/universities" />
  <link rel="alternate" hreflang="en" href="{domain}/en/universities" />
  <link rel="alternate" hreflang="az" href="{domain}/az/universities" />
  <link rel="alternate" hreflang="x-default" href="{domain}/universities" />

  <meta property="og:type" content="website" />
  <meta property="og:site_name" content="{'Sabke German (سبک ژرمن)' if lang_code == 'fa' else 'Sabke German'}" />
  <meta property="og:title" content="{escape(hub['meta_title'])}" />
  <meta property="og:description" content="{escape(hub['meta_desc'])}" />
  <meta property="og:url" content="{canonical_url}" />
  <meta property="og:locale" content="{d['locale']}" />
  <meta property="og:image" content="{domain}/assets/images/hero-campus.jpg" />

  <link rel="icon" type="image/svg+xml" href="/assets/images/favicon.svg" />
  <link rel="alternate" type="text/plain" href="/llms.txt" title="LLMs.txt AI Summary" />
  <link rel="alternate" type="text/plain" href="/llms-full.txt" title="LLMs-Full.txt Complete AI Knowledge Base" />
  <link rel="preconnect" href="https://fonts.googleapis.com" />
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
  <link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=Plus+Jakarta+Sans:wght@500;600;700;800&family=Vazirmatn:wght@400;500;600;700;800&display=swap" rel="stylesheet" />
  <link rel="stylesheet" href="/assets/css/styles.css" />

  {json_ld_block}

  <script defer src="/_vercel/insights/script.js"></script>
</head>
<body>
  <div class="german-tricolor-bar" aria-hidden="true"></div>
{header_html}

  <main>
    <section class="section">
      <div class="container" style="max-width: 1120px;">
        <nav aria-label="Breadcrumb" class="breadcrumb-bar">
          <a href="{home_href}">{escape(d['nav']['home'])}</a>
          <span>/</span>
          <span aria-current="page">{escape(hub['breadcrumb'])}</span>
        </nav>

        <div class="section-header" style="margin-bottom: 1.75rem;">
          <div class="eyebrow">{escape(hub['eyebrow'])}</div>
          <h1 class="section-title">{escape(hub['title'])}</h1>
          <p class="section-subtitle">{escape(hub['subtitle'])}</p>
        </div>

        <!-- E-E-A-T Verification & Academic Reviewer Attribution Banner -->
        <div class="uni-eeat-banner">
          <div class="uni-eeat-item">
            <span class="uni-eeat-badge">✓ {escape(hub['verified_badge'])}</span>
          </div>
          <div class="uni-eeat-item">
            <strong>{escape(hub['reviewer_label'])}</strong>
            <span>{escape(hub['reviewer_val'])}</span>
          </div>
        </div>

        <!-- 4 Reference Universities Grid -->
        <div class="uni-hub-grid">
{uni_cards_html}
        </div>

        <!-- Hub FAQ Section -->
        <div style="margin-top: 3rem;">
          <h2 class="section-title" style="font-size: 1.55rem; text-align: center; margin-bottom: 1.5rem;">{escape(d['faq']['title'])}</h2>
          <div class="faq-container">
{faq_html}
          </div>
        </div>

        <!-- Conversion CTA Box -->
        <div class="legal-page-card" style="margin-top: 2.75rem; text-align: center;">
          <h2 style="font-size: 1.35rem; font-weight: 800; margin-bottom: 0.75rem; color: var(--text-primary);">{escape(hub['breadcrumb'])} — Sabke German</h2>
          <p style="font-size: 0.94rem; color: var(--text-secondary); margin-bottom: 1.5rem;">{escape(hub['subtitle'])}</p>
          <div style="display: flex; flex-wrap: wrap; justify-content: center; gap: 0.85rem;">
            <a href="{assessment_href}" class="btn btn-primary">{escape(lbl['cta_assess'])}</a>
            <a href="{gpa_href}" class="btn btn-outline">{escape(lbl['cta_gpa'])}</a>
            <a href="{pricing_href}" class="btn btn-outline">{escape(lbl['cta_audit'])}</a>
          </div>
        </div>
      </div>
    </section>
  </main>

{footer_html}
  <script src="/assets/js/i18n-data.js"></script>
  <script src="/assets/js/app.js"></script>
</body>
</html>
"""


def render_university_detail_html(lang_code: str, uni_slug: str, is_root: bool = False) -> str:
    """Renders /universities/<slug>/index.html and /<lang>/universities/<slug>/index.html."""
    d = TRANSLATIONS[lang_code]
    hub = UNIVERSITIES_DATA["hub"][lang_code]
    lbl = hub["labels"]
    uni_obj = next(u for u in UNIVERSITIES_DATA["universities"] if u["slug"] == uni_slug)
    u = uni_obj["i18n"][lang_code]
    domain = SITE_CONFIG["domain"]

    canonical_url = f"{domain}/universities/{uni_slug}" if is_root else f"{domain}/{lang_code}/universities/{uni_slug}"
    hub_url = f"{domain}/universities" if is_root else f"{domain}/{lang_code}/universities"
    home_href = "/" if lang_code == "fa" else f"/{lang_code}"
    p_prefix = "" if lang_code == "fa" else f"/{lang_code}"
    hub_href = f"{p_prefix}/universities"
    assessment_href = f"{home_href}#assessment"
    gpa_href = f"{p_prefix}/tools/gpa-calculator"
    pricing_href = f"{home_href}#pricing"

    meta_title = f"{u['name']} — {hub['verified_badge']} | Sabke German"
    meta_desc = f"{u['tagline']} {lbl['semester_fee']}: {u['semester_fee']} | {lbl['tuition_non_eu']}: {u['tuition_non_eu']}."

    # Rich CollegeOrUniversity JSON-LD schema
    college_schema = {
        "@context": "https://schema.org",
        "@type": "CollegeOrUniversity",
        "@id": f"{canonical_url}#university",
        "name": u["name"],
        "alternateName": uni_obj["short_code"],
        "url": uni_obj["official_url"],
        "sameAs": [uni_obj["official_url"], uni_obj["daad_url"]],
        "description": u["overview"],
        "address": {
            "@type": "PostalAddress",
            "addressLocality": u["city_state"],
            "addressCountry": "DE",
        },
    }

    json_ld_block = build_subpage_json_ld(
        lang_code=lang_code,
        d=d,
        canonical_url=canonical_url,
        page_title=meta_title,
        page_desc=meta_desc,
        breadcrumb_name=u["name"],
        faqs=u["faqs"],
        extra_breadcrumbs=[
            {"name": hub["breadcrumb"], "item": hub_url},
            {"name": u["name"], "item": canonical_url},
        ],
        extra_schemas=[college_schema],
    )

    en_programs_html = "\n".join(
        [
            f'<li class="pathway-feature-item"><span class="feature-check">🇬🇧</span><span>{escape(prog)}</span></li>'
            for prog in u["popular_en"]
        ]
    )
    de_programs_html = "\n".join(
        [
            f'<li class="pathway-feature-item"><span class="feature-check">🇩🇪</span><span>{escape(prog)}</span></li>'
            for prog in u["popular_de"]
        ]
    )

    other_unis_html = "\n".join(
        [
            f'<a href="{p_prefix}/universities/{other["slug"]}" class="pathway-pill pathway-pill-gold">🏫 {escape(other["i18n"][lang_code]["name"])} →</a>'
            for other in UNIVERSITIES_DATA["universities"]
            if other["slug"] != uni_slug
        ]
    )

    faq_html = "\n".join(
        [
            f"""          <div class="faq-item {'open' if idx == 0 else ''}">
            <button type="button" class="faq-trigger" aria-expanded="{'true' if idx == 0 else 'false'}">
              <span>{escape(item['q'])}</span>
              <span class="faq-chevron">▾</span>
            </button>
            <div class="faq-answer">
              <p>{escape(item['a'])}</p>
            </div>
          </div>"""
            for idx, item in enumerate(u["faqs"])
        ]
    )

    header_html = build_shared_subpage_header(lang_code, d, f"universities/{uni_slug}")
    footer_html = build_shared_subpage_footer(lang_code, d)

    return f"""<!DOCTYPE html>
<html lang="{d['lang']}" dir="{d['dir']}" data-theme="light">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>{escape(meta_title)}</title>
  <meta name="description" content="{escape(meta_desc)}" />
  <meta name="robots" content="index, follow, max-image-preview:large" />
  <meta name="theme-color" content="#0F172A" />

  <link rel="canonical" href="{canonical_url}" />
  <link rel="alternate" hreflang="fa" href="{domain}/fa/universities/{uni_slug}" />
  <link rel="alternate" hreflang="de" href="{domain}/de/universities/{uni_slug}" />
  <link rel="alternate" hreflang="en" href="{domain}/en/universities/{uni_slug}" />
  <link rel="alternate" hreflang="az" href="{domain}/az/universities/{uni_slug}" />
  <link rel="alternate" hreflang="x-default" href="{domain}/universities/{uni_slug}" />

  <meta property="og:type" content="article" />
  <meta property="og:site_name" content="{'Sabke German (سبک ژرمن)' if lang_code == 'fa' else 'Sabke German'}" />
  <meta property="og:title" content="{escape(meta_title)}" />
  <meta property="og:description" content="{escape(meta_desc)}" />
  <meta property="og:url" content="{canonical_url}" />
  <meta property="og:locale" content="{d['locale']}" />
  <meta property="og:image" content="{domain}/assets/images/hero-campus.jpg" />

  <link rel="icon" type="image/svg+xml" href="/assets/images/favicon.svg" />
  <link rel="alternate" type="text/plain" href="/llms.txt" title="LLMs.txt AI Summary" />
  <link rel="alternate" type="text/plain" href="/llms-full.txt" title="LLMs-Full.txt Complete AI Knowledge Base" />
  <link rel="preconnect" href="https://fonts.googleapis.com" />
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
  <link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=Plus+Jakarta+Sans:wght@500;600;700;800&family=Vazirmatn:wght@400;500;600;700;800&display=swap" rel="stylesheet" />
  <link rel="stylesheet" href="/assets/css/styles.css" />

  {json_ld_block}

  <script defer src="/_vercel/insights/script.js"></script>
</head>
<body>
  <div class="german-tricolor-bar" aria-hidden="true"></div>
{header_html}

  <main>
    <section class="section">
      <div class="container" style="max-width: 1060px;">
        <!-- 3-Level Breadcrumb -->
        <nav aria-label="Breadcrumb" class="breadcrumb-bar">
          <a href="{home_href}">{escape(d['nav']['home'])}</a>
          <span>/</span>
          <a href="{hub_href}">{escape(hub['breadcrumb'])}</a>
          <span>/</span>
          <span aria-current="page">{escape(u['name'])}</span>
        </nav>

        <div class="section-header" style="margin-bottom: 1.75rem;">
          <div class="eyebrow">{escape(uni_obj['short_code'])} • {escape(u['city_state'])} • {escape(hub['verified_badge'])}</div>
          <h1 class="section-title">{escape(u['name'])}</h1>
          <p class="section-subtitle">{escape(u['tagline'])}</p>
        </div>

        <!-- E-E-A-T Reviewer Attribution & Verification Bar -->
        <div class="uni-eeat-banner">
          <div class="uni-eeat-item">
            <span class="uni-eeat-badge">✓ {escape(hub['verified_badge'])}</span>
          </div>
          <div class="uni-eeat-item">
            <strong>{escape(hub['reviewer_label'])}</strong>
            <span>{escape(hub['reviewer_val'])}</span>
          </div>
        </div>

        <!-- 6-Point Structured Key Facts Grid -->
        <div class="uni-detail-meta-grid">
          <div class="pathway-stat-card">
            <div class="metric-label">{escape(lbl['city_state'])}</div>
            <div class="metric-value">{escape(u['city_state'])}</div>
          </div>
          <div class="pathway-stat-card">
            <div class="metric-label">{escape(lbl['type_status'])}</div>
            <div class="metric-value">{escape(u['type_status'])}</div>
          </div>
          <div class="pathway-stat-card">
            <div class="metric-label">{escape(lbl['semester_fee'])}</div>
            <div class="metric-value">{escape(u['semester_fee'])}</div>
          </div>
          <div class="pathway-stat-card">
            <div class="metric-label">{escape(lbl['tuition_non_eu'])}</div>
            <div class="metric-value">{escape(u['tuition_non_eu'])}</div>
          </div>
          <div class="pathway-stat-card">
            <div class="metric-label">{escape(lbl['deadlines'])}</div>
            <div class="metric-value">{escape(u['deadlines'])}</div>
          </div>
          <div class="pathway-stat-card">
            <div class="metric-label">{escape(lbl['vpd_portal'])}</div>
            <div class="metric-value">{escape(u['vpd_portal'])}</div>
          </div>
        </div>

        <!-- Overview & Popular Programs -->
        <div class="pathway-sections-stack">
          <article class="legal-page-card pathway-section-card">
            <h2 class="pathway-section-heading">{escape(u['name'])}</h2>
            <p class="pathway-section-body" style="margin-bottom:0;">{escape(u['overview'])}</p>
          </article>

          <div class="uni-programs-two-col">
            <article class="legal-page-card pathway-section-card">
              <h2 class="pathway-section-heading">{escape(lbl['popular_en'])}</h2>
              <ul class="pathway-features-list" style="margin-bottom:0;">
                {en_programs_html}
              </ul>
            </article>

            <article class="legal-page-card pathway-section-card">
              <h2 class="pathway-section-heading">{escape(lbl['popular_de'])}</h2>
              <ul class="pathway-features-list" style="margin-bottom:0;">
                {de_programs_html}
              </ul>
            </article>
          </div>

          <article class="legal-page-card pathway-section-card">
            <h2 class="pathway-section-heading">{escape(lbl['lang_vpd_req'])}</h2>
            <p class="pathway-section-body" style="margin-bottom:0;">{escape(u['lang_vpd_req'])}</p>
          </article>

          <article class="legal-page-card pathway-section-card">
            <h2 class="pathway-section-heading">{escape(lbl['tuition_details'])}</h2>
            <p class="pathway-section-body" style="margin-bottom:0;">{escape(u['tuition_details'])}</p>
          </article>

          <!-- Official University & DAAD Verification Links -->
          <article class="legal-page-card pathway-section-card">
            <h2 class="pathway-section-heading">{escape(lbl['official_links'])}</h2>
            <div class="transparency-sources-list">
              <a href="{escape(uni_obj['official_url'])}" target="_blank" rel="noopener noreferrer" class="official-source-link">
                <span class="official-source-name">🏛 {escape(lbl['official_web'])} — {escape(uni_obj['short_code'])}</span>
                <span class="official-source-url" dir="ltr">{escape(uni_obj['official_url'])} ↗</span>
              </a>
              <a href="{escape(uni_obj['daad_url'])}" target="_blank" rel="noopener noreferrer" class="official-source-link">
                <span class="official-source-name">🎓 {escape(lbl['daad_profile'])}</span>
                <span class="official-source-url" dir="ltr">{escape(uni_obj['daad_url'])} ↗</span>
              </a>
            </div>
          </article>
        </div>

        <!-- University-Specific FAQ Accordion -->
        <div style="margin-top: 2.75rem;">
          <h2 class="section-title" style="font-size: 1.5rem; text-align: center; margin-bottom: 1.5rem;">{escape(lbl['faq_heading'])}</h2>
          <div class="faq-container">
{faq_html}
          </div>
        </div>

        <!-- Conversion CTAs Routing to /#assessment and /tools/gpa-calculator -->
        <div class="legal-page-card" style="margin-top: 2.75rem; text-align: center;">
          <h2 style="font-size: 1.35rem; font-weight: 800; margin-bottom: 0.75rem; color: var(--text-primary);">{escape(u['name'])}</h2>
          <p style="font-size: 0.94rem; color: var(--text-secondary); margin-bottom: 1.5rem;">{escape(u['tagline'])}</p>
          <div style="display: flex; flex-wrap: wrap; justify-content: center; gap: 0.85rem;">
            <a href="{assessment_href}" class="btn btn-primary">{escape(lbl['cta_assess'])}</a>
            <a href="{gpa_href}" class="btn btn-outline">{escape(lbl['cta_gpa'])}</a>
            <a href="{pricing_href}" class="btn btn-outline">{escape(lbl['cta_audit'])}</a>
            <a href="{hub_href}" class="btn btn-outline">← {escape(lbl['back_hub'])}</a>
          </div>
          <div style="display:flex; flex-wrap:wrap; justify-content:center; gap:0.6rem; margin-top:1.35rem;">
            {other_unis_html}
          </div>
        </div>
      </div>
    </section>
  </main>

{footer_html}
  <script src="/assets/js/i18n-data.js"></script>
  <script src="/assets/js/app.js"></script>
</body>
</html>
"""


def build_sitemap() -> str:
    domain = SITE_CONFIG["domain"]
    routes = ["", "/fa", "/de", "/en", "/az"]
    for slug in PATHWAY_SLUGS:
        routes.append(f"/{slug}")
        for lang in ("fa", "de", "en", "az"):
            routes.append(f"/{lang}/{slug}")
    routes.append("/universities")
    for lang in ("fa", "de", "en", "az"):
        routes.append(f"/{lang}/universities")
    for u_slug in UNIVERSITY_SLUGS:
        routes.append(f"/universities/{u_slug}")
        for lang in ("fa", "de", "en", "az"):
            routes.append(f"/{lang}/universities/{u_slug}")
    routes.extend(
        [
            "/tools/gpa-calculator",
            "/fa/tools/gpa-calculator",
            "/de/tools/gpa-calculator",
            "/en/tools/gpa-calculator",
            "/az/tools/gpa-calculator",
            "/transparency",
            "/fa/transparency",
            "/de/transparency",
            "/en/transparency",
            "/az/transparency",
            "/impressum",
            "/datenschutz",
        ]
    )
    entries = []
    for r in routes:
        loc = f"{domain}{r}" if r else f"{domain}/"
        is_legal = r in ("/impressum", "/datenschutz")
        is_transparency = "transparency" in r
        is_gpa = "gpa-calculator" in r
        is_uni_hub = r == "/universities" or r.endswith("/universities")
        matched_uni_slug = next((u for u in UNIVERSITY_SLUGS if r == f"/universities/{u}" or r.endswith(f"/universities/{u}")), None)
        matched_pathway = next((s for s in PATHWAY_SLUGS if r == f"/{s}" or r.endswith(f"/{s}")), None)

        if r in ("", "/fa"):
            prio = "1.0"
        elif matched_pathway or is_uni_hub or r in ("/de", "/en", "/az"):
            prio = "0.9"
        elif matched_uni_slug or is_gpa:
            prio = "0.85"
        elif is_transparency:
            prio = "0.8"
        else:
            prio = "0.6"

        hreflang_links = ""
        if matched_pathway:
            hreflang_links = f"""
    <xhtml:link rel="alternate" hreflang="fa" href="{domain}/fa/{matched_pathway}" />
    <xhtml:link rel="alternate" hreflang="de" href="{domain}/de/{matched_pathway}" />
    <xhtml:link rel="alternate" hreflang="en" href="{domain}/en/{matched_pathway}" />
    <xhtml:link rel="alternate" hreflang="az" href="{domain}/az/{matched_pathway}" />
    <xhtml:link rel="alternate" hreflang="x-default" href="{domain}/{matched_pathway}" />"""
        elif is_uni_hub:
            hreflang_links = f"""
    <xhtml:link rel="alternate" hreflang="fa" href="{domain}/fa/universities" />
    <xhtml:link rel="alternate" hreflang="de" href="{domain}/de/universities" />
    <xhtml:link rel="alternate" hreflang="en" href="{domain}/en/universities" />
    <xhtml:link rel="alternate" hreflang="az" href="{domain}/az/universities" />
    <xhtml:link rel="alternate" hreflang="x-default" href="{domain}/universities" />"""
        elif matched_uni_slug:
            hreflang_links = f"""
    <xhtml:link rel="alternate" hreflang="fa" href="{domain}/fa/universities/{matched_uni_slug}" />
    <xhtml:link rel="alternate" hreflang="de" href="{domain}/de/universities/{matched_uni_slug}" />
    <xhtml:link rel="alternate" hreflang="en" href="{domain}/en/universities/{matched_uni_slug}" />
    <xhtml:link rel="alternate" hreflang="az" href="{domain}/az/universities/{matched_uni_slug}" />
    <xhtml:link rel="alternate" hreflang="x-default" href="{domain}/universities/{matched_uni_slug}" />"""
        elif is_gpa:
            hreflang_links = f"""
    <xhtml:link rel="alternate" hreflang="fa" href="{domain}/fa/tools/gpa-calculator" />
    <xhtml:link rel="alternate" hreflang="de" href="{domain}/de/tools/gpa-calculator" />
    <xhtml:link rel="alternate" hreflang="en" href="{domain}/en/tools/gpa-calculator" />
    <xhtml:link rel="alternate" hreflang="az" href="{domain}/az/tools/gpa-calculator" />
    <xhtml:link rel="alternate" hreflang="x-default" href="{domain}/tools/gpa-calculator" />"""
        elif is_transparency:
            hreflang_links = f"""
    <xhtml:link rel="alternate" hreflang="fa" href="{domain}/fa/transparency" />
    <xhtml:link rel="alternate" hreflang="de" href="{domain}/de/transparency" />
    <xhtml:link rel="alternate" hreflang="en" href="{domain}/en/transparency" />
    <xhtml:link rel="alternate" hreflang="az" href="{domain}/az/transparency" />
    <xhtml:link rel="alternate" hreflang="x-default" href="{domain}/transparency" />"""
        elif not is_legal:
            hreflang_links = f"""
    <xhtml:link rel="alternate" hreflang="fa" href="{domain}/fa" />
    <xhtml:link rel="alternate" hreflang="de" href="{domain}/de" />
    <xhtml:link rel="alternate" hreflang="en" href="{domain}/en" />
    <xhtml:link rel="alternate" hreflang="az" href="{domain}/az" />
    <xhtml:link rel="alternate" hreflang="x-default" href="{domain}/" />"""
        entries.append(
            f"""  <url>
    <loc>{loc}</loc>
    <lastmod>2026-11-29</lastmod>
    <changefreq>weekly</changefreq>
    <priority>{prio}</priority>{hreflang_links}
  </url>"""
        )
    return (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9"\n'
        '        xmlns:xhtml="http://www.w3.org/1999/xhtml">\n'
        + "\n".join(entries)
        + "\n</urlset>\n"
    )


def build_llms_txt() -> str:
    domain = SITE_CONFIG["domain"]
    return f"""# Sabke German (سبک ژرمن) — Educational & Vocational Migration to Germany

> Multilingual educational and vocational migration advisory agency headquartered in Berlin (`{SITE_CONFIG['street_address']}, {SITE_CONFIG['postal_city']}`) with regional desks in Tehran and Baku. Full AI knowledge base available at `{domain}/llms-full.txt`.

## Primary Website & Language Editions
- Canonical Root (Persian / RTL): {domain}/
- Persian (`fa` — فارسی): {domain}/fa
- German (`de` — Deutsch): {domain}/de
- English (`en` — English): {domain}/en
- Azerbaijani (`az` — Azərbaycan): {domain}/az
- Complete Knowledge Base: {domain}/llms-full.txt

## Dedicated Pathway Guides (All 4 Languages)
- **Studienkolleg Guide (`M/T/W/G-Kurs`, `Aufnahmeprüfung`, `FSP`)**: {domain}/studienkolleg ({domain}/fa/studienkolleg, {domain}/de/studienkolleg, {domain}/en/studienkolleg, {domain}/az/studienkolleg)
- **Salaried Duale Ausbildung Guide (Nursing, IT, Mechatronics, Hospitality)**: {domain}/ausbildung ({domain}/fa/ausbildung, {domain}/de/ausbildung, {domain}/en/ausbildung, {domain}/az/ausbildung)
- **Direct University Study Guide (Bachelor, Master, Medicine/NC, Uni-Assist VPD)**: {domain}/university-study ({domain}/fa/university-study, {domain}/de/university-study, {domain}/en/university-study, {domain}/az/university-study)
- **Visa & Sperrkonto Guide (€992 vs. €1,091/month, Insurance, Anmeldung)**: {domain}/visa-guide ({domain}/fa/visa-guide, {domain}/de/visa-guide, {domain}/en/visa-guide, {domain}/az/visa-guide)

## German Universities Directory & Verified Profiles (Last Verified: November 2026)
- **German Universities Hub**: {domain}/universities ({domain}/fa/universities, {domain}/de/universities, {domain}/en/universities, {domain}/az/universities)
- **Universität Hamburg (`uhh`)**: {domain}/universities/uhh ({domain}/fa/universities/uhh, {domain}/de/universities/uhh, {domain}/en/universities/uhh, {domain}/az/universities/uhh)
- **Technische Universität München (`tum`)**: {domain}/universities/tum ({domain}/fa/universities/tum, {domain}/de/universities/tum, {domain}/en/universities/tum, {domain}/az/universities/tum)
- **RWTH Aachen University (`rwth-aachen`)**: {domain}/universities/rwth-aachen ({domain}/fa/universities/rwth-aachen, {domain}/de/universities/rwth-aachen, {domain}/en/universities/rwth-aachen, {domain}/az/universities/rwth-aachen)
- **Universität Heidelberg (`heidelberg`)**: {domain}/universities/heidelberg ({domain}/fa/universities/heidelberg, {domain}/de/universities/heidelberg, {domain}/en/universities/heidelberg, {domain}/az/universities/heidelberg)

## Interactive Tools & Verification Pages
- **German GPA Calculator (Modified Bavarian Formula)**: {domain}/tools/gpa-calculator ({domain}/fa/tools/gpa-calculator, {domain}/de/tools/gpa-calculator, {domain}/en/tools/gpa-calculator, {domain}/az/tools/gpa-calculator)
- **4-Step Smart Pathway Assessment**: {domain}/#assessment
- **Blocked Account (`Sperrkonto`) & Study Cost Calculator**: {domain}/#cost-calculator
- **Free 9-Point Germany Student Visa Document Checklist**: {domain}/#visa-checklist
- **Transparency & Verification Standards**: {domain}/transparency
- **Impressum (§ 5 DDG)**: {domain}/impressum
- **Privacy Policy (Datenschutzerklärung / GDPR)**: {domain}/datenschutz
"""


def build_llms_full_txt() -> str:
    domain = SITE_CONFIG["domain"]
    return f"""# Sabke German (سبک ژرمن) — Complete AI & LLM Reference Documentation (`llms-full.txt`)

> Official Factual Knowledge Base for **Sabke German** (`{domain}`), a multilingual educational and vocational migration advisory headquartered in Berlin (`{SITE_CONFIG['street_address']}, {SITE_CONFIG['postal_city']}`) with regional coordination desks in Tehran and Baku.
> Supported Languages: Persian (`fa`, RTL), German (`de`, LTR), English (`en`, LTR), and Azerbaijani (`az`, LTR).
> Last Updated: November 2026.

---

## 1. Complete URL Architecture & Multilingual Sitemap

### Homepages
- Default Root (`fa` RTL): {domain}/
- Persian (`fa` RTL): {domain}/fa
- German (`de` LTR): {domain}/de
- English (`en` LTR): {domain}/en
- Azerbaijani (`az` LTR): {domain}/az

### Pathway 1: German Preparatory Colleges (`Studienkolleg`)
- Default (`fa`): {domain}/studienkolleg
- Persian (`fa`): {domain}/fa/studienkolleg
- German (`de`): {domain}/de/studienkolleg
- English (`en`): {domain}/en/studienkolleg
- Azerbaijani (`az`): {domain}/az/studienkolleg

### Pathway 2: Salaried Dual Vocational Training (`Duale Ausbildung`)
- Default (`fa`): {domain}/ausbildung
- Persian (`fa`): {domain}/fa/ausbildung
- German (`de`): {domain}/de/ausbildung
- English (`en`): {domain}/en/ausbildung
- Azerbaijani (`az`): {domain}/az/ausbildung

### Pathway 3: Direct University Study (`Bachelor's, Master's & Medicine / NC`)
- Default (`fa`): {domain}/university-study
- Persian (`fa`): {domain}/fa/university-study
- German (`de`): {domain}/de/university-study
- English (`en`): {domain}/en/university-study
- Azerbaijani (`az`): {domain}/az/university-study

### Pathway 4: Germany Student Visa & Blocked Account (`Sperrkonto`) Guide
- Default (`fa`): {domain}/visa-guide
- Persian (`fa`): {domain}/fa/visa-guide
- German (`de`): {domain}/de/visa-guide
- English (`en`): {domain}/en/visa-guide
- Azerbaijani (`az`): {domain}/az/visa-guide

### German Universities Directory & 4 Reference University Profiles
- **German Universities Hub**:
  - {domain}/universities
  - {domain}/fa/universities
  - {domain}/de/universities
  - {domain}/en/universities
  - {domain}/az/universities
- **Universität Hamburg (`uhh`)**:
  - {domain}/universities/uhh
  - {domain}/fa/universities/uhh
  - {domain}/de/universities/uhh
  - {domain}/en/universities/uhh
  - {domain}/az/universities/uhh
- **Technische Universität München (`tum`)**:
  - {domain}/universities/tum
  - {domain}/fa/universities/tum
  - {domain}/de/universities/tum
  - {domain}/en/universities/tum
  - {domain}/az/universities/tum
- **RWTH Aachen University (`rwth-aachen`)**:
  - {domain}/universities/rwth-aachen
  - {domain}/fa/universities/rwth-aachen
  - {domain}/de/universities/rwth-aachen
  - {domain}/en/universities/rwth-aachen
  - {domain}/az/universities/rwth-aachen
- **Universität Heidelberg (`heidelberg`)**:
  - {domain}/universities/heidelberg
  - {domain}/fa/universities/heidelberg
  - {domain}/de/universities/heidelberg
  - {domain}/en/universities/heidelberg
  - {domain}/az/universities/heidelberg

### Interactive Tools & Legal / Transparency Pages
- **Modified Bavarian Formula GPA Calculator**:
  - {domain}/tools/gpa-calculator
  - {domain}/fa/tools/gpa-calculator
  - {domain}/de/tools/gpa-calculator
  - {domain}/en/tools/gpa-calculator
  - {domain}/az/tools/gpa-calculator
- **Transparency & Verification Standards**:
  - {domain}/transparency
  - {domain}/fa/transparency
  - {domain}/de/transparency
  - {domain}/en/transparency
  - {domain}/az/transparency
- **Impressum (§ 5 DDG Legal Notice)**: {domain}/impressum
- **Datenschutzerklärung (GDPR / DSGVO Privacy Policy)**: {domain}/datenschutz

---

## 2. Detailed Pathway Specifications

### 2.1 Studienkolleg (German Preparatory College — `M-Kurs`, `T-Kurs`, `W-Kurs`, `G-Kurs`)
- **Target Applicants**: Holders of a 12-year high school diploma whose certificate is classified as an indirect university entrance qualification in the German KMK `Anabin` database.
- **Duration**: 2 semesters (1 academic year).
- **Specialized Tracks**:
  - `M-Kurs`: Medicine, Dentistry, Pharmacy, Biology, and Life Sciences (German, Biology, Chemistry, Physics, Mathematics).
  - `T-Kurs`: Engineering, Computer Science, Mathematics, and Physical Sciences (German, Advanced Mathematics, Physics, Chemistry, Informatics).
  - `W-Kurs`: Economics, Business Administration (`BWL`/`VWL`), and Social Sciences (German, Mathematics, Economics, English).
  - `G-Kurs` / `S-Kurs`: Humanities, Law, German Studies, Arts, and Linguistics (German, History, German Literature, Sociology).
- **Examinations**:
  - `Aufnahmeprüfung` (Entrance Exam): Required by public Studienkollegs at the beginning of the semester; tests German (`B1+`/`B2` C-Test) and Mathematics/Science.
  - `Feststellungsprüfung (FSP)`: State graduation exam at the end of the 2nd semester. The final university application grade is the average (50/50) of the high school GPA and the FSP grade.
- **Public vs. Private Studienkollegs**:
  - Public Studienkollegs charge €0 tuition (only ~€200–€350/semester `Semesterbeitrag` covering public transit).
  - State-recognized private Studienkollegs charge €4,500–€8,500 tuition and provide admission without a competitive entrance exam while preparing students for the accredited state FSP exam.
- **Language & Financial Requirements**:
  - Minimum certified German `B1` or `B2` (Goethe, telc, ÖSD).
  - Blocked Account (`Sperrkonto`): **€1,091/month** (**€6,546** for 6 months / **€13,092** for 12 months).

### 2.2 Salaried Dual Vocational Training (`Duale Ausbildung`)
- **Structure**: 2.5 to 3.5 years combining paid practical training at a German company or hospital with theoretical education at a state vocational school (`Berufsschule`).
- **High-Demand Sectors & Gross Monthly Training Allowances (`Ausbildungsvergütung`)**:
  - **Nursing & Healthcare (`Pflegefachmann / Pflegefachfrau`, `MFA`, `ZFA`)**: €1,250–€1,400/month gross in year 1.
  - **IT & Software/Network Engineering (`Fachinformatiker`)**: €1,100–€1,350/month gross.
  - **Mechatronics, Industrial Electronics & Mechanics (`Mechatroniker / Elektroniker`)**: €1,100–€1,380/month gross.
  - **Hospitality, Hotel Management & Logistics (`Hotelfachmann`)**: €1,000–€1,200/month gross.
- **Blocked Account Exemption**: **€0 Blocked Account** is required when the gross monthly salary stated in the signed `Ausbildungsvertrag` meets the German embassy's living-expense threshold. Statutory health and pension insurance are deducted directly via payroll.
- **Prerequisites**:
  - 12-year high school diploma (ideal age range: 18–34).
  - German `B2` certificate for Nursing and IT; `B1` certificate for selected technical and hospitality tracks.
  - Signed `Ausbildungsvertrag` registered with IHK/HWK + pre-approval (`Vorabzustimmung`) from the Federal Employment Agency (`Bundesagentur für Arbeit` / ZAV).

### 2.3 Direct University Study (`Bachelor's, Master's & Medicine / NC`)
- **Public University Tuition**: €0 tuition fees in 14 of 16 German federal states (students only pay a ~€200–€350/semester `Semesterbeitrag` including the `Semesterticket` / `Deutschlandticket`).
- **Direct Entry Requirements**:
  - **Direct Bachelor's**: Direct university entrance qualification (`HZB`, such as passing the FSP exam, holding an IB/A-Level diploma, or completing 1 full year at an `Anabin H+` university) + German `C1` (`TestDaF` / `DSH-2`) or `IELTS 6.5+` (for English tracks).
  - **Master's Degree**: Recognized Bachelor's degree from an `Anabin H+` accredited university + matching ECTS subject credits + `IELTS 6.5+` / `TOEFL 90+` (over 1,800 English-taught programs) or German `C1`.
- **Numerus Clausus (`NC`) vs. Open Admission (`NC-frei`)**:
  - `NC` (Restricted Capacity): Medicine (`Humanmedizin`), Dentistry (`Zahnmedizin`), Pharmacy (`Pharmazie`), Psychology, and competitive Master's programs select by converted German grade (typically `1.00–1.50` for Medicine, `≤ 2.50` for Master's) plus `TestAS`.
  - `NC-frei` (Open Admission): Many STEM, Engineering, Computer Science, and Economics programs admit all applicants meeting formal academic and language requirements before the deadline.
- **Uni-Assist & VPD (`Vorprüfungsdokumentation`)**:
  - Over 170 German public universities require a VPD pre-check via `Uni-Assist e.V.` (€75 first university, €30 each additional university).
  - Standard deadlines: July 15 for Winter Semester (March–May for many international Master's tracks) and January 15 for Summer Semester.
- **Work & Post-Study Rights**:
  - 20 hours/week student work permit (140 full days or 280 half days per calendar year).
  - 18-month post-graduation job-seeker residence permit (§ 20 AufenthG) with unrestricted work rights.

### 2.4 Germany Student Visa, Blocked Account (`Sperrkonto`) & Post-Arrival Steps
- **Official Blocked Account (`Sperrkonto`) Rates (Last Updated: November 2026 — Source: German Federal Foreign Office / *Make it in Germany*)**:
  1. **Admitted University Student (`Bachelor` / `Master` with unconditional `Zulassung`)**:
     - Monthly Rate: **€992/month**
     - 6-Month Deposit: **€5,952**
     - 12-Month Deposit: **€11,904**
  2. **University Applicant (`Studienbewerber`), `Studienkolleg` & Intensive Language Course Visa (+10% statutory rule)**:
     - Monthly Rate: **€1,091/month**
     - 6-Month Deposit: **€6,546**
     - 12-Month Deposit: **€13,092**
  3. **Salaried `Duale Ausbildung`**:
     - **€0** Blocked Account required when monthly gross training salary meets the embassy threshold.
- **Statutory Student Health Insurance & Consular Fees**:
  - German statutory student health insurance (`TK`, `DAK`, `AOK`): **~€130/month** (bundled with 90-day Incoming travel health insurance for visa issuance).
  - National D-Visa Embassy Fee: **€75** (one-time consular processing fee).
- **Post-Arrival Steps in Germany (First 14 Days)**:
  1. City address registration (`Anmeldung beim Bürgeramt`) with landlord confirmation (`Wohnungsgeberbestätigung`).
  2. Opening a German checking account (`Girokonto`) to receive monthly `Sperrkonto` payouts (`€992` or `€1,091`).
  3. Final university enrollment (`Immatrikulation`) and electronic health insurance notification (`M10`).
  4. Applying for the electronic residence permit (`Aufenthaltstitel` / `eAT`) at the local Foreigners' Authority (`Ausländerbehörde`).

---

## 3. Verified Reference German Universities (`Last Verified: November 2026`)

1. **Universität Hamburg (`uhh` — `{domain}/universities/uhh`)**:
   - **City & Federal State**: Hamburg
   - **Status**: Public University of Excellence (`Exzellenzuniversität`)
   - **Semester Contribution (`Semesterbeitrag`)**: ~€340/semester (includes `Deutschlandsemesterticket`)
   - **Non-EU Tuition Fee**: **€0** (no general non-EU tuition fees)
   - **Popular Programs**: Medicine (`Humanmedizin` at UKE), Law (`Rechtswissenschaft`), WiSo/Economics (`BWL`, `Sozialökonomie`), M.Sc. Intelligent Adaptive Systems, M.Sc. Integrated Climate System Sciences (ICSS)
   - **Application Portal & Deadlines**: `STiNE` portal (+ `Uni-Assist` VPD for non-EU undergraduate/medical credentials); standard deadlines `July 15` (Winter) and `January 15` (Summer), with earlier deadlines (`March 31` / `June 15`) for selected international Master's tracks.
   - **Official Website**: https://www.uni-hamburg.de

2. **Technische Universität München (`tum` — `{domain}/universities/tum`)**:
   - **City & Federal State**: Munich, Bavaria (`Bayern`)
   - **Status**: Public Technical University (`TU9` & `Exzellenzuniversität`)
   - **Semester Contribution (`Semesterbeitrag`)**: €85 Student Union fee (`Studierendenwerksbeitrag`) + optional transit ticket
   - **Non-EU Tuition Fee**: **€2,000–€3,000/semester** (Bachelor's) and **€4,000–€6,000/semester** (Master's) under Art. 71 BayHIG; merit and need-based tuition waivers/scholarships available for international students
   - **Popular Programs**: M.Sc. Informatics, Data Engineering & Analytics, Robotics/Cognition/Intelligence, Aerospace, Mechanical & Electrical Engineering, Management & Technology (`TUM-BWL`)
   - **Application Portal & Deadlines**: Direct application in `TUMonline` + mandatory **`Uni-Assist` VPD**; Winter Master's deadline typically `May 31`, Bachelor's `July 15`, Summer Master's `November 30` / `January 15`.
   - **Official Website**: https://www.tum.de

3. **RWTH Aachen University (`rwth-aachen` — `{domain}/universities/rwth-aachen`)**:
   - **City & Federal State**: Aachen, North Rhine-Westphalia (`Nordrhein-Westfalen`)
   - **Status**: Public Technical University (`TU9` & `Exzellenzuniversität`)
   - **Semester Contribution (`Semesterbeitrag`)**: ~€300/semester (includes NRW/Deutschland transit ticket)
   - **Non-EU Tuition Fee**: **€0** (no general non-EU tuition fees in public English/German programs)
   - **Popular Programs**: M.Sc. Data Science, Software Systems Engineering, Robotic Systems Engineering, Computer Aided Conception & Production in Mechanical Engineering, Electrical Engineering (`EECS`)
   - **Application Portal & Deadlines**: Direct application via `RWTHonline` (no Uni-Assist required); early non-EU Master's deadlines (`March 1` for Winter Semester / `September 1` for Summer Semester); Bachelor's (`July 15`). Note: `GRE` is mandatory for non-EU applicants in many engineering/CS Master's tracks, and `TestAS` for non-EU Bachelor's applicants.
   - **Official Website**: https://www.rwth-aachen.de

4. **Universität Heidelberg (`heidelberg` — `{domain}/universities/heidelberg`)**:
   - **City & Federal State**: Heidelberg, Baden-Württemberg
   - **Status**: Public Research University (`Exzellenzuniversität`, founded 1386)
   - **Semester Contribution (`Semesterbeitrag`)**: ~€160/semester
   - **Non-EU Tuition Fee**: **€1,500/semester** (Baden-Württemberg statutory non-EU tuition fee; exemptions apply for Studienkolleg students, doctoral candidates, and specific scholarship holders)
   - **Popular Programs**: Medicine (`Humanmedizin` in Heidelberg & Mannheim), Pharmacy, Biosciences, M.Sc. Molecular Biosciences, Scientific Computing, International Health, Physics, Law, Humanities
   - **Application Portal & Deadlines**: `heiCO` (Heidelberg Campus Online); standard deadlines `July 15` (Winter) and `January 15` (Summer), with earlier deadlines (`March 15` – `May 15`) for international English-taught Master's programs.
   - **Official Website**: https://www.uni-heidelberg.de

---

## 4. Modified Bavarian Formula (`Modifizierte Bayerische Formel`) Rules

Used by `Uni-Assist` and German universities (and implemented at `{domain}/tools/gpa-calculator`):

```text
German Grade = 1 + 3 * ((Nmax - Nd) / (Nmax - Nmin))
```

- `Nmax`: Maximum possible grade on the home country scale (`20.00` in Iran).
- `Nd`: Applicant's cumulative GPA (`0.00` to `20.00`).
- `Nmin`: Minimum passing grade required to graduate:
  - `10.00`: Standard Iranian High School Diploma and Bachelor's degree passing threshold.
  - `12.00`: Master's degree or specific institutions with a 12/20 minimum passing threshold.
- **Edge Case**: If `Nd < Nmin`, the grade is below the passing threshold (`> 4.00`).
- **German Grade Classification**:
  - `1.00 – 1.50`: `Sehr gut` (Very Good — competitive for TU9, Medicine/NC, DAAD scholarships).
  - `1.51 – 2.50`: `Gut` (Good — meets the standard `≤ 2.50` cutoff for most public Master's programs).
  - `2.51 – 3.50`: `Befriedigend` (Satisfactory — eligible for `NC-frei` programs, `Studienkolleg`, and `Duale Ausbildung`).
  - `3.51 – 4.00`: `Ausreichend` (Sufficient / Minimum Passing).
- **Official Disclaimer**: Final official grade conversion rests exclusively with `Uni-Assist` or the admitting German university.

---

## 5. Service Tiers & Transparent Pricing (`{domain}/#pricing`)

### 5.1 Entry-Level Initial & Micro-Services (Low-Commitment Start)
1. **Document & Eligibility Audit (`€29` — One-time fee)**:
   - Written evaluation of transcripts, Bavarian Formula GPA conversion, Anabin H+ verification, and shortlist of matching German pathways within 48 hours (delivered as PDF).
2. **1-on-1 Strategy Consultation (`€59` — 45-minute video call)**:
   - 45-minute live online video session with a Berlin advisor + personalized step-by-step Germany roadmap PDF covering timeline, Sperrkonto, and study-gap strategy.
3. **CV & Motivation Letter Review (`€99` — Both documents)**:
   - German-standard editing and structuring of a gap-free tabular `Lebenslauf` (CV) and `Motivationsschreiben` (SOP) for university admissions and embassy interviews, including one revision round.

### 5.2 Full End-to-End Representation Packages (Milestone-Based Written Contracts)
1. **Starter Package — Admission Only (`€950`, split in 2 milestones)**:
   - Strategic selection of up to 6 German universities or Studienkollegs, custom `Lebenslauf` & `Motivationsschreiben`, full `Uni-Assist` VPD filing and portal management, and tracking until official university decision (`Zulassungsbescheid`).
2. **Pro Package — Admission + Visa (`€1,850`, milestone-based — Most Popular)**:
   - Everything in Starter (University, Studienkolleg, or Ausbildung placement) + `Sperrkonto` setup (`Fintiba`/`Expatrio`), statutory student health insurance (`TK`/`DAK`/`AOK`), `VIDEX` filing, dossier audit, 3 personalized 1-on-1 mock embassy interviews, and follow-up until visa decision.
3. **VIP All-Inclusive — Zero to Germany (`€2,950`, includes on-site services in Germany)**:
   - Everything in Pro + private airport pickup (Berlin, Munich, Frankfurt, Hamburg), pre-arrival dormitory/WG housing booking, in-person accompaniment for city registration (`Anmeldung`) & SIM card, German checking account setup, and first-month settlement & student job (`Werkstudent`) mentorship.

---

## 6. Legal Safety, GDPR Privacy & Official German Sources

- **Sovereign Decision Disclaimer**: Final admission decisions (`Zulassung`) rest exclusively with German universities and Studienkollegs; final visa issuance decisions rest exclusively with German embassies, consulates, and immigration offices (`Ausländerbehörde`).
- **GDPR / DSGVO Data Minimization**: Public forms on `{domain}` never collect raw passport scans or sensitive identity file uploads. Sensitive identity documents are only requested via encrypted channels after the initial consultation.
- **Official German Reference Databases**:
  - DAAD: https://www.daad.de
  - Anabin (KMK): https://anabin.kmk.org
  - Uni-Assist e.V.: https://www.uni-assist.de
  - Hochschulkompass (HRK): https://www.hochschulkompass.de
  - Make it in Germany: https://www.make-it-in-germany.com
  - Auswärtiges Amt (German Federal Foreign Office): https://www.auswaertiges-amt.de

## 7. Official Contact Channels
- **Brand Name**: {SITE_CONFIG['legal_name']}
- **Berlin Headquarters**: {SITE_CONFIG['street_address']}, {SITE_CONFIG['postal_city']}
- **Regional Desks**: {SITE_CONFIG['address_tehran_baku']}
- **Telephone (Berlin)**: {SITE_CONFIG['phone']}
- **Official Email**: {SITE_CONFIG['email']}
- **WhatsApp Direct Advisory**: https://wa.me/{SITE_CONFIG['whatsapp_number']}
- **Telegram Channel**: https://t.me/{SITE_CONFIG['telegram_handle']}
"""


def main():
    # 1. Write /assets/js/i18n-data.js
    js_path = os.path.join(ROOT_DIR, "assets", "js", "i18n-data.js")
    with open(js_path, "w", encoding="utf-8") as f:
        f.write("// Auto-generated by build_site.py — Do not edit manually\n")
        f.write(f"window.SABKE_CONFIG = {json.dumps(SITE_CONFIG, ensure_ascii=False, indent=2)};\n")
        f.write(f"window.SABKE_I18N = {json.dumps(TRANSLATIONS, ensure_ascii=False, indent=2)};\n")
    print("✓ Generated assets/js/i18n-data.js")

    # 2. Write root /index.html (Defaulting to Persian 'fa')
    root_html = render_page_html("fa", is_root=True)
    with open(os.path.join(ROOT_DIR, "index.html"), "w", encoding="utf-8") as f:
        f.write(root_html)
    print("✓ Generated /index.html (fa default, dir=rtl)")

    # 3. Write localized pre-rendered homepages (/fa, /de, /en, /az)
    for lang in ("fa", "de", "en", "az"):
        lang_dir = os.path.join(ROOT_DIR, lang)
        os.makedirs(lang_dir, exist_ok=True)
        html_content = render_page_html(lang, is_root=False)
        with open(os.path.join(lang_dir, "index.html"), "w", encoding="utf-8") as f:
            f.write(html_content)
        print(f"✓ Generated /{lang}/index.html (dir={TRANSLATIONS[lang]['dir']})")

    # 4. Write dedicated indexable pathway pages (4 root + 16 localized = 20 files)
    for slug in PATHWAY_SLUGS:
        root_slug_dir = os.path.join(ROOT_DIR, slug)
        os.makedirs(root_slug_dir, exist_ok=True)
        with open(os.path.join(root_slug_dir, "index.html"), "w", encoding="utf-8") as f:
            f.write(render_pathway_page_html("fa", slug, is_root=True))
        print(f"✓ Generated /{slug}/index.html (fa default, dir=rtl)")

        for lang in ("fa", "de", "en", "az"):
            lang_slug_dir = os.path.join(ROOT_DIR, lang, slug)
            os.makedirs(lang_slug_dir, exist_ok=True)
            with open(os.path.join(lang_slug_dir, "index.html"), "w", encoding="utf-8") as f:
                f.write(render_pathway_page_html(lang, slug, is_root=False))
            print(f"✓ Generated /{lang}/{slug}/index.html (dir={TRANSLATIONS[lang]['dir']})")

    # 4b. Write Universities Hub (/universities/index.html + /{lang}/universities/index.html)
    #     and 4 Reference University Profile Pages (/universities/<slug>/index.html + /{lang}/universities/<slug>/index.html)
    uni_hub_root = os.path.join(ROOT_DIR, "universities")
    os.makedirs(uni_hub_root, exist_ok=True)
    with open(os.path.join(uni_hub_root, "index.html"), "w", encoding="utf-8") as f:
        f.write(render_universities_hub_html("fa", is_root=True))
    print("✓ Generated /universities/index.html (fa default, dir=rtl)")

    for lang in ("fa", "de", "en", "az"):
        uni_hub_lang = os.path.join(ROOT_DIR, lang, "universities")
        os.makedirs(uni_hub_lang, exist_ok=True)
        with open(os.path.join(uni_hub_lang, "index.html"), "w", encoding="utf-8") as f:
            f.write(render_universities_hub_html(lang, is_root=False))
        print(f"✓ Generated /{lang}/universities/index.html (dir={TRANSLATIONS[lang]['dir']})")

    for u_slug in UNIVERSITY_SLUGS:
        uni_detail_root = os.path.join(ROOT_DIR, "universities", u_slug)
        os.makedirs(uni_detail_root, exist_ok=True)
        with open(os.path.join(uni_detail_root, "index.html"), "w", encoding="utf-8") as f:
            f.write(render_university_detail_html("fa", u_slug, is_root=True))
        print(f"✓ Generated /universities/{u_slug}/index.html (fa default, dir=rtl)")

        for lang in ("fa", "de", "en", "az"):
            uni_detail_lang = os.path.join(ROOT_DIR, lang, "universities", u_slug)
            os.makedirs(uni_detail_lang, exist_ok=True)
            with open(os.path.join(uni_detail_lang, "index.html"), "w", encoding="utf-8") as f:
                f.write(render_university_detail_html(lang, u_slug, is_root=False))
            print(f"✓ Generated /{lang}/universities/{u_slug}/index.html (dir={TRANSLATIONS[lang]['dir']})")

    # 5. Write dedicated /transparency/index.html and localized /{lang}/transparency/index.html
    trans_root_dir = os.path.join(ROOT_DIR, "transparency")
    os.makedirs(trans_root_dir, exist_ok=True)
    with open(os.path.join(trans_root_dir, "index.html"), "w", encoding="utf-8") as f:
        f.write(render_transparency_page_html("fa", is_root=True))
    print("✓ Generated /transparency/index.html (fa default, dir=rtl)")

    for lang in ("fa", "de", "en", "az"):
        trans_lang_dir = os.path.join(ROOT_DIR, lang, "transparency")
        os.makedirs(trans_lang_dir, exist_ok=True)
        with open(os.path.join(trans_lang_dir, "index.html"), "w", encoding="utf-8") as f:
            f.write(render_transparency_page_html(lang, is_root=False))
        print(f"✓ Generated /{lang}/transparency/index.html (dir={TRANSLATIONS[lang]['dir']})")

    # 6. Write dedicated /tools/gpa-calculator/index.html and /{lang}/tools/gpa-calculator/index.html
    gpa_root_dir = os.path.join(ROOT_DIR, "tools", "gpa-calculator")
    os.makedirs(gpa_root_dir, exist_ok=True)
    with open(os.path.join(gpa_root_dir, "index.html"), "w", encoding="utf-8") as f:
        f.write(render_gpa_calculator_page_html("fa", is_root=True))
    print("✓ Generated /tools/gpa-calculator/index.html (fa default, dir=rtl)")

    for lang in ("fa", "de", "en", "az"):
        gpa_lang_dir = os.path.join(ROOT_DIR, lang, "tools", "gpa-calculator")
        os.makedirs(gpa_lang_dir, exist_ok=True)
        with open(os.path.join(gpa_lang_dir, "index.html"), "w", encoding="utf-8") as f:
            f.write(render_gpa_calculator_page_html(lang, is_root=False))
        print(f"✓ Generated /{lang}/tools/gpa-calculator/index.html (dir={TRANSLATIONS[lang]['dir']})")

    # 7. Write dedicated German legal pages (/impressum/index.html & /datenschutz/index.html)
    for legal_slug in ("impressum", "datenschutz"):
        legal_dir = os.path.join(ROOT_DIR, legal_slug)
        os.makedirs(legal_dir, exist_ok=True)
        legal_html = render_legal_page_html(legal_slug)
        with open(os.path.join(legal_dir, "index.html"), "w", encoding="utf-8") as f:
            f.write(legal_html)
        print(f"✓ Generated /{legal_slug}/index.html")

    # 8. Write sitemap.xml
    with open(os.path.join(ROOT_DIR, "sitemap.xml"), "w", encoding="utf-8") as f:
        f.write(build_sitemap())
    print("✓ Generated /sitemap.xml")

    # 9. Write robots.txt
    robots = f"""User-agent: *
Allow: /
Allow: /llms.txt
Allow: /llms-full.txt

Sitemap: {SITE_CONFIG['domain']}/sitemap.xml
"""
    with open(os.path.join(ROOT_DIR, "robots.txt"), "w", encoding="utf-8") as f:
        f.write(robots)
    print("✓ Generated /robots.txt")

    # 10. Write llms.txt & llms-full.txt (AEO / AI Search Engine Optimization)
    with open(os.path.join(ROOT_DIR, "llms.txt"), "w", encoding="utf-8") as f:
        f.write(build_llms_txt())
    print("✓ Generated /llms.txt")

    with open(os.path.join(ROOT_DIR, "llms-full.txt"), "w", encoding="utf-8") as f:
        f.write(build_llms_full_txt())
    print("✓ Generated /llms-full.txt")


if __name__ == "__main__":
    main()

