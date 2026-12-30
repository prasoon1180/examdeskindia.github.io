#!/usr/bin/env python3
"""
ExamDesk India — AdSense-Ready Multi-Page Portal Builder & Live Server
======================================================================
Converts the single-page portal inside C:\Github\ExamHub India\ExamHub into a
crawlable, Google AdSense-ready multi-page website (41 content pages + 404.html):

  Root header pages:   index.html, updates.html, exams.html, eligibility.html,
                       compare.html, checklist.html, cutoffs.html
  Trust & policy:      about.html, contact.html, privacy.html,
                       editorial-policy.html, disclaimer.html
  Board guide hubs:    boards/rrb.html, boards/india-post.html, boards/ssc.html,
                       boards/ibps.html, boards/sbi.html
  Individual guides:   exams/<exam-id>.html (all 24 exams, pre-rendered HTML)
  Shared assets:       assets/styles.css, assets/portal.js
  SEO & AdSense files: ads.txt, sitemap.xml, robots.txt, .gitignore, 404.html

Requires Python 3.8+ standard library ONLY (no pip install needed).

Windows Usage:
  py build_multipage.py               -> Build all pages in C:\Github\ExamHub India\ExamHub
  py build_multipage.py --serve       -> Build, watch portal_data.json/CSV & serve at :8000
  py build_multipage.py --export-csv  -> Export portal_data.json -> exams_master.csv
  py build_multipage.py --import-csv  -> Import exams_master.csv -> JSON & rebuild all pages
  py build_multipage.py --port 8080   -> Custom local server port
  py build_multipage.py --dir "PATH"  -> Target another directory
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import html as html_mod
import http.server
import json
import os
import re
import shutil
import threading
import webbrowser
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

DEFAULT_TARGET_DIR = Path(r"C:\Github\ExamHub India\ExamHub")
QUAL_LABELS = {
    "10": "10th Pass (Matric / SSLC)",
    "12": "12th Pass (Higher Secondary)",
    "iti": "ITI / Diploma / 12th Tech",
    "grad": "Bachelor's Degree (Graduate)",
    "spec": "Engineering / Specialist Degree",
}
QUAL_SHORT = {
    "10": "10th Pass",
    "12": "12th Pass",
    "iti": "ITI / Diploma",
    "grad": "Graduate",
    "spec": "Specialist / Engg",
}
QUAL_TO_QKEY = {"10": "q10", "12": "q12", "iti": "qIti", "grad": "qGrad", "spec": "qSpec"}
FREQ_LABELS = {"freqAnnual": "Annual", "freqCycle": "Cycle-based", "freqNotif": "Notification-based"}

BOARD_META = {
    "RRB": {
        "slug": "rrb",
        "full": "Railway Recruitment Boards (RRB)",
        "badge_cls": "bg-indigo-50 text-indigo-800 border-indigo-200",
        "summary": "Railway Recruitment Boards conduct national computer-based recruitment for Indian Railways across technical, non-technical, Level-1, engineering, and Railway Protection Force cadres.",
        "cycle_note": "Most RRB recruitments are announced as Centralized Employment Notices (CEN) through the unified portal rrbapply.gov.in, covering 21 regional RRBs under a single login.",
        "prep_focus": "Prioritize speed and accuracy in Mathematics, General Science (NCERT Class 9–10 level for Group D/ALP/Technician), Reasoning, and static General Awareness with negative marking usually around 1/3 mark.",
        "typical_fee": "UR/OBC ₹500 (often ₹400 refunded after CBT appearance); SC/ST/Ex-SM/Female ₹250 (commonly refunded). Verify on the active CEN.",
    },
    "India Post": {
        "slug": "india-post",
        "full": "India Post (Department of Posts)",
        "badge_cls": "bg-rose-50 text-rose-800 border-rose-200",
        "summary": "India Post recruits Branch Postmasters, Assistant Branch Postmasters, Dak Sevaks, Postmen, Mail Guards, and Multi-Tasking Staff across postal circles nationwide.",
        "cycle_note": "GDS engagements are generally merit-based using Class 10 board marks without a written exam, whereas Postman, Mail Guard, and MTS cadres are largely filled via circle-wise notices and departmental LDCE promotions.",
        "prep_focus": "For GDS, focus on accurate marks entry and local language eligibility. For Postman/MTS, prepare Post Office Guide Part I, Postal Manual basics, arithmetic, and local language tests.",
        "typical_fee": "UR/OBC Male ~₹100 for GDS; SC/ST/Female/PwBD often exempted. Departmental/circle exams vary by notice.",
    },
    "SSC": {
        "slug": "ssc",
        "full": "Staff Selection Commission (SSC)",
        "badge_cls": "bg-blue-50 text-blue-800 border-blue-200",
        "summary": "The Staff Selection Commission conducts national Group B (Non-Gazetted) and Group C exams for ministries, departments, CAPFs, CPWD, income tax, and central government offices across India.",
        "cycle_note": "SSC publishes an annual examination calendar on ssc.gov.in covering CGL, CHSL, MTS, GD Constable, CPO, JE, and Stenographer—revised schedules are posted under Latest News.",
        "prep_focus": "Balance Quantitative Aptitude, English Comprehension, General Intelligence & Reasoning, and General Awareness. Typing/DEST or shorthand skills are critical in CGL, CHSL, and Stenographer.",
        "typical_fee": "UR/OBC Male ₹100; Women, SC, ST, PwBD, and Ex-Servicemen generally exempted. Verify each notice.",
    },
    "IBPS": {
        "slug": "ibps",
        "full": "Institute of Banking Personnel Selection (IBPS)",
        "badge_cls": "bg-emerald-50 text-emerald-800 border-emerald-200",
        "summary": "IBPS conducts Common Recruitment Processes (CRP) for Probationary Officers, Clerical / Customer Service Associates, Specialist Officers, and Regional Rural Banks (Grameen Banks).",
        "cycle_note": "IBPS usually releases an annual tentative calendar in early year listing Prelims and Mains exam windows for CRP PO, Clerk, SO, and RRB cycles on ibps.in.",
        "prep_focus": "Master timed sectional tests: Data Interpretation, Seating Arrangement & Puzzles, Reading Comprehension, and recent Banking & Financial Awareness (last 6 months). Check local language requirements for Clerk/RRB.",
        "typical_fee": "General/OBC/EWS typically ₹850; SC/ST/PwBD typically ₹175. Verify each CRP notification.",
    },
    "SBI": {
        "slug": "sbi",
        "full": "State Bank of India (SBI)",
        "badge_cls": "bg-sky-50 text-sky-800 border-sky-200",
        "summary": "State Bank of India recruits independently through its Central Recruitment & Promotion Department (CRPD) for Probationary Officers, Junior Associates (Clerk), Specialist Cadre Officers, and Circle Based Officers.",
        "cycle_note": "SBI recruitment notifications are released directly on sbi.co.in/careers throughout the year, with rolling specialist officer postings alongside annual PO and Clerk drives.",
        "prep_focus": "SBI Prelims typically have no sectional cutoffs in PO/Clerk, rewarding overall speed and accuracy. Prepare high-difficulty puzzles, modern banking awareness, descriptive writing (PO/CBO), and local language proficiency.",
        "typical_fee": "UR/OBC/EWS typically ₹750; SC/ST/PwBD commonly exempted. Verify each CRPD advertisement.",
    },
}

STATUS_BADGE = {
    "Open": "bg-emerald-100 text-emerald-800 border-emerald-300",
    "Ongoing": "bg-amber-100 text-amber-800 border-amber-300",
    "Upcoming": "bg-sky-100 text-sky-800 border-sky-300",
    "Result Out": "bg-purple-100 text-purple-800 border-purple-300",
    "Awaited": "bg-slate-100 text-slate-700 border-slate-300",
    "Completed": "bg-slate-100 text-slate-600 border-slate-200",
    "Closed": "bg-rose-50 text-rose-700 border-rose-200",
}

CSV_FIELDS = [
    "id", "board", "acronym", "name", "qual", "minAge", "maxAge", "relax",
    "pay", "payLabel", "freqKey", "fee", "stages", "status", "vacancies",
    "appStart", "appEnd", "examDate", "cycle", "pop", "url", "notificationUrl",
    "lastUpdated", "syllabus", "pattern", "overview", "notes",
]

GITIGNORE_ENTRIES = [
    ".portal_backups/",
    "monitor_state.json",
    "official_check_report.json",
    "server link.txt",
    "__pycache__/",
    "*.tmp",
    "*.bak",
]

LOGO_SVG = """<svg class="w-9 h-9 shrink-0" viewBox="0 0 40 40" fill="none" xmlns="http://www.w3.org/2000/svg" aria-hidden="true">
  <path d="M20 2L5 8V19.5C5 28.8 11.4 36.2 20 38.5C28.6 36.2 35 28.8 35 19.5V8L20 2Z" fill="#0F2942"/>
  <path d="M20 5.5L8.5 10.2V19.2C8.5 26.6 13.4 32.8 20 34.8C26.6 32.8 31.5 26.6 31.5 19.2V10.2L20 5.5Z" fill="#1B3D5E"/>
  <rect x="13" y="13" width="14" height="12" rx="2" fill="#FFFFFF"/>
  <path d="M16 19L18.8 21.8L24.5 16" stroke="#059669" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"/>
  <rect x="15" y="27.5" width="10" height="2.2" rx="1.1" fill="#D97706"/>
</svg>"""

STYLES_CSS = r""":root {
  --font-active: 'Inter', 'Plus Jakarta Sans', system-ui, -apple-system, sans-serif;
}
html { scroll-behavior: smooth; }
body {
  font-family: var(--font-active);
  background-color: #F4F7FA;
  color: #334155;
  top: 0 !important;
  overflow-x: hidden;
}
.font-display { font-family: 'Plus Jakarta Sans', var(--font-active); }

html[lang="hi"] { --font-active: 'Noto Sans Devanagari', 'Inter', sans-serif; }
html[lang="bn"] { --font-active: 'Noto Sans Bengali', 'Inter', sans-serif; }
html[lang="te"] { --font-active: 'Noto Sans Telugu', 'Inter', sans-serif; }
html[lang="ta"] { --font-active: 'Noto Sans Tamil', 'Inter', sans-serif; }
html[lang="gu"] { --font-active: 'Noto Sans Gujarati', 'Inter', sans-serif; }
html[lang="ml"] { --font-active: 'Noto Sans Malayalam', 'Inter', sans-serif; }

.hero-bg {
  background-color: #0F2942;
  background-image:
    radial-gradient(circle at 18% 20%, rgba(217, 119, 6, 0.22) 0%, transparent 45%),
    radial-gradient(circle at 82% 80%, rgba(5, 150, 105, 0.20) 0%, transparent 48%),
    linear-gradient(to right, rgba(255,255,255,0.04) 1px, transparent 1px),
    linear-gradient(to bottom, rgba(255,255,255,0.04) 1px, transparent 1px);
  background-size: 100% 100%, 100% 100%, 34px 34px, 34px 34px;
}

.ad-zone {
  background: #E9EFF5;
  border: 1px solid #CBD5E1;
  border-radius: 0.75rem;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  text-align: center;
  transition: all 0.2s ease;
}
.ad-zone .ad-blueprint { display: none; }
.ad-zone:has(ins.adsbygoogle[data-ad-status="unfilled"]) .ad-live-wrap { display: none; }
body.show-ad-zones .ad-zone {
  border: 2px dashed #D97706;
  background: repeating-linear-gradient(45deg, #FFFBEB, #FFFBEB 10px, #FEF3C7 10px, #FEF3C7 20px);
}
body.show-ad-zones .ad-zone .ad-blueprint { display: flex; }
body.show-ad-zones .ad-zone .ad-quiet { display: none; }
body.show-ad-zones .ad-zone .ad-live-wrap { display: none; }

.goog-te-banner-frame.skiptranslate,
iframe.goog-te-banner-frame,
.goog-te-gadget-simple { display: none !important; }
body > .skiptranslate { display: none !important; }

.sticky-col { position: sticky; left: 0; z-index: 10; background: #FFFFFF; }
thead .sticky-col { background: #F1F5F9; z-index: 20; }

.no-scrollbar::-webkit-scrollbar { display: none; }
.no-scrollbar { -ms-overflow-style: none; scrollbar-width: none; }
.thin-scroll::-webkit-scrollbar { height: 6px; width: 6px; }
.thin-scroll::-webkit-scrollbar-thumb { background: #CBD5E1; border-radius: 999px; }

.prose-block p { line-height: 1.72; color: #334155; margin-bottom: 0.85rem; }
.prose-block h2 { font-family: 'Plus Jakarta Sans', var(--font-active); color: #0F2942; font-weight: 800; font-size: 1.35rem; margin-top: 1.5rem; margin-bottom: 0.6rem; }
.prose-block h3 { font-family: 'Plus Jakarta Sans', var(--font-active); color: #0F2942; font-weight: 700; font-size: 1.05rem; margin-top: 1.1rem; margin-bottom: 0.4rem; }
.prose-block ul { list-style: disc; padding-left: 1.3rem; margin-bottom: 0.9rem; }
.prose-block ol { list-style: decimal; padding-left: 1.3rem; margin-bottom: 0.9rem; }
.prose-block li { margin-bottom: 0.35rem; line-height: 1.65; }

@keyframes toastIn {
  from { opacity: 0; transform: translate(-50%, 14px); }
  to { opacity: 1; transform: translate(-50%, 0); }
}
.toast-anim { animation: toastIn 0.22s ease-out forwards; }

@media (max-width: 1023px) { body { padding-bottom: 68px; } }
@media print {
  header, footer, nav, .ad-zone, #langBanner, .no-print { display: none !important; }
  body { background: #fff !important; padding: 0 !important; }
}
"""


PORTAL_JS = r'''(function () {
  'use strict';

const LANG_NAMES = {
        en: 'English',
        hi: 'हिन्दी (Hindi)',
        bn: 'বাংলা (Bengali)',
        te: 'తెలుగు (Telugu)',
        ta: 'தமிழ் (Tamil)',
        gu: 'ગુજરાતી (Gujarati)',
        ml: 'മലയാളം (Malayalam - Kerala)'
      };

      const I18N = {
        en: {
          brandTag: 'Structured Govt Exam Portal',
          navHome: 'Home', navUpdates: 'Updates', navExams: 'Exams', navEligibility: 'Eligibility', navCompare: 'Compare', navChecklist: 'Checklist', navCutoffs: 'Cutoffs',
          adZonesLabel: 'Ad Zones', adLabel: 'Advertisement',
          heroBadgePrefix: 'Official-Pattern Structured Guide',
          heroTitle: 'Every Major RRB, India Post, SSC, IBPS & SBI Exam — All in One Place',
          heroSub: 'Check your eligibility instantly, compare up to 4 exams side by side, explore syllabus & historical cutoffs, and prepare your documents in 7 Indian languages.',
          searchPh: 'Search exam, board, or qualification (e.g. NTPC, GDS, 10th, CGL)...',
          searchBtn: 'Search', noResults: 'No matching exams found.',
          statExams: 'Structured Exams', statBoards: 'Major Boards', statLangs: 'Indian Languages', statUpdated: 'Last Updated',
          updTitle: 'Latest Updates & Exam Alerts', updSub: 'Dynamic notices, deadlines, and exam schedules synced from portal_data.json.',
          updAll: 'All', updEmpty: 'No updates match this status filter.',
          lblStatus: 'Status', lblVacancies: 'Vacancies', lblAppWindow: 'Application Window', lblExamDate: 'Exam Date', lblLastUpdated: 'Last Updated', lblDeadline: 'Deadline',
          dirTitle: 'Structured Exam Directory', dirSub: 'Filter by conducting board, education level, or sort by popularity & pay scale.',
          showingLabel: 'Showing', qualFilterLabel: 'Qualification:', allOpt: 'All', allExams: 'All Exams',
          q10: '10th Pass', q12: '12th Pass', qIti: 'ITI / Diploma', qGrad: 'Graduate', qSpec: 'Engineering / Specialist',
          sortLabel: 'Sort:', sortPopular: 'Popular', sortPay: 'Pay Scale (High → Low)', sortQual: 'Qualification (Low → High)', resetBtn: 'Reset',
          lblQual: 'Qualification', lblAge: 'Age Limit', lblPay: 'Pay Scale', lblFreq: 'Frequency', lblMode: 'Selection Mode', lblFee: 'App Fee', lblCycle: 'Next Cycle',
          officialSite: 'Official Site', viewDetails: 'View Details', compare: 'Compare', added: 'Added',
          freqAnnual: 'Annual', freqCycle: 'Cycle-based', freqNotif: 'Notification-based',
          eligTag: 'Interactive Screening Tool', eligTitle: 'Instant Exam Eligibility Checker',
          eligSub: 'Enter your education, age, category, and preferred sector to instantly see which exams you qualify for with age-relaxation breakdown.',
          eligQualLbl: 'Education Qualification', eligAgeLbl: 'Your Age (Years)', eligCatLbl: 'Reservation Category', eligSectorLbl: 'Preferred Sector',
          secAll: 'All Sectors', secRrb: 'Railways (RRB)', secPost: 'Postal (India Post)', secSsc: 'SSC (Central Govt)', secBank: 'Banking (IBPS & SBI)',
          eligBtn: 'Check Eligibility', eligNote: '* Indicative age relaxation shown (OBC +3, SC/ST +5, PwBD +10 yrs). Verify latest details on the official recruitment notification.',
          eligMatched: 'Eligible Exams Found', eligNone: 'No exams matched your inputs. Try adjusting age or qualification.',
          cmpTitle: 'Side-by-Side Comparison Matrix', cmpSub: 'Compare up to 4 exams simultaneously across qualification, age, pay scale, fee, stages & official portal.',
          cmpSlotPh: '— Select Exam —', cmpParam: 'Parameter', printBtn: 'Print', clearBtn: 'Clear All',
          cmpRows: ['Board', 'Status', 'Qualification', 'Age Limit (UR)', 'Relaxation', 'Pay Scale', 'Exam Stages', 'Application Fee', 'Exam Date / Cycle', 'Official Website'],
          tabOverview: 'Overview', tabEligibility: 'Eligibility', tabPattern: 'Exam Pattern', tabSyllabus: 'Syllabus', tabSalary: 'Salary & Perks', tabDates: 'Important Dates', tabApply: 'How to Apply',
          verifyNote: 'Verify latest details on the official recruitment notification.',
          chkTitle: 'Document Readiness Checklist', chkSub: 'Auto-saved locally so you never miss a document on form day.',
          chkGroups: [
            { name: 'Identity & Photos', items: ['Passport-size photo (light background)', 'Clear black-ink signature scan', 'Aadhaar / PAN / Voter ID', 'Left thumb impression scan (Banking)'] },
            { name: 'Educational Certificates', items: ['10th Matric certificate (DOB proof)', '12th / ITI / Diploma marksheets', 'Graduation degree / provisional'] },
            { name: 'Category & Reservation', items: ['Valid Caste / EWS certificate (FY)', 'PwBD / Ex-Serviceman certificate (if applicable)', 'Domicile certificate (state-quota posts)'] },
            { name: 'Technical & Digital', items: ['Handwritten declaration scan (IBPS/SBI)', 'Active email & mobile for OTP', 'Valid driving license (if post requires)'] }
          ],
          cutTitle: 'Historical Cutoff Visualizer', cutSub: 'Compare indicative category-wise normalized cutoff score ranges.',
          cutSelectLbl: 'Select Exam', cutDisclaimer: '* Indicative historical estimates only. Verify latest details on the official recruitment notification.',
          faqTitle: 'Frequently Asked Questions', faqSub: 'Clear answers on eligibility, age relaxation, comparison, and document prep.',
          faqs: [
            { q: 'Which government exams can I apply for after 10th or 12th pass?', a: 'After 10th pass: RRB Group D, India Post GDS, India Post MTS, SSC MTS & Havaldar, SSC GD Constable. After 12th pass: RRB NTPC UG, RRB Technician, SSC CHSL, SSC Stenographer, India Post Postman.' },
            { q: 'How does age relaxation work for OBC, SC, ST & PwBD categories?', a: 'Typically OBC (NCL) receives +3 years, SC/ST receives +5 years, and PwBD receives +10 years over the General upper age limit. Always verify official notification cutoffs.' },
            { q: 'Is the Eligibility Checker and Comparison Matrix free?', a: 'Yes, every tool on ExamDesk India is 100% free with no login or registration required.' },
            { q: 'How many exams can I compare side by side?', a: 'You can compare up to 4 exams simultaneously across qualification, age, pay scale, fee, stages, and official links.' },
            { q: 'What documents are most important to avoid form rejection?', a: 'Keep a recent light-background photo, clear signature (not all caps), 10th DOB certificate, valid FY OBC-NCL/EWS certificate, and exact matching ID ready.' },
            { q: 'Are dates, fees, and cutoffs guaranteed final?', a: 'No. Values shown are representative/indicative patterns for planning. Always verify final dates and rules on the official board portal.' }
          ],
          ftBoards: 'Exam Boards', ftTools: 'Portal Tools', ftLangs: 'Regional Editions', ftPolicies: 'Information & Policies',
          polAbout: 'About', polContact: 'Contact', polPrivacy: 'Privacy Policy', polEditorial: 'Editorial Policy', polDisclaimer: 'Disclaimer',
          footerDisclaimer: 'Disclaimer: ExamDesk India is an independent educational guide. Dates, fees, vacancies, and cutoffs are indicative. Always verify latest details on the official recruitment notification before applying.',
          footerCopy: '© 2026 ExamDesk India. All rights reserved.',
          toastLang: 'Language switched to',
          gtBanner: 'Native UI active. Translate detailed syllabus prose via Google Translate?',
          gtBtn: 'Translate detailed syllabus prose via Google Translate'
        },
        hi: {
          brandTag: 'सरकारी परीक्षा सूचना पोर्टल',
          navHome: 'होम', navUpdates: 'अपडेट्स', navExams: 'परीक्षाएँ', navEligibility: 'पात्रता', navCompare: 'तुलना', navChecklist: 'दस्तावेज़', navCutoffs: 'कटऑफ',
          adZonesLabel: 'विज्ञापन क्षेत्र', adLabel: 'विज्ञापन',
          heroBadgePrefix: 'आधिकारिक पैटर्न गाइड',
          heroTitle: 'सभी प्रमुख RRB, इंडिया पोस्ट, SSC, IBPS और SBI परीक्षाएँ — एक ही स्थान पर',
          heroSub: 'तुरंत अपनी पात्रता जाँचें, 4 परीक्षाओं की तुलना करें, सिलेबस व कटऑफ देखें और 7 भारतीय भाषाओं में दस्तावेज़ तैयार करें।',
          searchPh: 'परीक्षा, बोर्ड या योग्यता खोजें (जैसे NTPC, GDS, 10वीं, CGL)...',
          searchBtn: 'खोजें', noResults: 'कोई मिलती-जुलती परीक्षा नहीं मिली।',
          statExams: 'कुल परीक्षाएँ', statBoards: 'प्रमुख बोर्ड', statLangs: 'भारतीय भाषाएँ', statUpdated: 'अंतिम अपडेट',
          updTitle: 'ताज़ा अपडेट और परीक्षा अलर्ट', updSub: 'portal_data.json से स्वतः सिंक होने वाली सूचनाएँ व परीक्षा तिथियाँ।',
          updAll: 'सभी', updEmpty: 'इस स्थिति में कोई अपडेट नहीं है।',
          lblStatus: 'स्थिति', lblVacancies: 'रिक्तियाँ', lblAppWindow: 'आवेदन अवधि', lblExamDate: 'परीक्षा तिथि', lblLastUpdated: 'अंतिम अपडेट', lblDeadline: 'अंतिम तिथि',
          dirTitle: 'संरचित परीक्षा निर्देशिका', dirSub: 'बोर्ड, शैक्षणिक योग्यता या वेतनमान के अनुसार फ़िल्टर करें।',
          showingLabel: 'दिखाई दे रहीं', qualFilterLabel: 'योग्यता:', allOpt: 'सभी', allExams: 'सभी परीक्षाएँ',
          q10: '10वीं पास', q12: '12वीं पास', qIti: 'ITI / डिप्लोमा', qGrad: 'स्नातक', qSpec: 'इंजीनियरिंग / विशेषज्ञ',
          sortLabel: 'क्रम:', sortPopular: 'लोकप्रिय', sortPay: 'वेतनमान (उच्च → निम्न)', sortQual: 'योग्यता (निम्न → उच्च)', resetBtn: 'रीसेट',
          lblQual: 'योग्यता', lblAge: 'आयु सीमा', lblPay: 'वेतनमान', lblFreq: 'आवृत्ति', lblMode: 'चयन प्रक्रिया', lblFee: 'आवेदन शुल्क', lblCycle: 'अगला चक्र',
          officialSite: 'आधिकारिक साइट', viewDetails: 'विवरण देखें', compare: 'तुलना करें', added: 'जोड़ा गया',
          freqAnnual: 'वार्षिक', freqCycle: 'चक्र-आधारित', freqNotif: 'अधिसूचना-आधारित',
          eligTag: 'इंटरैक्टिव जाँच टूल', eligTitle: 'तुरंत परीक्षा पात्रता जाँचें',
          eligSub: 'अपनी योग्यता, आयु और श्रेणी दर्ज करके जानें कि आप किन परीक्षाओं के लिए योग्य हैं।',
          eligQualLbl: 'शैक्षणिक योग्यता', eligAgeLbl: 'आपकी आयु (वर्ष)', eligCatLbl: 'आरक्षण श्रेणी', eligSectorLbl: 'पसंदीदा क्षेत्र',
          secAll: 'सभी क्षेत्र', secRrb: 'रेलवे (RRB)', secPost: 'डाक विभाग (India Post)', secSsc: 'SSC (केंद्र सरकार)', secBank: 'बैंकिंग (IBPS व SBI)',
          eligBtn: 'पात्रता जाँचें', eligNote: '* अनुमानित आयु छूट (OBC +3, SC/ST +5, PwBD +10 वर्ष)। आधिकारिक अधिसूचना पर अंतिम नियम अवश्य जाँचें।',
          eligMatched: 'योग्य परीक्षाएँ मिलीं', eligNone: 'कोई परीक्षा मेल नहीं खाई। आयु या योग्यता बदलकर प्रयास करें।',
          cmpTitle: 'परीक्षा तुलना तालिका', cmpSub: 'एक साथ 4 परीक्षाओं की योग्यता, आयु, वेतन, शुल्क और चरणों की तुलना करें।',
          cmpSlotPh: '— परीक्षा चुनें —', cmpParam: 'मापदंड', printBtn: 'प्रिंट', clearBtn: 'सभी साफ़ करें',
          cmpRows: ['बोर्ड', 'स्थिति', 'योग्यता', 'आयु सीमा (UR)', 'आयु छूट', 'वेतनमान', 'चयन चरण', 'आवेदन शुल्क', 'परीक्षा तिथि / चक्र', 'आधिकारिक वेबसाइट'],
          tabOverview: 'सारांश', tabEligibility: 'पात्रता', tabPattern: 'परीक्षा पैटर्न', tabSyllabus: 'सिलेबस', tabSalary: 'वेतन व भत्ते', tabDates: 'महत्वपूर्ण तिथियाँ', tabApply: 'आवेदन कैसे करें',
          verifyNote: 'आवेदन से पहले आधिकारिक भर्ती अधिसूचना पर नवीनतम विवरण सत्यापित करें।',
          chkTitle: 'दस्तावेज़ तैयारी चेकलिस्ट', chkSub: 'आपके ब्राउज़र में स्वतः सहेजी जाती है।',
          chkGroups: [
            { name: 'पहचान और फोटो', items: ['पासपोर्ट फोटो (हल्की पृष्ठभूमि)', 'साफ़ हस्ताक्षर स्कैन (काली स्याही)', 'आधार / पैन / वोटर आईडी', 'बाएं अंगूठे का निशान (बैंकिंग)'] },
            { name: 'शैक्षणिक प्रमाणपत्र', items: ['10वीं मार्कशीट (जन्मतिथि प्रमाण)', '12वीं / ITI / डिप्लोमा प्रमाणपत्र', 'स्नातक डिग्री / प्रोविजनल'] },
            { name: 'श्रेणी और आरक्षण', items: ['वैध जाति / EWS प्रमाणपत्र', 'PwBD / भूतपूर्व सैनिक प्रमाणपत्र', 'निवास प्रमाणपत्र (राज्य कोटा)'] },
            { name: 'तकनीकी व डिजिटल', items: ['हस्तलिखित घोषणा (IBPS/SBI)', 'सक्रिय ईमेल और मोबाइल नंबर', 'वैध ड्राइविंग लाइसेंस (यदि आवश्यक हो)'] }
          ],
          cutTitle: 'पिछली कटऑफ विज़ुअलाइज़र', cutSub: 'श्रेणी-वार अनुमानित नॉर्मलाइज़्ड कटऑफ स्कोर देखें।',
          cutSelectLbl: 'परीक्षा चुनें', cutDisclaimer: '* केवल अनुमानित ऐतिहासिक आंकड़े। आधिकारिक अधिसूचना से सत्यापित करें।',
          faqTitle: 'अक्सर पूछे जाने वाले प्रश्न', faqSub: 'पात्रता, आयु छूट, तुलना और दस्तावेज़ों से जुड़े प्रमुख उत्तर।',
          faqs: [
            { q: '10वीं या 12वीं पास के बाद कौन-सी सरकारी परीक्षाएँ दे सकते हैं?', a: '10वीं पास: RRB Group D, India Post GDS, MTS, SSC MTS, SSC GD। 12वीं पास: RRB NTPC UG, Technician, SSC CHSL, Stenographer, Postman।' },
            { q: 'OBC, SC, ST व PwBD को आयु में कितनी छूट मिलती है?', a: 'सामान्यतः OBC को +3 वर्ष, SC/ST को +5 वर्ष और PwBD को +10 वर्ष की छूट मिलती है।' },
            { q: 'क्या पात्रता जाँच और तुलना मुफ़्त है?', a: 'हाँ, ExamDesk India के सभी टूल बिना लॉगिन पूरी तरह निःशुल्क हैं।' },
            { q: 'एक बार में कितनी परीक्षाओं की तुलना कर सकते हैं?', a: 'आप एक साथ 4 परीक्षाओं की तुलना कर सकते हैं।' },
            { q: 'फॉर्म रिजेक्ट न हो इसके लिए कौन से दस्तावेज़ ज़रूरी हैं?', a: 'साफ़ फोटो, हस्ताक्षर, 10वीं सर्टिफिकेट, वैध EWS/OBC प्रमाणपत्र और सही नाम वाला आईडी प्रूफ़।' },
            { q: 'क्या यहाँ दी गई तिथियाँ व कटऑफ अंतिम हैं?', a: 'नहीं, ये अनुमानित पैटर्न हैं। हमेशा आधिकारिक अधिसूचना देखें।' }
          ],
          ftBoards: 'परीक्षा बोर्ड', ftTools: 'पोर्टल टूल', ftLangs: 'क्षेत्रीय भाषाएँ', ftPolicies: 'जानकारी व नीतियाँ',
          polAbout: 'हमारे बारे में', polContact: 'संपर्क', polPrivacy: 'गोपनीयता नीति', polEditorial: 'संपादकीय नीति', polDisclaimer: 'अस्वीकरण',
          footerDisclaimer: 'अस्वीकरण: ExamDesk India एक स्वतंत्र सूचना पोर्टल है। आवेदन से पहले आधिकारिक वेबसाइट पर अंतिम विवरण अवश्य जाँचें।',
          footerCopy: '© 2026 ExamDesk India. सर्वाधिकार सुरक्षित।',
          toastLang: 'भाषा बदलकर की गई:',
          gtBanner: 'नेटिव UI सक्रिय है। विस्तृत सिलेबस के लिए Google Translate चालू करें?',
          gtBtn: 'Google Translate से विस्तृत अनुवाद करें'
        },
        bn: {
          brandTag: 'সরকারি পরীক্ষা তথ্য পোর্টাল',
          navHome: 'হোম', navUpdates: 'আপডেট', navExams: 'পরীক্ষা', navEligibility: 'যোগ্যতা', navCompare: 'তুলনা', navChecklist: 'নথিপত্র', navCutoffs: 'কাটঅফ',
          adZonesLabel: 'বিজ্ঞাপন জোন', adLabel: 'বিজ্ঞাপন',
          heroBadgePrefix: 'অফিশিয়াল প্যাটার্ন গাইড',
          heroTitle: 'সমস্ত প্রধান RRB, ইন্ডিয়া পোস্ট, SSC, IBPS ও SBI পরীক্ষা — এক জায়গায়',
          heroSub: 'তাৎক্ষণিক যোগ্যতা যাচাই করুন, ৪টি পরীক্ষার তুলনা করুন, সিলেবাস ও কাটঅফ দেখুন ৭টি ভারতীয় ভাষায়।',
          searchPh: 'পরীক্ষা, বোর্ড বা যোগ্যতা খুঁজুন (যেমন NTPC, GDS, 10th, CGL)...',
          searchBtn: 'খুঁজুন', noResults: 'কোনো পরীক্ষা পাওয়া যায়নি।',
          statExams: 'মোট পরীক্ষা', statBoards: 'প্রধান বোর্ড', statLangs: 'ভারতীয় ভাষা', statUpdated: 'সর্বশেষ আপডেট',
          updTitle: 'সর্বশেষ আপডেট ও বিজ্ঞপ্তি', updSub: 'portal_data.json থেকে সরাসরি আপডেট করা সময়সূচি ও বিজ্ঞপ্তি।',
          updAll: 'সব', updEmpty: 'এই ফিল্টারে কোনো আপডেট নেই।',
          lblStatus: 'অবস্থা', lblVacancies: 'শূন্যপদ', lblAppWindow: 'আবেদনের সময়সীমা', lblExamDate: 'পরীক্ষার তারিখ', lblLastUpdated: 'সর্বশেষ আপডেট', lblDeadline: 'শেষ তারিখ',
          dirTitle: 'পরীক্ষার তালিকা', dirSub: 'বোর্ড, শিক্ষাগত যোগ্যতা বা বেতন অনুযায়ী ফিল্টার করুন।',
          showingLabel: 'দেখানো হচ্ছে', qualFilterLabel: 'যোগ্যতা:', allOpt: 'সব', allExams: 'সব পরীক্ষা',
          q10: 'মাধ্যমিক পাস', q12: 'উচ্চমাধ্যমিক পাস', qIti: 'ITI / ডিপ্লোমা', qGrad: 'স্নাতক', qSpec: 'ইঞ্জিনিয়ারিং / স্পেশালিস্ট',
          sortLabel: 'সাজান:', sortPopular: 'জনপ্রিয়', sortPay: 'বেতন (বেশি → কম)', sortQual: 'যোগ্যতা (কম → বেশি)', resetBtn: 'রিসেট',
          lblQual: 'যোগ্যতা', lblAge: 'বয়সসীমা', lblPay: 'বেতন স্কেল', lblFreq: 'সময়কাল', lblMode: 'নির্বাচন পদ্ধতি', lblFee: 'আবেদন ফি', lblCycle: 'পরবর্তী চক্র',
          officialSite: 'অফিশিয়াল সাইট', viewDetails: 'বিস্তারিত', compare: 'তুলনা', added: 'যোগ হয়েছে',
          freqAnnual: 'বার্ষিক', freqCycle: 'চক্র-ভিত্তিক', freqNotif: 'বিজ্ঞপ্তি-ভিত্তিক',
          eligTag: 'যোগ্যতা যাচাই টুল', eligTitle: 'তাৎক্ষণিক যোগ্যতা যাচাইকারী',
          eligSub: 'আপনার শিক্ষাগত যোগ্যতা, বয়স ও ক্যাটাগরি দিয়ে উপযুক্ত পরীক্ষাগুলি জানুন।',
          eligQualLbl: 'শিক্ষাগত যোগ্যতা', eligAgeLbl: 'আপনার বয়স (বছর)', eligCatLbl: 'সংরক্ষণ বিভাগ', eligSectorLbl: 'পছন্দের ক্ষেত্র',
          secAll: 'সব ক্ষেত্র', secRrb: 'রেলওয়ে (RRB)', secPost: 'ডাক বিভাগ (India Post)', secSsc: 'SSC', secBank: 'ব্যাংকিং (IBPS ও SBI)',
          eligBtn: 'যোগ্যতা দেখুন', eligNote: '* সম্ভাব্য বয়স ছাড় (OBC +3, SC/ST +5, PwBD +10 বছর)। অফিশিয়াল বিজ্ঞপ্তি যাচাই করুন।',
          eligMatched: 'উপযুক্ত পরীক্ষা পাওয়া গেছে', eligNone: 'কোনো পরীক্ষা মেলেনি।',
          cmpTitle: 'পাশাপাশি তুলনা টেবিল', cmpSub: 'একসাথে ৪টি পরীক্ষার যোগ্যতা, বয়স, বেতন ও ফি তুলনা করুন।',
          cmpSlotPh: '— পরীক্ষা বেছে নিন —', cmpParam: 'বিষয়', printBtn: 'প্রিন্ট', clearBtn: 'সব মুছুন',
          cmpRows: ['বোর্ড', 'অবস্থা', 'যোগ্যতা', 'বয়সসীমা (UR)', 'বয়স ছাড়', 'বেতন স্কেল', 'ধাপসমূহ', 'আবেদন ফি', 'পরীক্ষার তারিখ / চক্র', 'অফিশিয়াল ওয়েবসাইট'],
          tabOverview: 'সারসংক্ষেপ', tabEligibility: 'যোগ্যতা', tabPattern: 'পরীক্ষার প্যাটার্ন', tabSyllabus: 'সিলেবাস', tabSalary: 'বেতন ও সুবিধা', tabDates: 'গুরুত্বপূর্ণ তারিখ', tabApply: 'আবেদন পদ্ধতি',
          verifyNote: 'সর্বশেষ তথ্যের জন্য অফিশিয়াল বিজ্ঞপ্তি যাচাই করুন।',
          chkTitle: 'নথিপত্র প্রস্তুতি চেকলিস্ট', chkSub: 'আপনার ব্রাউজারে স্বয়ংক্রিয়ভাবে সংরক্ষিত।',
          chkGroups: [
            { name: 'পরিচয়পত্র ও ছবি', items: ['পাসপোর্ট ছবি (হালকা ব্যাকগ্রাউন্ড)', 'কালো কালির স্বাক্ষর স্ক্যান', 'আধার / প্যান / ভোটার কার্ড', 'বাম বুড়ো আঙুলের ছাপ (ব্যাংকিং)'] },
            { name: 'শিক্ষাগত শংসাপত্র', items: ['মাধ্যমিক অ্যাডমিট / সার্টিফিকেট', 'উচ্চমাধ্যমিক / ITI / ডিপ্লোমা মার্কশিট', 'স্নাতক ডিগ্রি / প্রভিশনাল'] },
            { name: 'বিভাগীয় শংসাপত্র', items: ['বৈধ জাতি / EWS শংসাপত্র', 'PwBD / প্রাক্তন সৈনিক শংসাপত্র', 'বাসস্থান শংসাপত্র'] },
            { name: 'ডিজিটাল ও অন্যান্য', items: ['হাতে লেখা ঘোষণাপত্র (IBPS/SBI)', 'সক্রিয় ইমেইল ও মোবাইল নম্বর', 'ড্রাইভিং লাইসেন্স (প্রয়োজনে)'] }
          ],
          cutTitle: 'কাটঅফ ভিজ্যুয়ালাইজার', cutSub: 'বিভাগ অনুযায়ী সম্ভাব্য কাটঅফ স্কোর রেঞ্জ।',
          cutSelectLbl: 'পরীক্ষা নির্বাচন করুন', cutDisclaimer: '* এটি কেবল আনুমানিক তথ্য। অফিশিয়াল বিজ্ঞপ্তি দেখুন।',
          faqTitle: 'সাধারণ জিজ্ঞাস্য প্রশ্ন', faqSub: 'যোগ্যতা, বয়স ছাড় ও নথিপত্র সম্পর্কিত উত্তর।',
          faqs: [
            { q: 'মাধ্যমিক বা উচ্চমাধ্যমিক পাসের পর কোন পরীক্ষা দেওয়া যায়?', a: 'মাধ্যমিক: RRB Group D, GDS, SSC MTS, GD। উচ্চমাধ্যমিক: NTPC UG, CHSL, Stenographer, Postman।' },
            { q: 'OBC, SC, ST ও PwBD বয়স ছাড় কত?', a: 'সাধারণত OBC +3, SC/ST +5 এবং PwBD +10 বছর ছাড় পায়।' },
            { q: 'এই পোর্টালের টুলগুলি কি বিনামূল্যে?', a: 'হ্যাঁ, সব টুল সম্পূর্ণ বিনামূল্যে ব্যবহার করা যায়।' },
            { q: 'একসাথে কয়টি পরীক্ষার তুলনা করা যায়?', a: 'সর্বাধিক ৪টি পরীক্ষার তুলনা করা যায়।' },
            { q: 'ফর্ম বাতিল হওয়া আটকাতে কী কী নথি লাগবে?', a: 'পরিষ্কার ছবি, স্বাক্ষর, মাধ্যমিক সার্টিফিকেট ও বৈধ আইডি প্রুফ।' },
            { q: 'তারিখ ও কাটঅফ কি চূড়ান্ত?', a: 'না, এগুলি আনুমানিক। অফিশিয়াল পোর্টাল থেকে যাচাই করুন।' }
          ],
          ftBoards: 'পরীক্ষার বোর্ড', ftTools: 'টুলস', ftLangs: 'আঞ্চলিক ভাষা', ftPolicies: 'নীতিমালা',
          polAbout: 'আমাদের সম্পর্কে', polContact: 'যোগাযোগ', polPrivacy: 'গোপনীয়তা নীতি', polEditorial: 'সম্পাদকীয় নীতি', polDisclaimer: 'দাবিত্যাগ',
          footerDisclaimer: 'দাবিত্যাগ: ExamDesk India একটি স্বাধীন শিক্ষামূলক গাইড। অফিশিয়াল বিজ্ঞপ্তি দেখে আবেদন করুন।',
          footerCopy: '© 2026 ExamDesk India. সর্বস্বত্ব সংরক্ষিত।',
          toastLang: 'ভাষা পরিবর্তিত হয়েছে:',
          gtBanner: 'নেটিভ UI চালু আছে। বিস্তারিত সিলেবাস Google Translate দিয়ে অনুবাদ করবেন?',
          gtBtn: 'Google Translate চালু করুন'
        },
        te: {
          brandTag: 'ప్రభుత్వ పరీక్షల సమాచార పోర్టల్',
          navHome: 'హోమ్', navUpdates: 'అప్‌డేట్స్', navExams: 'పరీక్షలు', navEligibility: 'అర్హత', navCompare: 'పోలిక', navChecklist: 'పత్రాలు', navCutoffs: 'కటాఫ్స్',
          adZonesLabel: 'యాడ్ జోన్‌లు', adLabel: 'ప్రకటన',
          heroBadgePrefix: 'అధికారిక ప్యాటర్న్ గైడ్',
          heroTitle: 'ప్రధాన RRB, ఇండియా పోస్ట్, SSC, IBPS & SBI పరీక్షలు — అన్నీ ఒకే చోట',
          heroSub: 'మీ అర్హతను తక్షణమే తనిఖీ చేయండి, 4 పరీక్షలను పోల్చండి, సిలబస్ & కటాఫ్‌లను 7 భారతీయ భాషల్లో చూడండి.',
          searchPh: 'పరీక్ష, బోర్డు లేదా విద్యార్హత వెతకండి (NTPC, GDS, 10th, CGL)...',
          searchBtn: 'వెతకండి', noResults: 'పరీక్షలు కనుగొనబడలేదు.',
          statExams: 'మొత్తం పరీక్షలు', statBoards: 'ప్రధాన బోర్డులు', statLangs: 'భారతీయ భాషలు', statUpdated: 'చివరి అప్‌డేట్',
          updTitle: 'తాజా అప్‌డేట్‌లు & అలర్ట్స్', updSub: 'portal_data.json నుండి సింక్ అయిన తాజా పరీక్ష తేదీలు & నోటీసులు.',
          updAll: 'అన్నీ', updEmpty: 'ఈ ఫిల్టర్‌లో అప్‌డేట్‌లు లేవు.',
          lblStatus: 'స్థితి', lblVacancies: 'ఖాళీలు', lblAppWindow: 'దరఖాస్తు గడువు', lblExamDate: 'పరీక్ష తేదీ', lblLastUpdated: 'చివరి అప్‌డేట్', lblDeadline: 'గడువు',
          dirTitle: 'పరీక్షల డైరెక్టరీ', dirSub: 'బోర్డు, విద్యార్హత లేదా జీతం ఆధారంగా ఫిల్టర్ చేయండి.',
          showingLabel: 'చూపుతున్నవి', qualFilterLabel: 'విద్యార్హత:', allOpt: 'అన్నీ', allExams: 'అన్ని పరీక్షలు',
          q10: '10వ తరగతి', q12: 'ఇంటర్ (12th)', qIti: 'ITI / డిప్లొమా', qGrad: 'డిగ్రీ', qSpec: 'ఇంజనీరింగ్ / స్పెషలిస్ట్',
          sortLabel: 'క్రమం:', sortPopular: 'ప్రసిద్ధమైనవి', sortPay: 'జీతం (ఎక్కువ → తక్కువ)', sortQual: 'విద్యార్హత', resetBtn: 'రీసెట్',
          lblQual: 'విద్యార్హత', lblAge: 'వయోపరిమితి', lblPay: 'జీత శ్రేణి', lblFreq: 'తరచుదనం', lblMode: 'ఎంపిక విధానం', lblFee: 'దరఖాస్తు రుసుము', lblCycle: 'తదుపరి సైకిల్',
          officialSite: 'అధికారిక సైట్', viewDetails: 'వివరాలు', compare: 'పోల్చండి', added: 'జోడించబడింది',
          freqAnnual: 'వార్షిక', freqCycle: 'సైకిల్ ఆధారిత', freqNotif: 'నోటిఫికేషన్ ఆధారిత',
          eligTag: 'తనిఖీ సాధనం', eligTitle: 'తక్షణ అర్హత తనిఖీ',
          eligSub: 'మీ విద్యార్హత, వయస్సు మరియు కేటగిరీ నమోదు చేసి అర్హమైన పరీక్షలను చూడండి.',
          eligQualLbl: 'విద్యార్హత', eligAgeLbl: 'మీ వయస్సు (సంవత్సరాలు)', eligCatLbl: 'రిజర్వేషన్ కేటగిరీ', eligSectorLbl: 'రంగం',
          secAll: 'అన్ని రంగాలు', secRrb: 'రైల్వేస్ (RRB)', secPost: 'పోస్టల్ (India Post)', secSsc: 'SSC', secBank: 'బ్యాంకింగ్ (IBPS & SBI)',
          eligBtn: 'అర్హత చూడండి', eligNote: '* సూచిక వయోసడలింపు (OBC +3, SC/ST +5, PwBD +10 సం.). అధికారిక నోటిఫికేషన్‌ను తనిఖీ చేయండి.',
          eligMatched: 'అర్హమైన పరీక్షలు', eligNone: 'సరిపోలిన పరీక్షలు లేవు.',
          cmpTitle: 'పరీక్షల పోలిక పట్టిక', cmpSub: 'ఒకేసారి 4 పరీక్షల అర్హత, వయస్సు, జీతం & ఫీజును పోల్చండి.',
          cmpSlotPh: '— పరీక్ష ఎంచుకోండి —', cmpParam: 'వివరం', printBtn: 'ప్రింట్', clearBtn: 'క్లియర్',
          cmpRows: ['బోర్డు', 'స్థితి', 'విద్యార్హత', 'వయోపరిమితి (UR)', 'వయోసడలింపు', 'జీత శ్రేణి', 'దశలు', 'రుసుము', 'పరీక్ష తేదీ / సైకిల్', 'అధికారిక వెబ్‌సైట్'],
          tabOverview: 'సారాంశం', tabEligibility: 'అర్హత', tabPattern: 'పరీక్ష ప్యాటర్న్', tabSyllabus: 'సిలబస్', tabSalary: 'జీతం & అలవెన్స్', tabDates: 'ముఖ్య తేదీలు', tabApply: 'దరఖాస్తు విధానం',
          verifyNote: 'తాజా వివరాలను అధికారిక నోటిఫికేషన్‌లో నిర్ధారించండి.',
          chkTitle: 'పత్రాల చెక్‌లిస్ట్', chkSub: 'మీ బ్రౌజర్‌లో ఆటోమేటిక్‌గా సేవ్ అవుతుంది.',
          chkGroups: [
            { name: 'గుర్తింపు & ఫోటోలు', items: ['పాస్‌పోర్ట్ ఫోటో', 'నల్ల సిరా సంతకం స్కాన్', 'ఆధార్ / పాన్ / ఓటర్ ఐడి', 'ఎడమ బొటనవేలు ముద్ర'] },
            { name: 'విద్యా ధృవపత్రాలు', items: ['10వ తరగతి మెమో', '12వ / ITI / డిప్లొమా మెమో', 'డిగ్రీ సర్టిఫికెట్'] },
            { name: 'రిజర్వేషన్ పత్రాలు', items: ['కుల / EWS ధృవపత్రం', 'PwBD / మాజీ సైనిక పత్రం', 'నివాస ధృవపత్రం'] },
            { name: 'డిజిటల్ వివరాలు', items: ['చేతిరాత డిక్లరేషన్ (IBPS/SBI)', 'ఈమెయిల్ & మొబైల్ నంబర్', 'డ్రైవింగ్ లైసెన్స్ (అవసరమైతే)'] }
          ],
          cutTitle: 'కటాఫ్ విజువలైజర్', cutSub: 'కేటగిరీ వారీగా సూచిక కటాఫ్ స్కోర్లు.',
          cutSelectLbl: 'పరీక్ష ఎంచుకోండి', cutDisclaimer: '* సూచిక అంచనాలు మాత్రమే.',
          faqTitle: 'తరచుగా అడిగే ప్రశ్నలు', faqSub: 'అర్హత, వయోసడలింపు & పత్రాలపై సమాధానాలు.',
          faqs: [
            { q: '10వ లేదా 12వ తరగతి తర్వాత ఏ పరీక్షలకు దరఖాస్తు చేయవచ్చు?', a: '10th: RRB Group D, GDS, SSC MTS, GD. 12th: NTPC UG, CHSL, Stenographer, Postman.' },
            { q: 'OBC, SC, ST & PwBD వయోసడలింపు ఎంత?', a: 'OBC +3, SC/ST +5, PwBD +10 సంవత్సరాలు.' },
            { q: 'ఈ టూల్స్ ఉచితమేనా?', a: 'అవును, అన్నీ పూర్తిగా ఉచితం.' },
            { q: 'ఒకేసారి ఎన్ని పరీక్షలను పోల్చవచ్చు?', a: '4 పరీక్షలను పోల్చవచ్చు.' },
            { q: 'దరఖాస్తు తిరస్కరణను ఎలా నివారించాలి?', a: 'స్పష్టమైన ఫోటో, సంతకం, సరిపోలిన ఐడి & సర్టిఫికెట్లను సిద్ధంగా ఉంచండి.' },
            { q: 'ఇక్కడి తేదీలు & కటాఫ్‌లు తుదివేనా?', a: 'కాదు, అధికారిక నోటిఫికేషన్ చూడండి.' }
          ],
          ftBoards: 'బోర్డులు', ftTools: 'టూల్స్', ftLangs: 'భాషలు', ftPolicies: 'విధానాలు',
          polAbout: 'మా గురించి', polContact: 'సంప్రదించండి', polPrivacy: 'గోప్యతా విధానం', polEditorial: 'ఎడిటోరియల్ విధానం', polDisclaimer: 'డిస్క్లైమర్',
          footerDisclaimer: 'డిస్క్లైమర్: ExamDesk India స్వతంత్ర విద్యా గైడ్. అధికారిక నోటిఫికేషన్‌ను తనిఖీ చేయండి.',
          footerCopy: '© 2026 ExamDesk India.',
          toastLang: 'భాష మార్చబడింది:',
          gtBanner: 'నేటివ్ UI యాక్టివ్‌లో ఉంది. సిలబస్ కోసం Google Translate ఉపయోగించాలా?',
          gtBtn: 'Google Translate ద్వారా అనువదించండి'
        },
        ta: {
          brandTag: 'அரசுத் தேர்வு தகவல் தளம்',
          navHome: 'முகப்பு', navUpdates: 'புதுப்பிப்புகள்', navExams: 'தேர்வுகள்', navEligibility: 'தகுதி', navCompare: 'ஒப்பீடு', navChecklist: 'ஆவணங்கள்', navCutoffs: 'கட்ஆஃப்',
          adZonesLabel: 'விளம்பரப் பகுதி', adLabel: 'விளம்பரம்',
          heroBadgePrefix: 'அதிகாரப்பூர்வ வழிகாட்டி',
          heroTitle: 'முக்கிய RRB, இந்தியா போஸ்ட், SSC, IBPS & SBI தேர்வுகள் — ஒரே இடத்தில்',
          heroSub: 'உடனடியாக தகுதியை சரிபார்க்கவும், 4 தேர்வுகளை ஒப்பிடவும், பாடத்திட்டம் & கட்ஆஃப் விவரங்களை 7 மொழிகளில் காணவும்.',
          searchPh: 'தேர்வு, வாரியம் அல்லது தகுதியைத் தேடுங்கள் (NTPC, GDS, 10th, CGL)...',
          searchBtn: 'தேடு', noResults: 'தேர்வுகள் கிடைக்கவில்லை.',
          statExams: 'மொத்த தேர்வுகள்', statBoards: 'வாரியங்கள்', statLangs: 'இந்திய மொழிகள்', statUpdated: 'புதுப்பிப்பு',
          updTitle: 'சமீபத்திய அறிவிப்புகள்', updSub: 'portal_data.json மூலம் உடனுக்குடன் புதுப்பிக்கப்படும் தகவல்கள்.',
          updAll: 'அனைத்தும்', updEmpty: 'இந்த பிரிவில் புதுப்பிப்புகள் இல்லை.',
          lblStatus: 'நிலை', lblVacancies: 'காலியிடங்கள்', lblAppWindow: 'விண்ணப்ப காலம்', lblExamDate: 'தேர்வு தேதி', lblLastUpdated: 'புதுப்பிப்பு', lblDeadline: 'கடைசி தேதி',
          dirTitle: 'தேர்வு பட்டியல்', dirSub: 'வாரியம், கல்வித்தகுதி அல்லது ஊதியம் அடிப்படையில் வடிகட்டவும்.',
          showingLabel: 'காண்பிக்கப்படுபவை', qualFilterLabel: 'தகுதி:', allOpt: 'அனைத்தும்', allExams: 'அனைத்து தேர்வுகள்',
          q10: '10-ஆம் வகுப்பு', q12: '12-ஆம் வகுப்பு', qIti: 'ITI / டிப்ளமோ', qGrad: 'பட்டதாரி', qSpec: 'பொறியியல் / சிறப்பு',
          sortLabel: 'வரிசை:', sortPopular: 'பிரபலமானவை', sortPay: 'ஊதியம் (அதிகம் → குறைவு)', sortQual: 'தகுதி', resetBtn: 'மீட்டமை',
          lblQual: 'தகுதி', lblAge: 'வயது வரம்பு', lblPay: 'ஊதிய விகிதம்', lblFreq: 'அதிர்வெண்', lblMode: 'தேர்வு முறை', lblFee: 'விண்ணப்பக் கட்டணம்', lblCycle: 'அடுத்த சுழற்சி',
          officialSite: 'அதிகாரப்பூர்வ தளம்', viewDetails: 'விவரம்', compare: 'ஒப்பிடு', added: 'சேர்க்கப்பட்டது',
          freqAnnual: 'ஆண்டுதோறும்', freqCycle: 'சுழற்சி அடிப்படை', freqNotif: 'அறிவிப்பு அடிப்படை',
          eligTag: 'தகுதி சரிபார்ப்பு', eligTitle: 'உடனடி தேர்வு தகுதி சரிபார்ப்பு',
          eligSub: 'உங்கள் கல்வித்தகுதி, வயது மற்றும் பிரிவை உள்ளிட்டு தகுதியான தேர்வுகளைக் காண்க.',
          eligQualLbl: 'கல்வித்தகுதி', eligAgeLbl: 'உங்கள் வயது', eligCatLbl: 'இடஒதுக்கீடு பிரிவு', eligSectorLbl: 'துறை',
          secAll: 'அனைத்து துறைகள்', secRrb: 'ரயில்வே (RRB)', secPost: 'அஞ்சல் துறை', secSsc: 'SSC', secBank: 'வங்கி (IBPS & SBI)',
          eligBtn: 'சரிபார்', eligNote: '* தோராய வயது தளர்வு (OBC +3, SC/ST +5, PwBD +10 ஆண்டுகள்). அதிகாரப்பூர்வ அறிவிப்பைப் பார்க்கவும்.',
          eligMatched: 'தகுதியான தேர்வுகள்', eligNone: 'பொருத்தமான தேர்வுகள் இல்லை.',
          cmpTitle: 'ஒப்பீட்டு அட்டவணை', cmpSub: 'ஒரே நேரத்தில் 4 தேர்வுகளை ஒப்பிட்டுப் பாருங்கள்.',
          cmpSlotPh: '— தேர்வு செய்க —', cmpParam: 'அம்சம்', printBtn: 'அச்சிடு', clearBtn: 'அழி',
          cmpRows: ['வாரியம்', 'நிலை', 'தகுதி', 'வயது (UR)', 'தளர்வு', 'ஊதியம்', 'நிலைகள்', 'கட்டணம்', 'தேர்வு தேதி / சுழற்சி', 'அதிகாரப்பூர்வ தளம்'],
          tabOverview: 'சுருக்கம்', tabEligibility: 'தகுதி', tabPattern: 'தேர்வு முறை', tabSyllabus: 'பாடத்திட்டம்', tabSalary: 'ஊதியம்', tabDates: 'தேதிகள்', tabApply: 'விண்ணப்பிக்கும் முறை',
          verifyNote: 'சமீபத்திய விவரங்களை அதிகாரப்பூர்வ அறிவிப்பில் சரிபார்க்கவும்.',
          chkTitle: 'ஆவண சரிபார்ப்பு பட்டியல்', chkSub: 'உங்கள் உலாவியில் தானாக சேமிக்கப்படும்.',
          chkGroups: [
            { name: 'அடையாளம் & புகைப்படம்', items: ['பாஸ்போர்ட் புகைப்படம்', 'கருப்பு மை கையொப்பம்', 'ஆதார் / பான் / வாக்காளர் அட்டை', 'இடது கட்டைவிரல் பதிவு'] },
            { name: 'கல்வி சான்றிதழ்கள்', items: ['10-ஆம் வகுப்பு சான்றிதழ்', '12-ஆம் வகுப்பு / ITI / டிப்ளமோ', 'பட்டப்படிப்பு சான்றிதழ்'] },
            { name: 'பிரிவு சான்றிதழ்', items: ['சாதி / EWS சான்றிதழ்', 'PwBD / முன்னாள் படைவீரர் சான்றிதழ்', 'இருப்பிட சான்றிதழ்'] },
            { name: 'டிஜிட்டல் தேவைகள்', items: ['கையால் எழுதிய உறுதிமொழி', 'மின்னஞ்சல் & மொபைல் எண்', 'ஓட்டுநர் உரிமம் (தேவையெனில்)'] }
          ],
          cutTitle: 'கட்ஆஃப் காட்சியகம்', cutSub: 'பிரிவு வாரியான தோராய கட்ஆஃப் மதிப்பெண்கள்.',
          cutSelectLbl: 'தேர்வைத் தேர்ந்தெடு', cutDisclaimer: '* தோராய கணிப்புகள் மட்டுமே.',
          faqTitle: 'அடிக்கடி கேட்கப்படும் கேள்விகள்', faqSub: 'தகுதி, வயது தளர்வு & ஆவணங்கள் பற்றிய பதில்கள்.',
          faqs: [
            { q: '10 அல்லது 12-ஆம் வகுப்புக்குப் பிறகு எந்தத் தேர்வு எழுதலாம்?', a: '10th: RRB Group D, GDS, SSC MTS, GD. 12th: NTPC UG, CHSL, Stenographer, Postman.' },
            { q: 'OBC, SC, ST & PwBD வயது தளர்வு எவ்வளவு?', a: 'OBC +3, SC/ST +5, PwBD +10 ஆண்டுகள்.' },
            { q: 'இந்த கருவிகள் இலவசமா?', a: 'ஆம், அனைத்தும் இலவசம்.' },
            { q: 'எத்தனை தேர்வுகளை ஒப்பிடலாம்?', a: 'ஒரே நேரத்தில் 4 தேர்வுகளை ஒப்பிடலாம்.' },
            { q: 'விண்ணப்பம் நிராகரிக்கப்படாமல் இருக்க என்ன வேண்டும்?', a: 'தெளிவான புகைப்படம், கையொப்பம், சரியான சான்றிதழ்கள் அவசியம்.' },
            { q: 'தேதிகள் மற்றும் கட்ஆஃப் உறுதியானதா?', a: 'இல்லை, அதிகாரப்பூர்வ அறிவிப்பைப் பார்க்கவும்.' }
          ],
          ftBoards: 'வாரியங்கள்', ftTools: 'கருவிகள்', ftLangs: 'மொழிகள்', ftPolicies: 'கொள்கைகள்',
          polAbout: 'எங்களைப் பற்றி', polContact: 'தொடர்பு', polPrivacy: 'தனியுரிமைக் கொள்கை', polEditorial: 'ஆசிரியர் கொள்கை', polDisclaimer: 'பொறுப்புத்துறப்பு',
          footerDisclaimer: 'பொறுப்புத்துறப்பு: ExamDesk India சுயாதீன கல்வி வழிகாட்டி. அதிகாரப்பூர்வ தளத்தைப் பார்த்து விண்ணப்பிக்கவும்.',
          footerCopy: '© 2026 ExamDesk India.',
          toastLang: 'மொழி மாற்றப்பட்டது:',
          gtBanner: 'நேட்டிவ் UI செயலில் உள்ளது. விரிவான பாடத்திட்டத்திற்கு Google Translate வேண்டுமா?',
          gtBtn: 'Google Translate மூலம் மொழிபெயர்'
        },
        gu: {
          brandTag: 'સરકારી પરીક્ષા માહિતી પોર્ટલ',
          navHome: 'હોમ', navUpdates: 'અપડેટ્સ', navExams: 'પરીક્ષાઓ', navEligibility: 'લાયકાત', navCompare: 'તુલના', navChecklist: 'દસ્તાવેજો', navCutoffs: 'કટઓફ',
          adZonesLabel: 'જાહેરાત ઝોન', adLabel: 'જાહેરાત',
          heroBadgePrefix: 'સત્તાવાર પેટર્ન ગાઇડ',
          heroTitle: 'તમામ મુખ્ય RRB, ઇન્ડિયા પોસ્ટ, SSC, IBPS અને SBI પરીક્ષાઓ — એક જ જગ્યાએ',
          heroSub: 'તુરંત લાયકાત ચકાસો, 4 પરીક્ષાઓની તુલના કરો, સિલેબસ અને કટઓફ 7 ભારતીય ભાષાઓમાં જુઓ.',
          searchPh: 'પરીક્ષા, બોર્ડ અથવા લાયકાત શોધો (દા.ત. NTPC, GDS, 10th, CGL)...',
          searchBtn: 'શોધો', noResults: 'કોઈ પરીક્ષા મળી નથી.',
          statExams: 'કુલ પરીક્ષાઓ', statBoards: 'મુખ્ય બોર્ડ', statLangs: 'ભારતીય ભાષાઓ', statUpdated: 'છેલ્લું અપડેટ',
          updTitle: 'તાજા અપડેટ્સ અને સૂચનાઓ', updSub: 'portal_data.json માંથી સીધી અપડેટ થયેલી તારીખો અને જાહેરાતો.',
          updAll: 'બધા', updEmpty: 'આ ફિલ્ટરમાં કોઈ અપડેટ નથી.',
          lblStatus: 'સ્થિતિ', lblVacancies: 'જગ્યાઓ', lblAppWindow: 'અરજી સમયગાળો', lblExamDate: 'પરીક્ષા તારીખ', lblLastUpdated: 'છેલ્લું અપડેટ', lblDeadline: 'અંતિમ તારીખ',
          dirTitle: 'પરીક્ષા ડિરેક્ટરી', dirSub: 'બોર્ડ, શૈક્ષણિક લાયકાત અથવા પગાર મુજબ ફિલ્ટર કરો.',
          showingLabel: 'દર્શાવેલ', qualFilterLabel: 'લાયકાત:', allOpt: 'બધા', allExams: 'બધી પરીક્ષાઓ',
          q10: 'ધોરણ 10 પાસ', q12: 'ધોરણ 12 પાસ', qIti: 'ITI / ડિપ્લોમા', qGrad: 'ગ્રેજ્યુએટ', qSpec: 'એન્જિનિયરિંગ / સ્પેશિયાલિસ્ટ',
          sortLabel: 'ક્રમ:', sortPopular: 'લોકપ્રિય', sortPay: 'પગાર (વધુ → ઓછો)', sortQual: 'લાયકાત', resetBtn: 'રીસેટ',
          lblQual: 'લાયકાત', lblAge: 'વય મર્યાદા', lblPay: 'પગાર ધોરણ', lblFreq: 'આવૃત્તિ', lblMode: 'પસંદગી પદ્ધતિ', lblFee: 'અરજી ફી', lblCycle: 'આગળનું ચક્ર',
          officialSite: 'સત્તાવાર સાઇટ', viewDetails: 'વિગતો', compare: 'તુલના', added: 'ઉમેરાયું',
          freqAnnual: 'વાર્ષિક', freqCycle: 'ચક્ર-આધારિત', freqNotif: 'જાહેરાત-આધારિત',
          eligTag: 'લાયકાત ચકાસણી', eligTitle: 'તુરંત પરીક્ષા લાયકાત તપાસો',
          eligSub: 'તમારી લાયકાત, ઉંમર અને કેટેગરી દાખલ કરીને યોગ્ય પરીક્ષાઓ જાણો.',
          eligQualLbl: 'શૈક્ષણિક લાયકાત', eligAgeLbl: 'તમારી ઉંમર', eligCatLbl: 'અનામત કેટેગરી', eligSectorLbl: 'ક્ષેત્ર',
          secAll: 'બધા ક્ષેત્રો', secRrb: 'રેલવે (RRB)', secPost: 'પોસ્ટલ (India Post)', secSsc: 'SSC', secBank: 'બેંકિંગ (IBPS અને SBI)',
          eligBtn: 'લાયકાત તપાસો', eligNote: '* અંદાજિત છૂટછાટ (OBC +3, SC/ST +5, PwBD +10 વર્ષ). સત્તાવાર જાહેરાત ચકાસો.',
          eligMatched: 'યોગ્ય પરીક્ષાઓ મળી', eligNone: 'કોઈ પરીક્ષા મળી નથી.',
          cmpTitle: 'પરીક્ષા તુલના કોષ્ટક', cmpSub: 'એકસાથે 4 પરીક્ષાઓની તુલના કરો.',
          cmpSlotPh: '— પરીક્ષા પસંદ કરો —', cmpParam: 'વિગત', printBtn: 'પ્રિન્ટ', clearBtn: 'સાફ કરો',
          cmpRows: ['બોર્ડ', 'સ્થિતિ', 'લાયકાત', 'વય (UR)', 'છૂટછાટ', 'પગાર', 'તબક્કા', 'ફી', 'પરીક્ષા તારીખ / ચક્ર', 'સત્તાવાર વેબસાઇટ'],
          tabOverview: 'સારાંશ', tabEligibility: 'લાયકાત', tabPattern: 'પેટર્ન', tabSyllabus: 'સિલેબસ', tabSalary: 'પગાર અને ભથ્થાં', tabDates: 'મહત્વની તારીખો', tabApply: 'અરજી કેવી રીતે કરવી',
          verifyNote: 'નવીનતમ વિગતો સત્તાવાર જાહેરાતમાં ચકાસો.',
          chkTitle: 'દસ્તાવેજ ચેકલિસ્ટ', chkSub: 'તમારા બ્રાઉઝરમાં આપમેળે સેવ થાય છે.',
          chkGroups: [
            { name: 'ઓળખ અને ફોટો', items: ['પાસપોર્ટ ફોટો', 'કાળી શાહીની સહી સ્કેન', 'આધાર / પાન / વોટર આઈડી', 'ડાબા અંગૂઠાનું નિશાન'] },
            { name: 'શૈક્ષણિક પ્રમાણપત્રો', items: ['ધોરણ 10 માર્કશીટ', 'ધોરણ 12 / ITI / ડિપ્લોમા', 'ગ્રેજ્યુએશન ડિગ્રી'] },
            { name: 'કેટેગરી પ્રમાણપત્ર', items: ['જાતિ / EWS પ્રમાણપત્ર', 'PwBD / માજી સૈનિક પ્રમાણપત્ર', 'રહેઠાણ પ્રમાણપત્ર'] },
            { name: 'ડિજિટલ વિગતો', items: ['હસ્તલિખિત ઘોષણા (IBPS/SBI)', 'ઇમેઇલ અને મોબાઇલ નંબર', 'ડ્રાઇવિંગ લાઇસન્સ (જરૂર મુજબ)'] }
          ],
          cutTitle: 'કટઓફ વિઝ્યુઅલાઇઝર', cutSub: 'કેટેગરી મુજબ અંદાજિત કટઓફ સ્કોર.',
          cutSelectLbl: 'પરીક્ષા પસંદ કરો', cutDisclaimer: '* માત્ર અંદાજિત માહિતી.',
          faqTitle: 'વારંવાર પૂછાતા પ્રશ્નો', faqSub: 'લાયકાત, છૂટછાટ અને દસ્તાવેજો અંગેના જવાબો.',
          faqs: [
            { q: 'ધોરણ 10 કે 12 પછી કઈ પરીક્ષા આપી શકાય?', a: '10th: RRB Group D, GDS, SSC MTS, GD. 12th: NTPC UG, CHSL, Stenographer, Postman.' },
            { q: 'OBC, SC, ST અને PwBD ને કેટલી છૂટ મળે?', a: 'OBC +3, SC/ST +5, PwBD +10 વર્ષ.' },
            { q: 'શું આ ટૂલ્સ મફત છે?', a: 'હા, બધું જ સંપૂર્ણ મફત છે.' },
            { q: 'એકસાથે કેટલી પરીક્ષાની તુલના કરી શકાય?', a: '4 પરીક્ષાઓની તુલના કરી શકાય છે.' },
            { q: 'ફોર્મ રિજેક્ટ ન થાય તે માટે શું રાખવું?', a: 'સ્પષ્ટ ફોટો, સહી અને માન્ય ઓળખપત્ર તૈયાર રાખો.' },
            { q: 'શું તારીખો અને કટઓફ અંતિમ છે?', a: 'ના, સત્તાવાર વેબસાઇટ પરથી ચકાસો.' }
          ],
          ftBoards: 'બોર્ડ', ftTools: 'ટૂલ્સ', ftLangs: 'ભાષાઓ', ftPolicies: 'નીતિઓ',
          polAbout: 'અમારા વિશે', polContact: 'સંપર્ક', polPrivacy: 'ગોપનીયતા નીતિ', polEditorial: 'સંપાદકીય નીતિ', polDisclaimer: 'અસ્વીકરણ',
          footerDisclaimer: 'અસ્વીકરણ: ExamDesk India સ્વતંત્ર શૈક્ષણિક માર્ગદર્શિકા છે. સત્તાવાર જાહેરાત ચકાસો.',
          footerCopy: '© 2026 ExamDesk India.',
          toastLang: 'ભાષા બદલાઈ:',
          gtBanner: 'નેટિવ UI ચાલુ છે. વિગતવાર સિલેબસ માટે Google Translate વાપરવું છે?',
          gtBtn: 'Google Translate દ્વારા અનુવાદ કરો'
        },
        ml: {
          brandTag: 'സർക്കാർ പരീക്ഷാ വിവര പോർട്ടൽ',
          navHome: 'ഹോം', navUpdates: 'അപ്‌ഡേറ്റുകൾ', navExams: 'പരീക്ഷകൾ', navEligibility: 'യോഗ്യത', navCompare: 'താരതമ്യം', navChecklist: 'രേഖകൾ', navCutoffs: 'കട്ട്ഓഫ്',
          adZonesLabel: 'പരസ്യ മേഖല', adLabel: 'പരസ്യം',
          heroBadgePrefix: 'ഔദ്യോഗിക പാറ്റേൺ ഗൈഡ്',
          heroTitle: 'പ്രധാന RRB, ഇന്ത്യ പോസ്റ്റ്, SSC, IBPS & SBI പരീക്ഷകൾ — ഒരിടത്ത്',
          heroSub: 'നിങ്ങളുടെ യോഗ്യത ഉടൻ പരിശോധിക്കുക, 4 പരീക്ഷകൾ താരതമ്യം ചെയ്യുക, സിലബസും കട്ട്ഓഫും 7 ഭാഷകളിൽ കാണുക.',
          searchPh: 'പരീക്ഷ, ബോർഡ് അല്ലെങ്കിൽ യോഗ്യത തിരയുക (NTPC, GDS, 10th, CGL)...',
          searchBtn: 'തിരയുക', noResults: 'പരീക്ഷകൾ ഒന്നും കണ്ടെത്തിയില്ല.',
          statExams: 'ആകെ പരീക്ഷകൾ', statBoards: 'ബോർഡുകൾ', statLangs: 'ഇന്ത്യൻ ഭാഷകൾ', statUpdated: 'അവസാന അപ്‌ഡേറ്റ്',
          updTitle: 'പുതിയ അപ്‌ഡേറ്റുകളും അറിയിപ്പുകളും', updSub: 'portal_data.json വഴി നേരിട്ട് അപ്‌ഡേറ്റ് ചെയ്യുന്ന വിവരങ്ങൾ.',
          updAll: 'എല്ലാം', updEmpty: 'ഈ ഫിൽട്ടറിൽ അപ്‌ഡേറ്റുകൾ ഇല്ല.',
          lblStatus: 'നില', lblVacancies: 'ഒഴിവുകൾ', lblAppWindow: 'അപേക്ഷാ സമയം', lblExamDate: 'പരീക്ഷാ തീയതി', lblLastUpdated: 'അപ്‌ഡേറ്റ്', lblDeadline: 'അവസാന തീയതി',
          dirTitle: 'പരീക്ഷാ ഡയറക്ടറി', dirSub: 'ബോർഡ്, യോഗ്യത അല്ലെങ്കിൽ ശമ്പളം അനുസരിച്ച് ഫിൽട്ടർ ചെയ്യുക.',
          showingLabel: 'കാണിക്കുന്നത്', qualFilterLabel: 'യോഗ്യത:', allOpt: 'എല്ലാം', allExams: 'എല്ലാ പരീക്ഷകളും',
          q10: '10-ാം ക്ലാസ് (SSLC)', q12: 'പ്ലസ് ടു (12th)', qIti: 'ITI / ഡിപ്ലോമ', qGrad: 'ബിരുദം', qSpec: 'എഞ്ചിനീയറിംഗ് / സ്പെഷ്യലിസ്റ്റ്',
          sortLabel: 'ക്രമം:', sortPopular: 'പ്രശസ്തമായവ', sortPay: 'ശമ്പളം (ഉയർന്നത് → കുറഞ്ഞത്)', sortQual: 'യോഗ്യത', resetBtn: 'റീസെറ്റ്',
          lblQual: 'യോഗ്യത', lblAge: 'പ്രായപരിധി', lblPay: 'ശമ്പള സ്കെയിൽ', lblFreq: 'ആവർത്തനം', lblMode: 'തിരഞ്ഞെടുപ്പ് രീതി', lblFee: 'അപേക്ഷാ ഫീസ്', lblCycle: 'അടുത്ത സൈക്കിൾ',
          officialSite: 'ഔദ്യോഗിക സൈറ്റ്', viewDetails: 'വിശദാംശങ്ങൾ', compare: 'താരതമ്യം', added: 'ചേർത്തു',
          freqAnnual: 'വാർഷികം', freqCycle: 'സൈക്കിൾ അടിസ്ഥാനം', freqNotif: 'വിജ്ഞാപന അടിസ്ഥാനം',
          eligTag: 'യോഗ്യതാ പരിശോധന', eligTitle: 'ഉടൻ പരീക്ഷാ യോഗ്യത പരിശോധിക്കുക',
          eligSub: 'നിങ്ങളുടെ വിദ്യാഭ്യാസ യോഗ്യത, പ്രായം, കാറ്റഗറി എന്നിവ നൽകി യോഗ്യമായ പരീക്ഷകൾ കണ്ടെത്തുക.',
          eligQualLbl: 'വിദ്യാഭ്യാസ യോഗ്യത', eligAgeLbl: 'നിങ്ങളുടെ പ്രായം', eligCatLbl: 'സംവരണ വിഭാഗം', eligSectorLbl: 'മേഖല',
          secAll: 'എല്ലാ മേഖലകളും', secRrb: 'റെയിൽവേ (RRB)', secPost: 'തപാൽ (India Post)', secSsc: 'SSC', secBank: 'ബാങ്കിംഗ് (IBPS & SBI)',
          eligBtn: 'പരിശോധിക്കുക', eligNote: '* സൂചനാ പ്രായപരിധി ഇളവ് (OBC +3, SC/ST +5, PwBD +10 വർഷം). ഔദ്യോഗിക വിജ്ഞാപനം പരിശോധിക്കുക.',
          eligMatched: 'യോഗ്യമായ പരീക്ഷകൾ', eligNone: 'പൊരുത്തമുള്ള പരീക്ഷകൾ ഇല്ല.',
          cmpTitle: 'താരതമ്യ പട്ടിക', cmpSub: 'ഒരേ സമയം 4 പരീക്ഷകൾ വരെ താരതമ്യം ചെയ്യുക.',
          cmpSlotPh: '— പരീക്ഷ തിരഞ്ഞെടുക്കുക —', cmpParam: 'ഘടകം', printBtn: 'പ്രിന്റ്', clearBtn: 'മായ്ക്കുക',
          cmpRows: ['ബോർഡ്', 'നില', 'യോഗ്യത', 'പ്രായപരിധി (UR)', 'ഇളവ്', 'ശമ്പളം', 'ഘട്ടങ്ങൾ', 'ഫീസ്', 'പരീക്ഷാ തീയതി / സൈക്കിൾ', 'ഔദ്യോഗിക വെബ്സൈറ്റ്'],
          tabOverview: 'സംഗ്രഹം', tabEligibility: 'യോഗ്യത', tabPattern: 'പാറ്റേൺ', tabSyllabus: 'സിലബസ്', tabSalary: 'ശമ്പളം & ആനുകൂല്യങ്ങൾ', tabDates: 'തീയതികൾ', tabApply: 'അപേക്ഷിക്കേണ്ട വിധം',
          verifyNote: 'ഏറ്റവും പുതിയ വിവരങ്ങൾ ഔദ്യോഗിക വിജ്ഞാപനത്തിൽ പരിശോധിക്കുക.',
          chkTitle: 'രേഖകളുടെ ചെക്ക്ലിസ്റ്റ്', chkSub: 'നിങ്ങളുടെ ബ്രൗസറിൽ തനിയെ സേവ് ആകും.',
          chkGroups: [
            { name: 'തിരിച്ചറിയൽ & ഫോട്ടോ', items: ['പാസ്പോർട്ട് സൈസ് ഫോട്ടോ', 'വ്യക്തമായ ഒപ്പ് സ്കാൻ', 'ആധാർ / പാൻ / വോട്ടർ ഐഡി', 'ഇടത് തള്ളവിരൽ അടയാളം'] },
            { name: 'വിദ്യാഭ്യാസ സർട്ടിഫിക്കറ്റുകൾ', items: ['SSLC സർട്ടിഫിക്കറ്റ്', 'പ്ലസ് ടു / ITI / ഡിപ്ലോമ', 'ബിരുദ സർട്ടിഫിക്കറ്റ്'] },
            { name: 'സംവരണ രേഖകൾ', items: ['ജാതി / EWS സർട്ടിഫിക്കറ്റ്', 'PwBD / വിമുക്തഭട സർട്ടിഫിക്കറ്റ്', 'സ്ഥിരതാമസ സർട്ടിഫിക്കറ്റ്'] },
            { name: 'ഡിജിറ്റൽ ആവശ്യങ്ങൾ', items: ['കൈയെഴുത്ത് ഡിക്ലറേഷൻ (IBPS/SBI)', 'ഇമെയിലും മൊബൈൽ നമ്പറും', 'ഡ്രൈവിംഗ് ലൈസൻസ് (ആവശ്യമെങ്കിൽ)'] }
          ],
          cutTitle: 'കട്ട്ഓഫ് വിഷ്വലൈസർ', cutSub: 'വിഭാഗം തിരിച്ചുള്ള സൂചനാ കട്ട്ഓഫ് സ്കോറുകൾ.',
          cutSelectLbl: 'പരീക്ഷ തിരഞ്ഞെടുക്കുക', cutDisclaimer: '* സൂചനാ കണക്കുകൾ മാത്രം.',
          faqTitle: 'പതിവ് ചോദ്യങ്ങൾ', faqSub: 'യോഗ്യത, പ്രായ ഇളവ്, രേഖകൾ എന്നിവയെക്കുറിച്ചുള്ള ഉത്തരങ്ങൾ.',
          faqs: [
            { q: 'SSLC അല്ലെങ്കിൽ പ്ലസ് ടുവിന് ശേഷം ഏതൊക്കെ പരീക്ഷകൾ എഴുതാം?', a: 'SSLC: RRB Group D, GDS, SSC MTS, GD. പ്ലസ് ടു: NTPC UG, CHSL, Stenographer, Postman.' },
            { q: 'OBC, SC, ST & PwBD പ്രായപരിധി ഇളവ് എത്രയാണ്?', a: 'OBC +3, SC/ST +5, PwBD +10 വർഷം.' },
            { q: 'ഈ ടൂളുകൾ സൗജന്യമാണോ?', a: 'അതെ, പൂർണ്ണമായും സൗജന്യമാണ്.' },
            { q: 'ഒരേ സമയം എത്ര പരീക്ഷകൾ താരതമ്യം ചെയ്യാം?', a: '4 പരീക്ഷകൾ വരെ താരതമ്യം ചെയ്യാം.' },
            { q: 'അപേക്ഷ നിരസിക്കപ്പെടാതിരിക്കാൻ എന്തൊക്കെ ശ്രദ്ധിക്കണം?', a: 'വ്യക്തമായ ഫോട്ടോ, ഒപ്പ്, ശരിയായ സർട്ടിഫിക്കറ്റുകൾ കരുതുക.' },
            { q: 'ഇവിടെയുള്ള തീയതികളും കട്ട്ഓഫും അന്തിമമാണോ?', a: 'അല്ല, ഔദ്യോഗിക വെബ്സൈറ്റ് പരിശോധിക്കുക.' }
          ],
          ftBoards: 'ബോർഡുകൾ', ftTools: 'ടൂളുകൾ', ftLangs: 'ഭാഷകൾ', ftPolicies: 'നയങ്ങൾ',
          polAbout: 'ഞങ്ങളെക്കുറിച്ച്', polContact: 'ബന്ധപ്പെടുക', polPrivacy: 'സ്വകാര്യതാ നയം', polEditorial: 'എഡിറ്റോറിയൽ നയം', polDisclaimer: 'നിരാകരണം',
          footerDisclaimer: 'നിരാകരണം: ExamDesk India ഒരു സ്വതന്ത്ര വിദ്യാഭ്യാസ ഗൈഡ് ആണ്. അപേക്ഷിക്കുന്നതിന് മുമ്പ് ഔദ്യോഗിക വിജ്ഞാപനം പരിശോധിക്കുക.',
          footerCopy: '© 2026 ExamDesk India.',
          toastLang: 'ഭാഷ മാറ്റി:',
          gtBanner: 'നേറ്റീവ് UI സജീവമാണ്. സിലബസ് Google Translate വഴി വിവർത്തനം ചെയ്യണോ?',
          gtBtn: 'Google Translate വഴി വിവർത്തനം ചെയ്യുക'
        }
      };

  let CONFIG = {};
  let EXAMS = [];
  let UPDATES = [];
  let CUTOFFS = {};
  let adInitialized = false;

  const ROOT = document.body.dataset.root || './';
  const PAGE = document.body.dataset.page || 'home';
  const QUAL_RANK = { '10': 1, '12': 2, 'iti': 3, 'grad': 4, 'spec': 5 };
  const BOARD_BADGE = {
    'RRB': 'bg-indigo-50 text-indigo-800 border-indigo-200',
    'India Post': 'bg-rose-50 text-rose-800 border-rose-200',
    'SSC': 'bg-blue-50 text-blue-800 border-blue-200',
    'IBPS': 'bg-emerald-50 text-emerald-800 border-emerald-200',
    'SBI': 'bg-sky-50 text-sky-800 border-sky-200'
  };
  const STATUS_BADGE = {
    'Open': 'bg-emerald-100 text-emerald-800 border-emerald-300',
    'Ongoing': 'bg-amber-100 text-amber-800 border-amber-300',
    'Upcoming': 'bg-sky-100 text-sky-800 border-sky-300',
    'Result Out': 'bg-purple-100 text-purple-800 border-purple-300',
    'Awaited': 'bg-slate-100 text-slate-700 border-slate-300',
    'Completed': 'bg-slate-100 text-slate-600 border-slate-200',
    'Closed': 'bg-rose-50 text-rose-700 border-rose-200'
  };

  function loadLS(k, fb) { try { const v = localStorage.getItem(k); return v ? JSON.parse(v) : fb; } catch (e) { return fb; } }
  function saveLS(k, v) { try { localStorage.setItem(k, JSON.stringify(v)); } catch (e) {} }
  function esc(s) {
    return String(s == null ? '' : s)
      .replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;')
      .replace(/"/g, '&quot;').replace(/'/g, '&#39;');
  }
  function safeUrl(u) { const s = String(u || '').trim(); return /^https?:\/\//i.test(s) ? s : '#'; }
  function boardClass(b) { return BOARD_BADGE[b] || 'bg-slate-100 text-slate-700 border-slate-200'; }
  function statusClass(s) { return STATUS_BADGE[s] || 'bg-slate-100 text-slate-700 border-slate-200'; }
  function examHref(id) { return ROOT + 'exams/' + encodeURIComponent(id) + '.html'; }

  const state = {
    lang: 'en',
    board: 'ALL',
    qual: 'all',
    updStatus: 'ALL',
    updBoard: 'ALL',
    sort: 'popular',
    search: '',
    compare: loadLS('examdesk_compare', ['ssc-cgl', 'rrb-ntpc', 'ibps-po', '']),
    checked: loadLS('examdesk_chk', [])
  };

  function t(key) { return (I18N[state.lang] && I18N[state.lang][key]) || I18N.en[key] || key; }
  function getUniqueBoards() {
    const out = [];
    EXAMS.forEach(e => { if (e.board && !out.includes(e.board)) out.push(e.board); });
    return out;
  }

  let toastTimer = null;
  function showToast(msg) {
    const el = document.getElementById('toast');
    if (!el) return;
    el.textContent = msg;
    el.classList.remove('hidden', 'toast-anim');
    void el.offsetWidth;
    el.classList.add('toast-anim');
    clearTimeout(toastTimer);
    toastTimer = setTimeout(() => el.classList.add('hidden'), 2600);
  }

  async function loadPortalData() {
    let payload = null;
    if (window.location.protocol === 'http:' || window.location.protocol === 'https:') {
      try {
        const resp = await fetch(ROOT + 'portal_data.json?v=' + Date.now(), { cache: 'no-store' });
        if (resp.ok) payload = await resp.json();
      } catch (e) { console.warn('Falling back to embedded snapshot:', e); }
    }
    if (!payload) {
      try {
        const el = document.getElementById('portal-data-embedded');
        if (el && el.textContent.trim()) payload = JSON.parse(el.textContent);
      } catch (e) { console.error('Embedded JSON parse error:', e); }
    }
    payload = payload || {};
    CONFIG = payload.config || {};
    EXAMS = Array.isArray(payload.exams) ? payload.exams : [];
    UPDATES = Array.isArray(payload.updates) ? payload.updates : [];
    CUTOFFS = payload.cutoffs || {};

    // Read ?ids= on compare page if supplied
    try {
      const qsIds = new URLSearchParams(window.location.search).get('ids');
      if (PAGE === 'compare' && qsIds) {
        const arr = qsIds.split(',').map(s => s.trim()).filter(id => EXAMS.some(e => e.id === id)).slice(0, 4);
        while (arr.length < 4) arr.push('');
        state.compare = arr;
        saveLS('examdesk_compare', state.compare);
      }
    } catch (e) {}

    // Sanitize compare list against current exams
    if (!Array.isArray(state.compare) || state.compare.length !== 4) {
      state.compare = Array.isArray(CONFIG.defaultCompare) && CONFIG.defaultCompare.length === 4
        ? CONFIG.defaultCompare.slice()
        : ['ssc-cgl', 'rrb-ntpc', 'ibps-po', ''];
    }
    state.compare = state.compare.map(id => (id && EXAMS.some(e => e.id === id)) ? id : '');
    updateCmpBadges();
    initManualAdSlotsOnce();
  }

  function initManualAdSlotsOnce() {
    if (adInitialized || PAGE === '404') return;
    const ads = CONFIG.adsense || {};
    if (!ads.enabled || !ads.clientId || !ads.slots) return;
    const map = [
      ['adSlotTop', ads.slots.top],
      ['adSlotMid', ads.slots.mid],
      ['adSlotBottom', ads.slots.bottom]
    ];
    map.forEach(([id, slotId]) => {
      if (!slotId || !/^\d+$/.test(String(slotId).trim())) return;
      const wrap = document.getElementById(id);
      if (!wrap) return;
      const live = wrap.querySelector('.ad-live-wrap');
      const quiet = wrap.querySelector('.ad-quiet');
      if (!live) return;
      if (quiet) quiet.style.display = 'none';
      const ins = document.createElement('ins');
      ins.className = 'adsbygoogle';
      ins.style.display = 'block';
      ins.setAttribute('data-ad-client', ads.clientId);
      ins.setAttribute('data-ad-slot', String(slotId).trim());
      ins.setAttribute('data-ad-format', 'auto');
      ins.setAttribute('data-full-width-responsive', 'true');
      live.innerHTML = '';
      live.appendChild(ins);
      try { (window.adsbygoogle = window.adsbygoogle || []).push({}); } catch (e) {}
    });
    adInitialized = true;
  }

  function updateCmpBadges() {
    const cnt = state.compare.filter(id => id && EXAMS.some(e => e.id === id)).length;
    document.querySelectorAll('[data-cmp-badge]').forEach(el => { el.textContent = cnt; });
    document.querySelectorAll('[data-cmp-toggle]').forEach(btn => {
      const id = btn.dataset.cmpToggle;
      const active = state.compare.includes(id);
      btn.textContent = active ? ('✓ ' + t('added')) : ('+ ' + t('compare'));
      if (active) {
        btn.classList.add('bg-[#0F2942]', 'text-white', 'border-[#0F2942]');
        btn.classList.remove('bg-white', 'text-slate-700', 'border-slate-300');
      } else {
        btn.classList.remove('bg-[#0F2942]', 'text-white', 'border-[#0F2942]');
        btn.classList.add('bg-white', 'text-slate-700', 'border-slate-300');
      }
    });
  }

  function toggleCompare(id, toastOnAdd) {
    if (!id || !EXAMS.some(e => e.id === id)) return;
    const idx = state.compare.indexOf(id);
    if (idx >= 0) {
      state.compare[idx] = '';
      if (toastOnAdd) showToast('Removed from comparison.');
    } else {
      const empty = state.compare.indexOf('');
      if (empty >= 0) state.compare[empty] = id;
      else state.compare[3] = id;
      if (toastOnAdd) showToast('Added! Open Compare page to view side by side.');
    }
    saveLS('examdesk_compare', state.compare);
    updateCmpBadges();
    if (PAGE === 'compare') { renderCompareSelects(); renderCompareTable(); }
    if (PAGE === 'exams') { renderExamGrid(); }
  }

  /* ---------------------------------------------------------------
     MULTI-LANGUAGE ENGINE (persists across all pages)
  --------------------------------------------------------------- */
  function applyLanguage(lang, showMsg) {
    if (!I18N[lang]) lang = 'en';
    state.lang = lang;
    document.documentElement.setAttribute('lang', lang);
    const sel = document.getElementById('langSelect');
    if (sel) sel.value = lang;
    saveLS('examdesk_lang', lang);
    try {
      const url = new URL(window.location.href);
      url.searchParams.set('lang', lang);
      history.replaceState(null, '', url.toString());
    } catch (e) {}

    document.querySelectorAll('[data-i18n]').forEach(el => {
      const val = t(el.getAttribute('data-i18n'));
      if (typeof val === 'string') el.textContent = val;
    });
    const hs = document.getElementById('heroSearch');
    if (hs) hs.placeholder = t('searchPh');

    const banner = document.getElementById('langBanner');
    if (banner) {
      if (lang !== 'en') {
        const bt = document.getElementById('langBannerText');
        const gb = document.getElementById('loadGoogleTranslateBtn');
        if (bt) bt.textContent = t('gtBanner');
        if (gb) gb.textContent = t('gtBtn');
        banner.classList.remove('hidden');
      } else {
        banner.classList.add('hidden');
      }
    }

    if (PAGE === 'updates') renderUpdatesPage();
    if (PAGE === 'exams') { renderBoardPills(); renderExamGrid(); }
    if (PAGE === 'compare') { renderCompareSelects(); renderCompareTable(); }
    if (PAGE === 'checklist') renderChecklist();
    if (PAGE === 'cutoffs') renderCutoffVisualizer();
    if (PAGE === 'home') { renderHomeFaqs(); }
    updateCmpBadges();

    if (showMsg) showToast(`${t('toastLang')} ${LANG_NAMES[lang]}`);
  }

  window.googleTranslateElementInit = function () {
    if (window.google && window.google.translate) {
      new window.google.translate.TranslateElement({
        pageLanguage: 'en',
        includedLanguages: 'hi,bn,te,ta,gu,ml',
        autoDisplay: false
      }, 'google_translate_element');
    }
  };
  function triggerGoogleTranslate() {
    const div = document.getElementById('google_translate_element');
    if (!div) return;
    div.classList.remove('hidden');
    if (!document.getElementById('gtScript')) {
      const s = document.createElement('script');
      s.id = 'gtScript';
      s.src = 'https://translate.google.com/translate_a/element.js?cb=googleTranslateElementInit';
      document.body.appendChild(s);
      showToast('Loading Google Translate widget...');
    }
  }

  /* ---------------------------------------------------------------
     SEARCH AUTOCOMPLETE (navigates directly to exams/<id>.html)
  --------------------------------------------------------------- */
  function initSearch() {
    const inp = document.getElementById('heroSearch');
    const dd = document.getElementById('searchDropdown');
    const btn = document.getElementById('heroSearchBtn');
    if (!inp) return;

    function runSearch() {
      const q = inp.value.trim();
      if (PAGE === 'exams') {
        state.search = q;
        if (dd) dd.classList.add('hidden');
        renderExamGrid();
      } else {
        window.location.href = ROOT + 'exams.html' + (q ? '?q=' + encodeURIComponent(q) : '');
      }
    }

    function showDD() {
      if (!dd) return;
      const q = inp.value.trim().toLowerCase();
      if (!q) {
        dd.classList.add('hidden');
        if (PAGE === 'exams' && state.search) { state.search = ''; renderExamGrid(); }
        return;
      }
      const hits = EXAMS.filter(e => `${e.name} ${e.acronym} ${e.board} ${t(e.qKey || 'qGrad')}`.toLowerCase().includes(q)).slice(0, 6);
      dd.innerHTML = hits.length === 0
        ? `<div class="p-4 text-xs text-slate-500">${esc(t('noResults'))}</div>`
        : hits.map(e => `
            <a href="${examHref(e.id)}" class="w-full px-4 py-2.5 text-left hover:bg-amber-50 flex items-center justify-between border-b border-slate-100 last:border-0">
              <div>
                <div class="font-bold text-xs sm:text-sm text-[#0F2942]">${esc(e.name)}</div>
                <div class="text-[11px] text-slate-500">${esc(t(e.qKey || 'qGrad'))} • ${esc(e.payLabel)}</div>
              </div>
              <span class="px-2 py-0.5 rounded text-[10px] font-bold border ${boardClass(e.board)}">${esc(e.board)}</span>
            </a>`).join('');
      dd.classList.remove('hidden');
    }

    inp.addEventListener('input', showDD);
    inp.addEventListener('keydown', e => { if (e.key === 'Enter') { e.preventDefault(); runSearch(); } });
    if (btn) btn.addEventListener('click', runSearch);
    document.addEventListener('click', e => { if (dd && !inp.contains(e.target) && !dd.contains(e.target)) dd.classList.add('hidden'); });
  }

  /* ---------------------------------------------------------------
     PAGE: UPDATES
  --------------------------------------------------------------- */
  function renderUpdatesPage() {
    const statusPills = document.getElementById('updateStatusPills');
    const boardPills = document.getElementById('updateBoardPills');
    const grid = document.getElementById('updatesGrid');
    if (!grid) return;

    if (statusPills) {
      const sts = ['ALL'];
      UPDATES.forEach(u => { if (u.status && !sts.includes(u.status)) sts.push(u.status); });
      statusPills.innerHTML = sts.map(s => {
        const act = state.updStatus === s;
        return `<button type="button" data-ust="${esc(s)}" class="shrink-0 px-3 py-1.5 rounded-full text-xs font-bold border cursor-pointer ${act ? 'bg-[#0F2942] text-white border-[#0F2942]' : 'bg-white text-slate-600 border-slate-200 hover:bg-slate-50'}">${esc(s === 'ALL' ? t('updAll') : s)}</button>`;
      }).join('');
      statusPills.querySelectorAll('[data-ust]').forEach(b => b.addEventListener('click', () => { state.updStatus = b.dataset.ust; renderUpdatesPage(); }));
    }

    if (boardPills) {
      const brds = ['ALL'].concat(getUniqueBoards());
      boardPills.innerHTML = brds.map(b => {
        const act = state.updBoard === b;
        return `<button type="button" data-ubd="${esc(b)}" class="shrink-0 px-3 py-1 rounded-lg text-xs font-semibold border cursor-pointer ${act ? 'bg-[#D97706] text-white border-[#D97706]' : 'bg-slate-50 text-slate-700 border-slate-200 hover:bg-slate-100'}">${esc(b === 'ALL' ? t('allOpt') : b)}</button>`;
      }).join('');
      boardPills.querySelectorAll('[data-ubd]').forEach(b => b.addEventListener('click', () => { state.updBoard = b.dataset.ubd; renderUpdatesPage(); }));
    }

    const list = UPDATES
      .filter(u => (state.updStatus === 'ALL' || u.status === state.updStatus) && (state.updBoard === 'ALL' || u.board === state.updBoard))
      .slice()
      .sort((a, b) => String(b.datePosted || '').localeCompare(String(a.datePosted || '')));

    const countEl = document.getElementById('updateCount');
    if (countEl) countEl.textContent = list.length;

    if (list.length === 0) {
      grid.innerHTML = `<div class="col-span-full bg-white rounded-2xl border border-dashed border-slate-300 p-8 text-center text-sm text-slate-500">${esc(t('updEmpty'))}</div>`;
      return;
    }

    grid.innerHTML = list.map(u => {
      const hasExam = u.examId && EXAMS.some(e => e.id === u.examId);
      return `
        <article class="bg-white rounded-2xl border border-slate-200 hover:border-[#D97706] p-5 flex flex-col gap-2.5 transition shadow-xs">
          <div class="flex items-center justify-between gap-2">
            <span class="px-2 py-0.5 rounded text-[10px] font-bold border ${boardClass(u.board)}">${esc(u.board)}</span>
            <span class="px-2 py-0.5 rounded-full text-[10px] font-bold border ${statusClass(u.status)}">${esc(u.status)}</span>
          </div>
          <h3 class="font-display font-bold text-base text-[#0F2942] leading-snug">${esc(u.title)}</h3>
          <p class="text-xs text-slate-600 leading-relaxed">${esc(u.summary || '')}</p>
          <div class="text-xs text-slate-500 space-y-1 mt-auto pt-3 border-t border-slate-100">
            ${u.examDate ? `<div><strong>${t('lblExamDate')}:</strong> ${esc(u.examDate)}</div>` : ''}
            ${u.deadline ? `<div><strong>${t('lblDeadline')}:</strong> ${esc(u.deadline)}</div>` : ''}
            ${u.vacancies ? `<div><strong>${t('lblVacancies')}:</strong> ${esc(u.vacancies)}</div>` : ''}
          </div>
          <div class="flex items-center justify-between gap-2 pt-2">
            ${hasExam ? `<a href="${examHref(u.examId)}" class="text-xs font-bold text-[#D97706] hover:underline">${t('viewDetails')} →</a>` : '<span></span>'}
            <a href="${safeUrl(u.url)}" target="_blank" rel="noopener noreferrer" class="text-xs font-bold text-[#059669] hover:underline">${t('officialSite')} ↗</a>
          </div>
        </article>`;
    }).join('');
  }

  /* ---------------------------------------------------------------
     PAGE: EXAMS DIRECTORY
  --------------------------------------------------------------- */
  function renderBoardPills() {
    const wrap = document.getElementById('boardPills');
    if (!wrap) return;
    const items = [['ALL', t('allExams'), EXAMS.length]];
    getUniqueBoards().forEach(b => items.push([b, b === 'RRB' ? 'RRB (Railways)' : b, EXAMS.filter(e => e.board === b).length]));
    wrap.innerHTML = items.map(([val, lbl, cnt]) => {
      const act = state.board === val;
      return `<button type="button" data-bp="${esc(val)}" class="shrink-0 px-3.5 py-1.5 rounded-full text-xs font-bold border transition cursor-pointer ${act ? 'bg-[#0F2942] text-white border-[#0F2942]' : 'bg-slate-50 text-slate-700 border-slate-200 hover:bg-slate-100'}">${esc(lbl)} <span class="ml-1 text-[10px] opacity-75">(${cnt})</span></button>`;
    }).join('');
    wrap.querySelectorAll('[data-bp]').forEach(b => b.addEventListener('click', () => { state.board = b.dataset.bp; renderBoardPills(); renderExamGrid(); }));
  }

  function renderExamGrid() {
    const grid = document.getElementById('examGrid');
    if (!grid) return;
    const q = state.search.trim().toLowerCase();
    const list = EXAMS.filter(e => {
      if (state.board !== 'ALL' && e.board !== state.board) return false;
      if (state.qual !== 'all' && e.qual !== state.qual) return false;
      if (q && !`${e.name} ${e.acronym} ${e.board} ${e.overview} ${e.status || ''}`.toLowerCase().includes(q)) return false;
      return true;
    }).sort((a, b) => {
      if (state.sort === 'pay') return (b.pay || 0) - (a.pay || 0);
      if (state.sort === 'qual') return (QUAL_RANK[a.qual] || 9) - (QUAL_RANK[b.qual] || 9);
      return (b.pop || 0) - (a.pop || 0);
    });

    const cnt = document.getElementById('examCount');
    const tot = document.getElementById('examTotal');
    if (cnt) cnt.textContent = list.length;
    if (tot) tot.textContent = EXAMS.length;

    if (list.length === 0) {
      grid.innerHTML = `<div class="col-span-full bg-white rounded-2xl border border-dashed border-slate-300 p-10 text-center text-sm text-slate-500">${esc(t('noResults'))}</div>`;
      return;
    }

    grid.innerHTML = list.map(e => {
      const isCmp = state.compare.includes(e.id);
      return `
        <article class="bg-white rounded-2xl border border-slate-200 hover:border-[#D97706] hover:shadow-md transition p-5 flex flex-col">
          <div class="flex items-center justify-between gap-2 mb-2">
            <div class="flex items-center gap-1.5 flex-wrap">
              <span class="px-2 py-0.5 rounded text-[10px] font-bold border ${boardClass(e.board)}">${esc(e.board)}</span>
              ${e.status ? `<span class="px-2 py-0.5 rounded-full text-[10px] font-bold border ${statusClass(e.status)}">${esc(e.status)}</span>` : ''}
            </div>
            <span class="text-[10px] font-semibold text-emerald-700 bg-emerald-50 border border-emerald-200 px-2 py-0.5 rounded shrink-0">${esc(t(e.freqKey || 'freqAnnual'))}</span>
          </div>
          <h3 class="font-display font-bold text-[#0F2942] text-base leading-snug mb-1">
            <a href="${examHref(e.id)}" class="hover:text-[#D97706] transition">${esc(e.name)}</a>
          </h3>
          <p class="text-xs text-slate-500 line-clamp-2 mb-3">${esc(e.overview)}</p>
          <div class="grid grid-cols-2 gap-2 text-xs mb-3">
            <div class="bg-slate-50 rounded-lg p-2 border border-slate-100">
              <div class="text-[10px] text-slate-400 font-semibold">${t('lblQual')}</div>
              <div class="font-bold text-slate-800 truncate">${esc(t(e.qKey || 'qGrad'))}</div>
            </div>
            <div class="bg-slate-50 rounded-lg p-2 border border-slate-100">
              <div class="text-[10px] text-slate-400 font-semibold">${t('lblAge')}</div>
              <div class="font-bold text-slate-800">${esc(e.minAge)}–${esc(e.maxAge)} yrs</div>
            </div>
            <div class="bg-slate-50 rounded-lg p-2 border border-slate-100 col-span-2">
              <div class="text-[10px] text-slate-400 font-semibold">${t('lblPay')}</div>
              <div class="font-bold text-[#059669]">${esc(e.payLabel)}</div>
            </div>
          </div>
          <div class="text-[11px] text-slate-600 mb-3 truncate"><strong>${t('lblMode')}:</strong> ${esc(e.stages)}</div>
          <div class="mt-auto pt-3 border-t border-slate-100 flex items-center justify-between gap-2">
            <button type="button" data-cmp-toggle="${esc(e.id)}" class="px-2.5 py-1.5 rounded-lg text-[11px] font-bold border transition cursor-pointer ${isCmp ? 'bg-[#0F2942] text-white border-[#0F2942]' : 'bg-white text-slate-700 border-slate-300 hover:bg-slate-50'}">
              ${isCmp ? '✓ ' + t('added') : '+ ' + t('compare')}
            </button>
            <a href="${examHref(e.id)}" class="px-3 py-1.5 rounded-lg bg-[#D97706] hover:bg-amber-700 text-white text-[11px] font-bold transition">${t('viewDetails')} →</a>
          </div>
        </article>`;
    }).join('');

    grid.querySelectorAll('[data-cmp-toggle]').forEach(b => b.addEventListener('click', () => toggleCompare(b.dataset.cmpToggle, true)));
  }

  /* ---------------------------------------------------------------
     PAGE: ELIGIBILITY CHECKER
  --------------------------------------------------------------- */
  function runEligibility(ev) {
    ev.preventDefault();
    const q = document.getElementById('eligQual').value;
    const age = parseInt(document.getElementById('eligAge').value, 10) || 22;
    const cat = document.getElementById('eligCat').value;
    const sec = document.getElementById('eligSector').value;
    const relaxMap = { GEN: 0, EWS: 0, OBC: 3, SC: 5, ST: 5, PWBD: 10 };
    const relax = relaxMap[cat] || 0;

    const matches = EXAMS.filter(e => {
      if (sec === 'BANK' && !(e.board === 'IBPS' || e.board === 'SBI')) return false;
      if (sec !== 'ALL' && sec !== 'BANK' && e.board !== sec) return false;
      if ((QUAL_RANK[q] || 0) < (QUAL_RANK[e.qual] || 99)) return false;
      return age >= e.minAge && age <= (e.maxAge + relax);
    });

    document.getElementById('eligResultsArea').classList.remove('hidden');
    document.getElementById('eligSummaryTitle').textContent = `${t('eligMatched')}: ${matches.length} (${cat}${relax ? ' +' + relax + ' yrs' : ''})`;
    const grid = document.getElementById('eligResultsGrid');
    if (matches.length === 0) {
      grid.innerHTML = `<div class="col-span-full text-sm text-slate-500 bg-white rounded-xl p-6 text-center border border-slate-200">${esc(t('eligNone'))}</div>`;
      return;
    }
    grid.innerHTML = matches.map(e => `
      <div class="bg-white rounded-xl border border-emerald-200 p-4 flex items-start justify-between gap-2">
        <div>
          <span class="px-1.5 py-0.5 rounded text-[10px] font-bold border ${boardClass(e.board)}">${esc(e.board)}</span>
          <a href="${examHref(e.id)}" class="block font-bold text-sm text-[#0F2942] hover:text-[#D97706] mt-1">${esc(e.name)}</a>
          <div class="text-[11px] text-slate-500">${esc(e.payLabel)} • Max: ${e.maxAge + relax} yrs</div>
        </div>
        <a href="${examHref(e.id)}" class="px-2.5 py-1.5 rounded-lg bg-[#059669] hover:bg-emerald-700 text-white text-[11px] font-bold shrink-0">${t('viewDetails')}</a>
      </div>`).join('');
  }

  /* ---------------------------------------------------------------
     PAGE: COMPARE MATRIX
  --------------------------------------------------------------- */
  function renderCompareSelects() {
    const first = document.getElementById('cmpSlot0');
    if (!first) return;
    const opts = `<option value="">${esc(t('cmpSlotPh'))}</option>` + EXAMS.map(e => `<option value="${esc(e.id)}">[${esc(e.board)}] ${esc(e.name)}</option>`).join('');
    [0, 1, 2, 3].forEach(i => {
      const sel = document.getElementById('cmpSlot' + i);
      if (!sel) return;
      sel.innerHTML = opts;
      sel.value = (state.compare[i] && EXAMS.some(e => e.id === state.compare[i])) ? state.compare[i] : '';
    });
  }

  function renderCompareTable() {
    const thead = document.getElementById('cmpThead');
    const tbody = document.getElementById('cmpTbody');
    if (!thead || !tbody) return;
    const chosen = state.compare.map(id => EXAMS.find(e => e.id === id) || null);
    thead.innerHTML = `
      <tr class="bg-slate-100 border-b border-slate-200 text-xs">
        <th class="py-3 px-4 sticky-col border-r border-slate-200 text-[11px] font-bold uppercase text-slate-600">${esc(t('cmpParam'))}</th>
        ${chosen.map(e => `<th class="py-3 px-4 font-display font-bold text-[#0F2942] min-w-[170px]">${e ? `<a href="${examHref(e.id)}" class="hover:text-[#D97706] underline-offset-2 hover:underline">${esc(e.name)}</a>` : '<span class="text-slate-400 font-normal">—</span>'}</th>`).join('')}
      </tr>`;
    const labels = t('cmpRows');
    const getters = [
      e => esc(e.board),
      e => e.status ? `<span class="px-2 py-0.5 rounded-full text-[10px] font-bold border ${statusClass(e.status)}">${esc(e.status)}</span>` : '—',
      e => esc(t(e.qKey || 'qGrad')),
      e => `${esc(e.minAge)}–${esc(e.maxAge)} yrs`,
      e => esc(e.relax),
      e => `<strong class="text-[#059669]">${esc(e.payLabel)}</strong>`,
      e => esc(e.stages),
      e => esc(e.fee),
      e => esc(e.examDate || e.cycle || t(e.freqKey || 'freqAnnual')),
      e => `<a href="${safeUrl(e.url)}" target="_blank" rel="noopener noreferrer" class="text-blue-600 underline font-semibold">${esc(t('officialSite'))}</a> • <a href="${examHref(e.id)}" class="text-[#D97706] underline font-semibold">Guide</a>`
    ];
    tbody.innerHTML = labels.map((lbl, idx) => `
      <tr class="hover:bg-slate-50">
        <td class="py-3 px-4 sticky-col border-r border-slate-100 font-bold text-slate-600 text-xs">${esc(lbl)}</td>
        ${chosen.map(e => `<td class="py-3 px-4 text-slate-700">${e ? getters[idx](e) : '—'}</td>`).join('')}
      </tr>`).join('');
  }

  /* ---------------------------------------------------------------
     PAGE: CHECKLIST
  --------------------------------------------------------------- */
  function renderChecklist() {
    const wrap = document.getElementById('chkGroups');
    if (!wrap) return;
    const groups = t('chkGroups');
    let total = 0, done = 0;
    wrap.innerHTML = groups.map((g, gi) => {
      const itemsHtml = g.items.map((txt, ii) => {
        const key = `${gi}-${ii}`;
        total++;
        const isC = state.checked.includes(key);
        if (isC) done++;
        return `<label class="flex items-start gap-2.5 text-sm cursor-pointer p-2 rounded-lg hover:bg-slate-50"><input type="checkbox" data-ck="${key}" ${isC ? 'checked' : ''} class="mt-0.5 w-4 h-4 rounded text-[#059669] focus:ring-emerald-500" /><span class="${isC ? 'line-through text-slate-400' : 'text-slate-700'}">${esc(txt)}</span></label>`;
      }).join('');
      return `<div><div class="text-xs font-bold uppercase tracking-wider text-[#0F2942] mb-2 border-b border-slate-100 pb-1">${esc(g.name)}</div><div class="grid grid-cols-1 sm:grid-cols-2 gap-1.5">${itemsHtml}</div></div>`;
    }).join('');

    const pct = total ? Math.round((done / total) * 100) : 0;
    const pEl = document.getElementById('chkPercent');
    const bEl = document.getElementById('chkBar');
    if (pEl) pEl.textContent = `${pct}%`;
    if (bEl) bEl.style.width = `${pct}%`;
    wrap.querySelectorAll('[data-ck]').forEach(cb => cb.addEventListener('change', () => {
      const k = cb.dataset.ck;
      if (cb.checked && !state.checked.includes(k)) state.checked.push(k);
      if (!cb.checked) state.checked = state.checked.filter(x => x !== k);
      saveLS('examdesk_chk', state.checked);
      renderChecklist();
    }));
  }

  /* ---------------------------------------------------------------
     PAGE: CUTOFFS
  --------------------------------------------------------------- */
  function renderCutoffVisualizer() {
    const sel = document.getElementById('cutExamSelect');
    const wrap = document.getElementById('cutChartWrap');
    const leg = document.getElementById('cutLegend');
    if (!sel || !wrap) return;
    const keys = Object.keys(CUTOFFS);
    if (!keys.length) return;
    const cur = (sel.value && CUTOFFS[sel.value]) ? sel.value : (CUTOFFS[CONFIG.defaultCutoffExam] ? CONFIG.defaultCutoffExam : keys[0]);
    sel.innerHTML = keys.map(k => `<option value="${esc(k)}">${esc(CUTOFFS[k].label)}</option>`).join('');
    sel.value = cur;
    const d = CUTOFFS[cur];
    const maxV = Number(d.max) || 100;
    wrap.innerHTML = d.rows.map(([cat, lo, hi, col]) => {
      const left = Math.max(0, Math.min(100, (lo / maxV) * 100));
      const width = Math.max(6, Math.min(100 - left, ((hi - lo) / maxV) * 100));
      return `<div><div class="flex justify-between text-xs sm:text-sm font-bold text-slate-700 mb-1"><span>${esc(cat)}</span><span>~${lo}–${hi} / ${maxV}</span></div><div class="h-4 bg-slate-100 rounded-full relative overflow-hidden"><div class="absolute top-0 bottom-0 rounded-full transition-all duration-500" style="left:${left}%;width:${width}%;background:${esc(col)}"></div></div></div>`;
    }).join('');
    if (leg) leg.innerHTML = d.rows.map(([cat,,,col]) => `<span class="inline-flex items-center gap-1.5"><span class="w-2.5 h-2.5 rounded-full" style="background:${esc(col)}"></span>${esc(cat)}</span>`).join('');
  }

  /* ---------------------------------------------------------------
     HOME FAQs (only updates language when switched from English)
  --------------------------------------------------------------- */
  function renderHomeFaqs() {
    const el = document.getElementById('homeFaqList');
    if (!el || state.lang === 'en') return;
    el.innerHTML = t('faqs').map((f, i) => `
      <details class="group bg-white rounded-2xl border border-slate-200 overflow-hidden" ${i === 0 ? 'open' : ''}>
        <summary class="px-5 py-3.5 font-display font-bold text-sm text-[#0F2942] cursor-pointer flex items-center justify-between gap-3 list-none hover:bg-slate-50">
          <span>${esc(f.q)}</span><span class="text-slate-400 group-open:rotate-180 transition-transform shrink-0">▾</span>
        </summary>
        <div class="px-5 pb-4 pt-1 text-xs sm:text-sm text-slate-600 leading-relaxed border-t border-slate-100">${esc(f.a)}</div>
      </details>`).join('');
  }

  /* ---------------------------------------------------------------
     INIT
  --------------------------------------------------------------- */
  document.addEventListener('DOMContentLoaded', async () => {
    await loadPortalData();

    let startLang = loadLS('examdesk_lang', 'en');
    try {
      const urlLang = new URLSearchParams(window.location.search).get('lang');
      if (urlLang && I18N[urlLang]) startLang = urlLang;
    } catch (e) {}

    // URL query support on exams.html
    if (PAGE === 'exams') {
      try {
        const sp = new URLSearchParams(window.location.search);
        if (sp.get('board')) state.board = sp.get('board');
        if (sp.get('qual')) state.qual = sp.get('qual');
        if (sp.get('q')) {
          state.search = sp.get('q');
          const hi = document.getElementById('heroSearch');
          if (hi) hi.value = sp.get('q');
        }
      } catch (e) {}
    }

    applyLanguage(startLang, false);
    initSearch();

    // Header / Footer events
    const langSel = document.getElementById('langSelect');
    if (langSel) langSel.addEventListener('change', e => applyLanguage(e.target.value, true));
    document.querySelectorAll('[data-ft-lang]').forEach(b => b.addEventListener('click', () => {
      applyLanguage(b.dataset.ftLang, true);
      window.scrollTo({ top: 0, behavior: 'smooth' });
    }));
    const gtBtn = document.getElementById('loadGoogleTranslateBtn');
    if (gtBtn) gtBtn.addEventListener('click', triggerGoogleTranslate);
    const gtDis = document.getElementById('dismissLangBanner');
    if (gtDis) gtDis.addEventListener('click', () => document.getElementById('langBanner').classList.add('hidden'));

    const adBtn = document.getElementById('adZonesBtn');
    if (adBtn) adBtn.addEventListener('click', () => {
      document.body.classList.toggle('show-ad-zones');
      const on = document.body.classList.contains('show-ad-zones');
      const dot = document.getElementById('adDot');
      if (dot) dot.className = `w-2 h-2 rounded-full ${on ? 'bg-[#D97706]' : 'bg-slate-400'}`;
      showToast(on ? 'Ad Zones Blueprint: ON' : 'Ad Zones Blueprint: OFF');
    });

    // Global compare buttons (on exam detail & board pages)
    if (PAGE !== 'exams') {
      document.querySelectorAll('[data-cmp-toggle]').forEach(b => {
        b.addEventListener('click', () => toggleCompare(b.dataset.cmpToggle, true));
      });
    }

    // Exams page controls
    if (PAGE === 'exams') {
      function syncQP() {
        document.querySelectorAll('[data-qual-pill]').forEach(x => {
          const act = x.dataset.qualPill === state.qual;
          x.className = `qual-pill px-2.5 py-1 rounded-lg text-xs font-semibold cursor-pointer ${act ? 'bg-[#0F2942] text-white' : 'bg-slate-100 text-slate-700 hover:bg-slate-200'}`;
        });
      }
      syncQP();
      document.querySelectorAll('[data-qual-pill]').forEach(b => b.addEventListener('click', () => {
        state.qual = b.dataset.qualPill; syncQP(); renderExamGrid();
      }));
      const sortSel = document.getElementById('sortSelect');
      if (sortSel) sortSel.addEventListener('change', e => { state.sort = e.target.value; renderExamGrid(); });
      const rst = document.getElementById('resetFiltersBtn');
      if (rst) rst.addEventListener('click', () => {
        state.board = 'ALL'; state.qual = 'all'; state.search = ''; state.sort = 'popular';
        const hi = document.getElementById('heroSearch'); if (hi) hi.value = '';
        if (sortSel) sortSel.value = 'popular';
        syncQP(); renderBoardPills(); renderExamGrid();
      });
    }

    // Eligibility form
    const eligForm = document.getElementById('eligForm');
    if (eligForm) eligForm.addEventListener('submit', runEligibility);

    // Compare controls
    if (PAGE === 'compare') {
      [0, 1, 2, 3].forEach(i => {
        const s = document.getElementById('cmpSlot' + i);
        if (s) s.addEventListener('change', e => {
          state.compare[i] = e.target.value;
          saveLS('examdesk_compare', state.compare);
          updateCmpBadges();
          renderCompareTable();
        });
      });
      const clr = document.getElementById('clearCompareBtn');
      if (clr) clr.addEventListener('click', () => {
        state.compare = ['', '', '', ''];
        saveLS('examdesk_compare', state.compare);
        renderCompareSelects();
        renderCompareTable();
        updateCmpBadges();
      });
      const pr = document.getElementById('printCompareBtn');
      if (pr) pr.addEventListener('click', () => window.print());
    }

    // Checklist reset
    const chkRst = document.getElementById('chkResetBtn');
    if (chkRst) chkRst.addEventListener('click', () => {
      state.checked = [];
      saveLS('examdesk_chk', []);
      renderChecklist();
    });

    // Cutoffs selector
    const cutSel = document.getElementById('cutExamSelect');
    if (cutSel) cutSel.addEventListener('change', renderCutoffVisualizer);
  });
})();
'''

DEFAULT_PORTAL_DATA_JSON = r'''{
  "config": {
    "siteName": "ExamDesk India",
    "siteUrl": "https://prasoon1180.github.io/ExamHub/",
    "repoUrl": "https://github.com/prasoon1180/ExamHub",
    "lastUpdated": "2026-12-29",
    "lastUpdatedDisplay": "29 Dec 2026",
    "adsense": {
      "enabled": true,
      "clientId": "ca-pub-3278670821504977",
      "publisherId": "pub-3278670821504977",
      "certAuthId": "f08c47fec0942fa0",
      "slots": {
        "top": "",
        "mid": "",
        "bottom": "",
        "infeed": ""
      }
    },
    "defaultCompare": [
      "ssc-cgl",
      "rrb-ntpc",
      "ibps-po",
      ""
    ],
    "defaultCutoffExam": "ssc-cgl",
    "dataVersion": "2026.12.29.1",
    "officialSources": {
      "RRB": "https://www.rrbapply.gov.in/",
      "India Post": "https://www.indiapost.gov.in/gdsonlineengagement",
      "SSC": "https://ssc.gov.in/",
      "IBPS": "https://www.ibps.in/",
      "SBI": "https://sbi.co.in/careers"
    },
    "contact": {
      "publisherName": "Prasoon Sinha",
      "email": "prasoonsinha2002@gmail.com",
      "country": "India",
      "responseWindow": "Usually within 2–3 business days"
    }
  },
  "updates": [
    {
      "id": "upd-ssc-chsl-2026",
      "examId": "ssc-chsl",
      "board": "SSC",
      "status": "Ongoing",
      "title": "SSC CHSL 2026 Tier-1 Exam Ongoing",
      "summary": "Tier-1 scheduled from 3 Dec to 31 Dec 2026 (application closed 7 Oct 2026 per SSC revised calendar).",
      "vacancies": "As per notice",
      "deadline": "7 Oct 2026 (Closed)",
      "examDate": "3 Dec – 31 Dec 2026",
      "datePosted": "2026-12-03",
      "url": "https://ssc.gov.in/"
    },
    {
      "id": "upd-ibps-rrb-oa-2027",
      "examId": "ibps-rrb",
      "board": "IBPS",
      "status": "Upcoming",
      "title": "IBPS RRB Office Assistant 2026 Mains Scheduled",
      "summary": "Prelims held 6, 12 & 13 Dec 2026. Mains examination scheduled for 30 Jan 2027 (Scale-I/II/III Mains/Single held 20 Dec 2026).",
      "vacancies": "As per CRP notice",
      "deadline": "Closed",
      "examDate": "30 Jan 2027",
      "datePosted": "2026-12-20",
      "url": "https://www.ibps.in/"
    },
    {
      "id": "upd-ibps-clerk-2026",
      "examId": "ibps-clerk",
      "board": "IBPS",
      "status": "Completed",
      "title": "IBPS Clerk (CSA-XVI) 2026 Mains Held",
      "summary": "Mains scheduled/conducted on 27 Dec 2026 (Prelims held 10 & 11 Oct 2026). Check official portal for result updates.",
      "vacancies": "As per CRP notice",
      "deadline": "Closed",
      "examDate": "27 Dec 2026",
      "datePosted": "2026-12-27",
      "url": "https://www.ibps.in/"
    },
    {
      "id": "upd-ssc-gd-2027",
      "examId": "ssc-gd",
      "board": "SSC",
      "status": "Awaited",
      "title": "SSC GD Constable 2027 Notification Awaited",
      "summary": "Detailed notification awaited on ssc.gov.in. CBT tentatively targeted for Jan – Mar 2027.",
      "vacancies": "TBA",
      "deadline": "TBA",
      "examDate": "Jan – Mar 2027 (Tentative)",
      "datePosted": "2026-11-04",
      "url": "https://ssc.gov.in/"
    },
    {
      "id": "upd-ssc-mts-2026",
      "examId": "ssc-mts",
      "board": "SSC",
      "status": "Awaited",
      "title": "SSC MTS & Havaldar 2026 Notice Awaited",
      "summary": "Revised calendar lists notification and exam dates as TBA. Monitor ssc.gov.in Latest News regularly.",
      "vacancies": "TBA",
      "deadline": "TBA",
      "examDate": "TBA",
      "datePosted": "2026-11-04",
      "url": "https://ssc.gov.in/"
    },
    {
      "id": "upd-ssc-cgl-2026",
      "examId": "ssc-cgl",
      "board": "SSC",
      "status": "Awaited",
      "title": "SSC CGL 2026 Tier-2 Date Awaited",
      "summary": "Tier-1 conducted 30 Sep – 30 Oct 2026 (application closed 25 Jun 2026). Tier-2 schedule to be announced.",
      "vacancies": "As per notice",
      "deadline": "25 Jun 2026 (Closed)",
      "examDate": "Tier-2 TBA",
      "datePosted": "2026-11-04",
      "url": "https://ssc.gov.in/"
    },
    {
      "id": "upd-ind-gds-2026",
      "examId": "ind-gds",
      "board": "India Post",
      "status": "Result Out",
      "title": "India Post GDS Schedule-II (July 2026) Shortlist List-I Out",
      "summary": "List-I of shortlisted candidates published on official GDS engagement portal (registration closed 19 Sep 2026).",
      "vacancies": "Circle-wise",
      "deadline": "21 Sep 2026 (Closed)",
      "examDate": "Merit List (No Exam)",
      "datePosted": "2026-10-15",
      "url": "https://www.indiapost.gov.in/gdsonlineengagement"
    },
    {
      "id": "upd-rrb-cen-2026",
      "examId": "rrb-ntpc",
      "board": "RRB",
      "status": "Ongoing",
      "title": "RRB Centralized Portal Hosting CEN 03/2026 – 09/2026",
      "summary": "Official centralized application portal rrbapply.gov.in lists active CEN 2026 notices, FAQs, and certificate formats.",
      "vacancies": "CEN-wise",
      "deadline": "Check individual CEN",
      "examDate": "Per CEN notice",
      "datePosted": "2026-12-20",
      "url": "https://www.rrbapply.gov.in/"
    }
  ],
  "exams": [
    {
      "id": "rrb-ntpc",
      "board": "RRB",
      "acronym": "NTPC",
      "name": "RRB NTPC (Graduate & UG)",
      "qual": "grad",
      "qKey": "qGrad",
      "minAge": 18,
      "maxAge": 36,
      "relax": "OBC +3 • SC/ST +5 • PwBD +10",
      "pay": 48000,
      "payLabel": "~₹30,000–₹62,000/mo",
      "freqKey": "freqAnnual",
      "fee": "UR/OBC ₹500 (₹400 refund) • SC/ST ₹250",
      "stages": "CBT-1 → CBT-2 → CBAT/Typing → DV",
      "url": "https://www.rrbapply.gov.in/",
      "notificationUrl": "https://www.rrbapply.gov.in/",
      "pop": 99,
      "cycle": "Annual RRB Cycle (CEN 2026 portal active)",
      "status": "Ongoing",
      "vacancies": "Check CEN 2026 notice",
      "appStart": "Per CEN",
      "appEnd": "Per CEN",
      "examDate": "Per CEN schedule",
      "lastUpdated": "2026-12-29",
      "syllabus": [
        "General Awareness & Current Affairs",
        "Mathematics & Arithmetic",
        "General Intelligence & Reasoning"
      ],
      "pattern": "CBT-1: 100 Qs (90m) • CBT-2: 120 Qs (90m) • Neg: 1/3",
      "overview": "Non-Technical Popular Categories covering Station Master, Goods Train Manager, Clerk, and Commercial Ticket Clerk.",
      "notes": "Single centralized login on rrbapply.gov.in applies across all 21 RRB regions."
    },
    {
      "id": "rrb-group-d",
      "board": "RRB",
      "acronym": "Group D",
      "name": "RRB Group D (Level-1)",
      "qual": "10",
      "qKey": "q10",
      "minAge": 18,
      "maxAge": 36,
      "relax": "OBC +3 • SC/ST +5 • PwBD +10",
      "pay": 26000,
      "payLabel": "~₹26,000–₹33,000/mo",
      "freqKey": "freqAnnual",
      "fee": "UR/OBC ₹500 (₹400 refund) • SC/ST ₹250",
      "stages": "CBT → PET (Physical) → DV",
      "url": "https://www.rrbapply.gov.in/",
      "notificationUrl": "https://www.rrbapply.gov.in/",
      "pop": 96,
      "cycle": "Annual / Periodic (CEN 09/2025 closed Mar 2026)",
      "status": "Completed",
      "vacancies": "Check latest CEN",
      "appStart": "31 Jan 2026",
      "appEnd": "9 Mar 2026 (Closed)",
      "examDate": "Per RRB notice",
      "lastUpdated": "2026-12-29",
      "syllabus": [
        "NCERT Class 10 Science (25%)",
        "Mathematics (25%)",
        "Reasoning (30%)",
        "GA & CA (20%)"
      ],
      "pattern": "Single CBT: 100 Qs / 90 mins • Neg: 1/3",
      "overview": "Level-1 Indian Railways posts including Track Maintainer, Pointsman, and Assistant Workshop.",
      "notes": "Age limit in CEN 09/2025 notice was 18–33 yrs UR (check exact post/CEN notice)."
    },
    {
      "id": "rrb-alp",
      "board": "RRB",
      "acronym": "ALP",
      "name": "RRB ALP (Assistant Loco Pilot)",
      "qual": "iti",
      "qKey": "qIti",
      "minAge": 18,
      "maxAge": 33,
      "relax": "OBC +3 • SC/ST +5",
      "pay": 42000,
      "payLabel": "~₹40,000–₹58,000/mo",
      "freqKey": "freqAnnual",
      "fee": "UR/OBC ₹500 (₹400 refund) • SC/ST ₹250",
      "stages": "CBT-1 → CBT-2 (A+B) → CBAT → Medical A1",
      "url": "https://www.rrbapply.gov.in/",
      "notificationUrl": "https://www.rrbapply.gov.in/",
      "pop": 88,
      "cycle": "Annual RRB Cycle",
      "status": "Upcoming",
      "vacancies": "Check CEN 2026 notice",
      "appStart": "Per CEN",
      "appEnd": "Per CEN",
      "examDate": "Per CEN schedule",
      "lastUpdated": "2026-12-29",
      "syllabus": [
        "Basic Science & Engineering Drawing",
        "Relevant Trade Test",
        "Maths & Reasoning"
      ],
      "pattern": "CBT-1: 75 Qs • CBT-2: Part A (100) + Part B (75)",
      "overview": "Running staff driving freight and passenger locomotives. Strict A1 (6/6) eyesight required.",
      "notes": ""
    },
    {
      "id": "rrb-tech",
      "board": "RRB",
      "acronym": "TECH",
      "name": "RRB Technician (Grade I & III)",
      "qual": "iti",
      "qKey": "qIti",
      "minAge": 18,
      "maxAge": 36,
      "relax": "OBC +3 • SC/ST +5",
      "pay": 32000,
      "payLabel": "~₹30,000–₹48,000/mo",
      "freqKey": "freqAnnual",
      "fee": "UR/OBC ₹500 (₹400 refund) • SC/ST ₹250",
      "stages": "Single CBT → DV → Medical",
      "url": "https://www.rrbapply.gov.in/",
      "notificationUrl": "https://www.rrbapply.gov.in/",
      "pop": 82,
      "cycle": "Annual RRB Cycle",
      "status": "Upcoming",
      "vacancies": "Check CEN 2026 notice",
      "appStart": "Per CEN",
      "appEnd": "Per CEN",
      "examDate": "Per CEN schedule",
      "lastUpdated": "2026-12-29",
      "syllabus": [
        "General Science (40%)",
        "Maths (25%)",
        "Reasoning (25%)",
        "GA (10%)"
      ],
      "pattern": "Single CBT: 100 Qs / 90 mins • Neg: 1/3",
      "overview": "Technical maintenance across railway workshops, signals, and telecom (12th PCM eligible for S&T).",
      "notes": ""
    },
    {
      "id": "rrb-je",
      "board": "RRB",
      "acronym": "RRB JE",
      "name": "RRB JE (Junior Engineer)",
      "qual": "spec",
      "qKey": "qSpec",
      "minAge": 18,
      "maxAge": 36,
      "relax": "OBC +3 • SC/ST +5",
      "pay": 52000,
      "payLabel": "~₹50,000–₹60,000/mo",
      "freqKey": "freqAnnual",
      "fee": "UR/OBC ₹500 (₹400 refund) • SC/ST ₹250",
      "stages": "CBT-1 → CBT-2 → DV → Medical",
      "url": "https://www.rrbapply.gov.in/",
      "notificationUrl": "https://www.rrbapply.gov.in/",
      "pop": 84,
      "cycle": "Annual / Periodic",
      "status": "Upcoming",
      "vacancies": "Check CEN 2026 notice",
      "appStart": "Per CEN",
      "appEnd": "Per CEN",
      "examDate": "Per CEN schedule",
      "lastUpdated": "2026-12-29",
      "syllabus": [
        "Core Engineering (100 Qs in CBT-2)",
        "Physics/Chem",
        "Computers & Environment"
      ],
      "pattern": "CBT-1: 100 Qs • CBT-2: 150 Qs (120 mins)",
      "overview": "Level-6 technical supervisor posts in Civil, Mechanical, Electrical, and Electronics departments.",
      "notes": ""
    },
    {
      "id": "rrb-rpf",
      "board": "RRB",
      "acronym": "RPF",
      "name": "RRB RPF (SI & Constable)",
      "qual": "10",
      "qKey": "q10",
      "minAge": 18,
      "maxAge": 28,
      "relax": "OBC +3 • SC/ST +5",
      "pay": 36000,
      "payLabel": "~₹32,000–₹52,000/mo",
      "freqKey": "freqCycle",
      "fee": "UR/OBC ₹500 (₹400 refund) • SC/ST ₹250",
      "stages": "CBT → PET/PMT → DV",
      "url": "https://rpf.indianrailways.gov.in/",
      "notificationUrl": "https://www.rrbapply.gov.in/",
      "pop": 87,
      "cycle": "Periodic Railway Notice",
      "status": "Awaited",
      "vacancies": "TBA",
      "appStart": "TBA",
      "appEnd": "TBA",
      "examDate": "TBA",
      "lastUpdated": "2026-12-29",
      "syllabus": [
        "General Awareness (50)",
        "Arithmetic (35)",
        "Reasoning (35)"
      ],
      "pattern": "CBT: 120 Qs / 90 mins • Neg: 1/3",
      "overview": "Railway Protection Force recruitment for Sub-Inspector (Graduate) and Constable (10th Pass).",
      "notes": ""
    },
    {
      "id": "ind-gds",
      "board": "India Post",
      "acronym": "GDS",
      "name": "India Post GDS (Gramin Dak Sevak)",
      "qual": "10",
      "qKey": "q10",
      "minAge": 18,
      "maxAge": 40,
      "relax": "OBC +3 • SC/ST +5 • PwBD +10",
      "pay": 18000,
      "payLabel": "~₹12,000–₹29,000/mo",
      "freqKey": "freqCycle",
      "fee": "UR/OBC Male ₹100 • SC/ST/Fem ₹0",
      "stages": "10th Marks Merit List → DV (No Exam)",
      "url": "https://www.indiapost.gov.in/gdsonlineengagement",
      "notificationUrl": "https://www.indiapost.gov.in/gdsonlineengagement",
      "pop": 95,
      "cycle": "Schedule-II July 2026 (List-I Out)",
      "status": "Result Out",
      "vacancies": "Circle-wise",
      "appStart": "31 Aug 2026",
      "appEnd": "21 Sep 2026 (Closed)",
      "examDate": "No Exam (10th Merit)",
      "lastUpdated": "2026-12-29",
      "syllabus": [
        "No Written Exam — Purely 10th Board Marks",
        "Local language knowledge mandatory"
      ],
      "pattern": "Merit-based (4-decimal percentage)",
      "overview": "Branch Postmaster (BPM), Assistant BPM, and Dak Sevak engagement across rural post offices.",
      "notes": "Schedule-II List-I of shortlisted candidates published on official portal."
    },
    {
      "id": "ind-postman",
      "board": "India Post",
      "acronym": "Postman",
      "name": "India Post Postman & Mail Guard",
      "qual": "12",
      "qKey": "q12",
      "minAge": 18,
      "maxAge": 27,
      "relax": "OBC +3 • SC/ST +5 (LDCE relaxed)",
      "pay": 31000,
      "payLabel": "~₹30,000–₹36,000/mo",
      "freqKey": "freqNotif",
      "fee": "~₹100–₹500 (circle-wise)",
      "stages": "Paper-I → Local Lang → DEST",
      "url": "https://www.indiapost.gov.in/",
      "notificationUrl": "https://www.indiapost.gov.in/",
      "pop": 74,
      "cycle": "Circle-wise / LDCE",
      "status": "Awaited",
      "vacancies": "Circle-wise",
      "appStart": "TBA",
      "appEnd": "TBA",
      "examDate": "Circle-wise",
      "lastUpdated": "2026-12-29",
      "syllabus": [
        "Post Office Guide Part I",
        "Postal Manual Vol V",
        "Basic Maths & GK"
      ],
      "pattern": "Objective Paper-I + Skill Test",
      "overview": "Mail delivery and sorting cadre across postal divisions. Many vacancies filled via GDS LDCE.",
      "notes": ""
    },
    {
      "id": "ind-mts",
      "board": "India Post",
      "acronym": "Post MTS",
      "name": "India Post MTS (Multi-Tasking Staff)",
      "qual": "10",
      "qKey": "q10",
      "minAge": 18,
      "maxAge": 25,
      "relax": "OBC +3 • SC/ST +5 (GDS LDCE up to 50)",
      "pay": 26000,
      "payLabel": "~₹25,000–₹30,000/mo",
      "freqKey": "freqNotif",
      "fee": "Nominal / Nil for LDCE",
      "stages": "Paper-I (Merit) → Paper-II (Local Lang)",
      "url": "https://www.indiapost.gov.in/",
      "notificationUrl": "https://www.indiapost.gov.in/",
      "pop": 69,
      "cycle": "Annual Circle LDCE",
      "status": "Awaited",
      "vacancies": "Circle-wise",
      "appStart": "TBA",
      "appEnd": "TBA",
      "examDate": "Circle-wise",
      "lastUpdated": "2026-12-29",
      "syllabus": [
        "PO Guide Part I",
        "Basic Arithmetic",
        "Indian Geography & Civics"
      ],
      "pattern": "Paper-I: 50 Qs (100 Marks)",
      "overview": "Level-1 regular central government postal staff, primarily filled by GDS departmental promotion.",
      "notes": ""
    },
    {
      "id": "ssc-cgl",
      "board": "SSC",
      "acronym": "CGL",
      "name": "SSC CGL",
      "qual": "grad",
      "qKey": "qGrad",
      "minAge": 18,
      "maxAge": 32,
      "relax": "OBC +3 • SC/ST +5 • PwBD +10",
      "pay": 58000,
      "payLabel": "~₹46,000–₹80,000/mo",
      "freqKey": "freqAnnual",
      "fee": "UR/OBC Male ₹100 • Fem/SC/ST ₹0",
      "stages": "Tier-1 → Tier-2 + Computer + DEST",
      "url": "https://ssc.gov.in/",
      "notificationUrl": "https://ssc.gov.in/",
      "pop": 100,
      "cycle": "SSC 2026 Calendar (Tier-2 TBA)",
      "status": "Awaited",
      "vacancies": "As per SSC 2026 notice",
      "appStart": "21 May 2026",
      "appEnd": "25 Jun 2026 (Closed)",
      "examDate": "Tier-1: 30 Sep–30 Oct 2026 • Tier-2: TBA",
      "lastUpdated": "2026-12-29",
      "syllabus": [
        "Quant & Advanced Maths",
        "English Comprehension",
        "Reasoning",
        "General Awareness",
        "Computer"
      ],
      "pattern": "Tier-1: 100 Qs (Qualifying) • Tier-2 Merit",
      "overview": "Premier Group B & C recruitment for Income Tax Inspector, ASO in Ministries, Auditor, and Examiner.",
      "notes": "Verify revised dates via official notices on ssc.gov.in."
    },
    {
      "id": "ssc-chsl",
      "board": "SSC",
      "acronym": "CHSL",
      "name": "SSC CHSL",
      "qual": "12",
      "qKey": "q12",
      "minAge": 18,
      "maxAge": 27,
      "relax": "OBC +3 • SC/ST +5 • PwBD +10",
      "pay": 34000,
      "payLabel": "~₹30,000–₹44,000/mo",
      "freqKey": "freqAnnual",
      "fee": "UR/OBC Male ₹100 • Fem/SC/ST ₹0",
      "stages": "Tier-1 → Tier-2 → Typing/DEST",
      "url": "https://ssc.gov.in/",
      "notificationUrl": "https://ssc.gov.in/",
      "pop": 94,
      "cycle": "SSC 2026 Calendar (Tier-1 Ongoing)",
      "status": "Ongoing",
      "vacancies": "As per SSC 2026 notice",
      "appStart": "7 Sep 2026",
      "appEnd": "7 Oct 2026 (Closed)",
      "examDate": "Tier-1: 3 Dec – 31 Dec 2026",
      "lastUpdated": "2026-12-29",
      "syllabus": [
        "English Language",
        "Reasoning",
        "Quantitative Aptitude",
        "General Awareness"
      ],
      "pattern": "Tier-1: 100 Qs • Tier-2: 135 Qs",
      "overview": "Combined Higher Secondary Level for LDC, JSA, and Data Entry Operator across central offices.",
      "notes": "Tier-1 active through 31 Dec 2026 per revised calendar notice."
    },
    {
      "id": "ssc-mts",
      "board": "SSC",
      "acronym": "MTS",
      "name": "SSC MTS & Havaldar",
      "qual": "10",
      "qKey": "q10",
      "minAge": 18,
      "maxAge": 27,
      "relax": "OBC +3 • SC/ST +5 • PwBD +10",
      "pay": 27000,
      "payLabel": "~₹26,000–₹34,000/mo",
      "freqKey": "freqAnnual",
      "fee": "UR/OBC Male ₹100 • Fem/SC/ST ₹0",
      "stages": "CBE Session 1 & 2 → PET (Havaldar)",
      "url": "https://ssc.gov.in/",
      "notificationUrl": "https://ssc.gov.in/",
      "pop": 93,
      "cycle": "SSC 2026-27 Calendar (Awaited)",
      "status": "Awaited",
      "vacancies": "TBA",
      "appStart": "TBA",
      "appEnd": "TBA",
      "examDate": "TBA",
      "lastUpdated": "2026-12-29",
      "syllabus": [
        "Session 1: Maths & Reasoning (Qual)",
        "Session 2: GA & English (Merit)"
      ],
      "pattern": "90 Qs Total (No neg in S1)",
      "overview": "Level-1 non-technical posts in central ministries and Havaldar in CBIC/CBN.",
      "notes": ""
    },
    {
      "id": "ssc-gd",
      "board": "SSC",
      "acronym": "GD",
      "name": "SSC GD Constable",
      "qual": "10",
      "qKey": "q10",
      "minAge": 18,
      "maxAge": 23,
      "relax": "OBC +3 • SC/ST +5",
      "pay": 32000,
      "payLabel": "~₹30,000–₹42,000/mo",
      "freqKey": "freqAnnual",
      "fee": "UR/OBC Male ₹100 • Fem/SC/ST ₹0",
      "stages": "CBE → PET/PST → Medical",
      "url": "https://ssc.gov.in/",
      "notificationUrl": "https://ssc.gov.in/",
      "pop": 92,
      "cycle": "SSC GD 2027 Cycle (Tentative Jan–Mar 2027)",
      "status": "Awaited",
      "vacancies": "TBA",
      "appStart": "TBA",
      "appEnd": "TBA",
      "examDate": "Jan – Mar 2027 (Tentative)",
      "lastUpdated": "2026-12-29",
      "syllabus": [
        "Elementary Maths",
        "Reasoning",
        "GK",
        "English OR Hindi"
      ],
      "pattern": "80 Qs / 160 Marks / 60 mins",
      "overview": "Constable General Duty in CAPFs (BSF, CISF, CRPF, ITBP, SSB), SSF, and Assam Rifles.",
      "notes": ""
    },
    {
      "id": "ssc-cpo",
      "board": "SSC",
      "acronym": "CPO",
      "name": "SSC CPO (SI Delhi Police/CAPFs)",
      "qual": "grad",
      "qKey": "qGrad",
      "minAge": 20,
      "maxAge": 25,
      "relax": "OBC +3 • SC/ST +5",
      "pay": 54000,
      "payLabel": "~₹50,000–₹65,000/mo",
      "freqKey": "freqAnnual",
      "fee": "UR/OBC Male ₹100 • Fem/SC/ST ₹0",
      "stages": "Paper-1 → PET/PST → Paper-2 (Eng)",
      "url": "https://ssc.gov.in/",
      "notificationUrl": "https://ssc.gov.in/",
      "pop": 85,
      "cycle": "SSC 2026 Calendar",
      "status": "Completed",
      "vacancies": "As per notice",
      "appStart": "10 Sep 2026",
      "appEnd": "30 Sep 2026 (Closed)",
      "examDate": "23 Nov – 28 Nov 2026",
      "lastUpdated": "2026-12-29",
      "syllabus": [
        "Paper-1: All 4 Core Subjects",
        "Paper-2: 200 Marks English Only"
      ],
      "pattern": "P1: 200 Qs • P2: 200 Qs",
      "overview": "Sub-Inspector recruitment in Delhi Police and Central Armed Police Forces.",
      "notes": ""
    },
    {
      "id": "ssc-je",
      "board": "SSC",
      "acronym": "SSC JE",
      "name": "SSC JE",
      "qual": "spec",
      "qKey": "qSpec",
      "minAge": 18,
      "maxAge": 32,
      "relax": "OBC +3 • SC/ST +5",
      "pay": 52000,
      "payLabel": "~₹50,000–₹62,000/mo",
      "freqKey": "freqAnnual",
      "fee": "UR/OBC Male ₹100 • Fem/SC/ST ₹0",
      "stages": "Paper-1 CBT → Paper-2 Tech CBT",
      "url": "https://ssc.gov.in/",
      "notificationUrl": "https://ssc.gov.in/",
      "pop": 80,
      "cycle": "SSC 2026 Calendar",
      "status": "Completed",
      "vacancies": "As per notice",
      "appStart": "2 Sep 2026",
      "appEnd": "22 Sep 2026 (Closed)",
      "examDate": "Paper-I: 2–6 Nov & 30 Nov–1 Dec 2026",
      "lastUpdated": "2026-12-29",
      "syllabus": [
        "Civil / Electrical / Mechanical Core",
        "Reasoning & GA"
      ],
      "pattern": "P1: 200 Qs • P2: 100 Tech Qs",
      "overview": "Junior Engineer (Group B Non-Gazetted) for CPWD, BRO, MES, and Central Water Commission.",
      "notes": ""
    },
    {
      "id": "ssc-steno",
      "board": "SSC",
      "acronym": "Steno",
      "name": "SSC Stenographer (Grade C & D)",
      "qual": "12",
      "qKey": "q12",
      "minAge": 18,
      "maxAge": 30,
      "relax": "OBC +3 • SC/ST +5",
      "pay": 42000,
      "payLabel": "~₹36,000–₹60,000/mo",
      "freqKey": "freqAnnual",
      "fee": "UR/OBC Male ₹100 • Fem/SC/ST ₹0",
      "stages": "CBT (No Maths) → Shorthand Test",
      "url": "https://ssc.gov.in/",
      "notificationUrl": "https://ssc.gov.in/",
      "pop": 77,
      "cycle": "SSC 2026 Calendar",
      "status": "Completed",
      "vacancies": "As per notice",
      "appStart": "24 Apr 2026",
      "appEnd": "15 May 2026 (Closed)",
      "examDate": "9 Sep – 15 Sep 2026",
      "lastUpdated": "2026-12-29",
      "syllabus": [
        "English (100 Marks)",
        "Reasoning (50)",
        "GA (50)"
      ],
      "pattern": "200 Qs / 120 mins (No Quant)",
      "overview": "Best central govt exam without Maths; requires 80/100 WPM shorthand proficiency.",
      "notes": ""
    },
    {
      "id": "ibps-po",
      "board": "IBPS",
      "acronym": "IBPS PO",
      "name": "IBPS PO",
      "qual": "grad",
      "qKey": "qGrad",
      "minAge": 20,
      "maxAge": 30,
      "relax": "OBC +3 • SC/ST +5 • PwBD +10",
      "pay": 62000,
      "payLabel": "~₹58,000–₹68,000/mo",
      "freqKey": "freqAnnual",
      "fee": "UR/OBC ₹850 • SC/ST/PwBD ₹175",
      "stages": "Prelims → Mains + Desc → Interview",
      "url": "https://www.ibps.in/",
      "notificationUrl": "https://www.ibps.in/",
      "pop": 97,
      "cycle": "IBPS 2026-27 (CRP PO/MT-XVI)",
      "status": "Completed",
      "vacancies": "As per CRP notice",
      "appStart": "Jul 2026",
      "appEnd": "Closed",
      "examDate": "Pre: 22–23 Aug • Mains: 4 Oct 2026",
      "lastUpdated": "2026-12-29",
      "syllabus": [
        "DI & Quant",
        "Puzzles & Reasoning",
        "English",
        "Banking & Financial GA"
      ],
      "pattern": "Pre: 100 Qs • Mains: 155 Qs + Desc",
      "overview": "Probationary Officer / Management Trainee recruitment across 11 public sector banks.",
      "notes": ""
    },
    {
      "id": "ibps-clerk",
      "board": "IBPS",
      "acronym": "IBPS Clerk",
      "name": "IBPS Clerk",
      "qual": "grad",
      "qKey": "qGrad",
      "minAge": 20,
      "maxAge": 28,
      "relax": "OBC +3 • SC/ST +5",
      "pay": 38000,
      "payLabel": "~₹36,000–₹42,000/mo",
      "freqKey": "freqAnnual",
      "fee": "UR/OBC ₹850 • SC/ST/PwBD ₹175",
      "stages": "Prelims → Mains → LPT (No Interview)",
      "url": "https://www.ibps.in/",
      "notificationUrl": "https://www.ibps.in/",
      "pop": 91,
      "cycle": "IBPS 2026-27 (CRP CSA-XVI)",
      "status": "Completed",
      "vacancies": "As per CRP notice",
      "appStart": "Aug 2026",
      "appEnd": "Closed",
      "examDate": "Pre: 10–11 Oct • Mains: 27 Dec 2026",
      "lastUpdated": "2026-12-29",
      "syllabus": [
        "Speed Maths",
        "Puzzles",
        "English Grammar",
        "Banking GA"
      ],
      "pattern": "Pre: 100 Qs • Mains: 190 Qs",
      "overview": "Customer Service Associate clerical cadre with no interview stage.",
      "notes": ""
    },
    {
      "id": "ibps-so",
      "board": "IBPS",
      "acronym": "IBPS SO",
      "name": "IBPS SO (Specialist Officer)",
      "qual": "spec",
      "qKey": "qSpec",
      "minAge": 20,
      "maxAge": 30,
      "relax": "OBC +3 • SC/ST +5",
      "pay": 62000,
      "payLabel": "~₹58,000–₹68,000/mo",
      "freqKey": "freqAnnual",
      "fee": "UR/OBC ₹850 • SC/ST/PwBD ₹175",
      "stages": "Prelims → Prof. Knowledge Mains → Interview",
      "url": "https://www.ibps.in/",
      "notificationUrl": "https://www.ibps.in/",
      "pop": 81,
      "cycle": "IBPS 2026-27 (CRP SPL-XVI)",
      "status": "Completed",
      "vacancies": "As per CRP notice",
      "appStart": "Jul 2026",
      "appEnd": "Closed",
      "examDate": "Pre: 29 Aug • Mains: 1 Nov 2026",
      "lastUpdated": "2026-12-29",
      "syllabus": [
        "IT / Agriculture / Law / HR / Marketing Core"
      ],
      "pattern": "Mains: 60 Prof. Knowledge Qs",
      "overview": "Specialist Scale-I Officers for IT, AFO, Law, HR, Marketing, and Rajbhasha.",
      "notes": ""
    },
    {
      "id": "ibps-rrb",
      "board": "IBPS",
      "acronym": "IBPS RRB",
      "name": "IBPS RRB (PO & Clerk / Office Asst)",
      "qual": "grad",
      "qKey": "qGrad",
      "minAge": 18,
      "maxAge": 30,
      "relax": "OBC +3 • SC/ST +5",
      "pay": 44000,
      "payLabel": "~₹35,000–₹60,000/mo",
      "freqKey": "freqAnnual",
      "fee": "UR/OBC ₹850 • SC/ST/PwBD ₹175",
      "stages": "Prelims (No Eng!) → Mains → Int (PO)",
      "url": "https://www.ibps.in/",
      "notificationUrl": "https://www.ibps.in/",
      "pop": 89,
      "cycle": "IBPS 2026-27 (OA Mains 30 Jan 2027)",
      "status": "Upcoming",
      "vacancies": "As per CRP notice",
      "appStart": "Aug/Sep 2026",
      "appEnd": "Closed",
      "examDate": "OA Mains: 30 Jan 2027 • PO Mains: 20 Dec 2026",
      "lastUpdated": "2026-12-29",
      "syllabus": [
        "Quant & Reasoning (Pre)",
        "Eng/Hindi choice in Mains",
        "Computer & GA"
      ],
      "pattern": "Pre: 80 Qs / 45 mins",
      "overview": "Regional Rural Banks (Grameen Banks) offering home-state postings.",
      "notes": "Officer Scale II & III single exam held 20 Dec 2026."
    },
    {
      "id": "sbi-po",
      "board": "SBI",
      "acronym": "SBI PO",
      "name": "SBI PO",
      "qual": "grad",
      "qKey": "qGrad",
      "minAge": 21,
      "maxAge": 30,
      "relax": "OBC +3 • SC/ST +5 • PwBD +10",
      "pay": 72000,
      "payLabel": "~₹68,000–₹80,000/mo",
      "freqKey": "freqAnnual",
      "fee": "UR/OBC ₹750 • SC/ST/PwBD ₹0",
      "stages": "Prelims → Mains + Desc → GD & Interview",
      "url": "https://sbi.co.in/careers",
      "notificationUrl": "https://sbi.co.in/careers",
      "pop": 98,
      "cycle": "Annual SBI Notice",
      "status": "Awaited",
      "vacancies": "Check SBI Careers",
      "appStart": "Check portal",
      "appEnd": "Check portal",
      "examDate": "Per SBI CRPD notice",
      "lastUpdated": "2026-12-29",
      "syllabus": [
        "High-level DI & Puzzles",
        "Financial GA",
        "Critical Reasoning",
        "Descriptive"
      ],
      "pattern": "No sectional cutoff in Prelims",
      "overview": "Flagship Probationary Officer role at State Bank of India with fast-track promotions.",
      "notes": ""
    },
    {
      "id": "sbi-clerk",
      "board": "SBI",
      "acronym": "SBI Clerk",
      "name": "SBI Clerk (Junior Associate)",
      "qual": "grad",
      "qKey": "qGrad",
      "minAge": 20,
      "maxAge": 28,
      "relax": "OBC +3 • SC/ST +5",
      "pay": 42000,
      "payLabel": "~₹40,000–₹46,000/mo",
      "freqKey": "freqAnnual",
      "fee": "UR/OBC ₹750 • SC/ST/PwBD ₹0",
      "stages": "Prelims → Mains → LPT (No Interview)",
      "url": "https://sbi.co.in/careers",
      "notificationUrl": "https://sbi.co.in/careers",
      "pop": 94,
      "cycle": "Annual SBI Notice",
      "status": "Awaited",
      "vacancies": "Check SBI Careers",
      "appStart": "Check portal",
      "appEnd": "Check portal",
      "examDate": "Per SBI CRPD notice",
      "lastUpdated": "2026-12-29",
      "syllabus": [
        "Speed Maths",
        "Modern Banking GA",
        "English RC & Cloze"
      ],
      "pattern": "No sectional cutoff • Generous waitlist",
      "overview": "Customer Support & Sales Junior Associate across SBI branches nationwide.",
      "notes": ""
    },
    {
      "id": "sbi-so",
      "board": "SBI",
      "acronym": "SBI SO",
      "name": "SBI SO (Specialist Cadre Officer)",
      "qual": "spec",
      "qKey": "qSpec",
      "minAge": 21,
      "maxAge": 35,
      "relax": "OBC +3 • SC/ST +5",
      "pay": 78000,
      "payLabel": "~₹68,000–₹95,000/mo",
      "freqKey": "freqNotif",
      "fee": "UR/OBC ₹750 • SC/ST/PwBD ₹0",
      "stages": "Shortlisting / Test → Interview",
      "url": "https://sbi.co.in/careers",
      "notificationUrl": "https://sbi.co.in/careers",
      "pop": 76,
      "cycle": "Rolling Role-wise Notices",
      "status": "Ongoing",
      "vacancies": "Rolling post-wise",
      "appStart": "Rolling",
      "appEnd": "Per role notice",
      "examDate": "Role-based",
      "lastUpdated": "2026-12-29",
      "syllabus": [
        "Domain-specific IT / Credit / Risk / Law knowledge"
      ],
      "pattern": "Role-based test or interview",
      "overview": "Experienced specialist hiring across technology, risk management, legal, and wealth.",
      "notes": ""
    },
    {
      "id": "sbi-cbo",
      "board": "SBI",
      "acronym": "SBI CBO",
      "name": "SBI CBO (Circle Based Officer)",
      "qual": "spec",
      "qKey": "qSpec",
      "minAge": 21,
      "maxAge": 30,
      "relax": "OBC +3 • SC/ST +5",
      "pay": 70000,
      "payLabel": "~₹68,000–₹78,000/mo",
      "freqKey": "freqCycle",
      "fee": "UR/OBC ₹750 • SC/ST/PwBD ₹0",
      "stages": "Online Test + Desc → Screening → Interview",
      "url": "https://sbi.co.in/careers",
      "notificationUrl": "https://sbi.co.in/careers",
      "pop": 79,
      "cycle": "Annual / Periodic",
      "status": "Awaited",
      "vacancies": "Check SBI Careers",
      "appStart": "Check portal",
      "appEnd": "Check portal",
      "examDate": "Per SBI notice",
      "lastUpdated": "2026-12-29",
      "syllabus": [
        "Credit Appraisal",
        "KYC/AML",
        "NPA Rules",
        "Banking Tech"
      ],
      "pattern": "120 Objective Qs + Descriptive",
      "overview": "For graduates with 2+ years officer experience in scheduled commercial banks or RRBs.",
      "notes": ""
    }
  ],
  "cutoffs": {
    "ssc-cgl": {
      "max": 200,
      "label": "SSC CGL Tier-1 (200)",
      "rows": [
        [
          "UR",
          140,
          156,
          "#0F2942"
        ],
        [
          "EWS",
          132,
          145,
          "#1B3D5E"
        ],
        [
          "OBC",
          136,
          149,
          "#D97706"
        ],
        [
          "SC",
          118,
          130,
          "#059669"
        ],
        [
          "ST",
          108,
          121,
          "#64748B"
        ]
      ]
    },
    "rrb-ntpc": {
      "max": 100,
      "label": "RRB NTPC CBT-1 (100)",
      "rows": [
        [
          "UR",
          72,
          84,
          "#0F2942"
        ],
        [
          "EWS",
          65,
          77,
          "#1B3D5E"
        ],
        [
          "OBC",
          68,
          80,
          "#D97706"
        ],
        [
          "SC",
          58,
          70,
          "#059669"
        ],
        [
          "ST",
          52,
          64,
          "#64748B"
        ]
      ]
    },
    "ibps-po": {
      "max": 100,
      "label": "IBPS PO Prelims (100)",
      "rows": [
        [
          "UR",
          49,
          58,
          "#0F2942"
        ],
        [
          "EWS",
          48,
          56,
          "#1B3D5E"
        ],
        [
          "OBC",
          48,
          56,
          "#D97706"
        ],
        [
          "SC",
          42,
          49,
          "#059669"
        ],
        [
          "ST",
          36,
          43,
          "#64748B"
        ]
      ]
    },
    "sbi-clerk": {
      "max": 100,
      "label": "SBI Clerk Prelims (100)",
      "rows": [
        [
          "UR",
          66,
          79,
          "#0F2942"
        ],
        [
          "EWS",
          63,
          75,
          "#1B3D5E"
        ],
        [
          "OBC",
          64,
          76,
          "#D97706"
        ],
        [
          "SC",
          56,
          68,
          "#059669"
        ],
        [
          "ST",
          49,
          61,
          "#64748B"
        ]
      ]
    }
  }
}'''



# ---------------------------------------------------------------------------
# Helpers: safe I/O, formatting, JSON-LD
# ---------------------------------------------------------------------------
def esc(s: Any) -> str:
    return html_mod.escape(str("" if s is None else s), quote=True)


def safe_url(u: Any) -> str:
    s = str(u or "").strip()
    return s if s.startswith(("http://", "https://")) else "#"


def board_meta(board: str) -> Dict[str, str]:
    if board in BOARD_META:
        return BOARD_META[board]
    slug = re.sub(r"[^a-z0-9]+", "-", board.lower()).strip("-") or "board"
    return {
        "slug": slug,
        "full": board,
        "badge_cls": "bg-slate-100 text-slate-700 border-slate-200",
        "summary": f"Recruitment information and structured guides for {board} examinations.",
        "cycle_note": "Verify current schedules and circulars on the official board portal.",
        "prep_focus": "Focus on core syllabus topics, mock tests, and official previous-year question patterns.",
        "typical_fee": "Check the active official notification for category-wise fee details.",
    }


def status_cls(status: str) -> str:
    return STATUS_BADGE.get(status, "bg-slate-100 text-slate-700 border-slate-200")


def atomic_write(path: Path, text: str, encoding: str = "utf-8") -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(path.suffix + ".tmp")
    with open(tmp, "w", encoding=encoding, newline="") as f:
        f.write(text)
    os.replace(tmp, path)


def backup_existing_site(target_dir: Path) -> None:
    bdir = target_dir / ".portal_backups" / datetime.now().strftime("multipage_%Y%m%d_%H%M%S")
    targets = [
        target_dir / "index.html",
        target_dir / "portal_data.json",
        target_dir / "ads.txt",
        target_dir / "sitemap.xml",
        target_dir / "robots.txt",
    ]
    copied = 0
    for p in targets:
        if p.exists():
            bdir.mkdir(parents=True, exist_ok=True)
            shutil.copy2(p, bdir / p.name)
            copied += 1
    if copied:
        # Keep latest 5 multipage snapshots
        parent = target_dir / ".portal_backups"
        snaps = sorted([d for d in parent.glob("multipage_*") if d.is_dir()])
        for old in snaps[:-5]:
            shutil.rmtree(old, ignore_errors=True)


def sync_gitignore(target_dir: Path) -> None:
    gi = target_dir / ".gitignore"
    existing = gi.read_text(encoding="utf-8", errors="ignore").splitlines() if gi.exists() else []
    have = {ln.strip() for ln in existing}
    add = [e for e in GITIGNORE_ENTRIES if e not in have]
    if add:
        lines = existing[:]
        if lines and lines[-1].strip():
            lines.append("")
        if not gi.exists():
            lines.append("# Local Python updater & note artifacts (keep off public GitHub Pages)")
        lines.extend(add)
        atomic_write(gi, "\n".join(lines) + "\n")


def today_iso() -> str:
    return datetime.now().strftime("%Y-%m-%d")


def today_display() -> str:
    return datetime.now().strftime("%d %b %Y")


def file_hash(path: Path) -> str:
    if not path.exists():
        return ""
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


# ---------------------------------------------------------------------------
# Shared Layout Components
# ---------------------------------------------------------------------------
def render_ad_slot(slot_id: str, kind: str = "leaderboard") -> str:
    if kind == "rectangle":
        return f"""<div translate="no" class="my-6">
  <div id="{slot_id}" class="ad-zone min-h-[120px] sm:min-h-[250px] w-full max-w-[336px] mx-auto p-4">
    <div class="ad-quiet text-[11px] text-slate-400">
      <span class="uppercase tracking-widest text-[9px] font-bold block" data-i18n="adLabel">Advertisement</span>
      <span>300 × 250 Responsive Display Unit</span>
    </div>
    <div class="ad-blueprint flex-col items-center gap-1 text-amber-900">
      <span class="text-xs font-extrabold">{slot_id} — Medium Rectangle (300×250)</span>
      <span class="text-[10px]">Isolated from language switcher • Zero-CLS reserved</span>
    </div>
    <div class="ad-live-wrap w-full"></div>
  </div>
</div>"""
    return f"""<div translate="no" class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 my-5">
  <div id="{slot_id}" class="ad-zone min-h-[54px] sm:min-h-[90px] w-full max-w-[728px] mx-auto px-3 py-2">
    <div class="ad-quiet text-[11px] text-slate-400">
      <span class="uppercase tracking-widest text-[9px] font-bold block" data-i18n="adLabel">Advertisement</span>
      <span>728 × 90 Leaderboard / 320 × 50 Mobile</span>
    </div>
    <div class="ad-blueprint flex-col items-center gap-0.5 text-amber-900">
      <span class="text-xs font-extrabold">{slot_id} — Leaderboard (728×90 Desktop / 320×50 Mobile)</span>
      <span class="text-[10px]">Isolated from language switcher • Zero-CLS reserved</span>
    </div>
    <div class="ad-live-wrap w-full"></div>
  </div>
</div>"""


def render_page(
    *,
    data: Dict[str, Any],
    rel_path: str,
    root: str,
    page_id: str,
    active_nav: str,
    title: str,
    description: str,
    body_html: str,
    jsonld_items: Optional[List[Dict[str, Any]]] = None,
    include_adsense: bool = True,
    robots: str = "index, follow",
) -> str:
    cfg = data["config"]
    site_name = cfg.get("siteName", "ExamDesk India")
    site_url = str(cfg.get("siteUrl", "https://prasoon1180.github.io/ExamHub/")).rstrip("/") + "/"
    canonical = site_url if rel_path == "index.html" else (site_url + rel_path)
    ads = cfg.get("adsense", {})
    ads_client = str(ads.get("clientId", "")).strip()
    ads_tag = ""
    if include_adsense and ads.get("enabled", True) and ads_client:
        ads_tag = (
            f'  <script async src="https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client={esc(ads_client)}"\n'
            f'       crossorigin="anonymous"></script>'
        )

    ld_graph = list(jsonld_items or [])
    if ld_graph:
        ld_html = '  <script type="application/ld+json">\n' + json.dumps({"@context": "https://schema.org", "@graph": ld_graph}, ensure_ascii=False, indent=2) + "\n  </script>"
    else:
        ld_html = ""

    nav_defs = [
        ("home", "index.html", "navHome", "Home"),
        ("updates", "updates.html", "navUpdates", "Updates"),
        ("exams", "exams.html", "navExams", "Exams"),
        ("eligibility", "eligibility.html", "navEligibility", "Eligibility"),
        ("compare", "compare.html", "navCompare", "Compare"),
        ("checklist", "checklist.html", "navChecklist", "Checklist"),
        ("cutoffs", "cutoffs.html", "navCutoffs", "Cutoffs"),
    ]
    nav_links = []
    for key, href, i18n_k, fallback in nav_defs:
        cls = (
            "px-3 py-2 rounded-lg bg-amber-50 text-[#D97706] font-bold transition"
            if key == active_nav
            else "px-3 py-2 rounded-lg hover:bg-slate-100 hover:text-[#0F2942] transition"
        )
        badge = ' <span data-cmp-badge class="ml-0.5 px-1.5 py-0.2 rounded-full bg-[#0F2942] text-white text-[10px] font-bold">0</span>' if key == "compare" else ""
        nav_links.append(f'<a href="{root}{href}" class="{cls}"><span data-i18n="{i18n_k}">{fallback}</span>{badge}</a>')

    boards = []
    for e in data["exams"]:
        if e.get("board") and e["board"] not in boards:
            boards.append(e["board"])
    footer_boards_html = "\n".join(
        f'<li><a href="{root}boards/{board_meta(b)["slug"]}.html" class="hover:text-white transition">{esc(b)}</a></li>'
        for b in boards
    )

    safe_json = json.dumps(data, ensure_ascii=False).replace("</", "<\\/")

    mobile_items = [
        ("home", "index.html", "navHome", "Home", "M3 12l2-2m0 0l7-7 7 7M5 10v10a1 1 0 001 1h3m10-11l2 2m-2-2v10a1 1 0 01-1 1h-3m-4 0h4"),
        ("updates", "updates.html", "navUpdates", "Updates", "M15 17h5l-1.405-1.405A2.032 2.032 0 0118 14.158V11a6.002 6.002 0 00-4-5.659V5a2 2 0 10-4 0v.341C7.67 6.165 6 8.388 6 11v3.159c0 .538-.214 1.055-.595 1.436L4 17h5m6 0v1a3 3 0 11-6 0v-1m6 0H9"),
        ("exams", "exams.html", "navExams", "Exams", "M4 6h16M4 12h16M4 18h10"),
        ("eligibility", "eligibility.html", "navEligibility", "Eligibility", "M9 12l2 2 4-4m6 2a9 9 0 11-18 0 9 9 0 0118 0z"),
        ("compare", "compare.html", "navCompare", "Compare", "M9 17V7m0 10a2 2 0 01-2 2H5a2 2 0 01-2-2V7a2 2 0 012-2h2a2 2 0 012 2m0 10a2 2 0 002 2h2a2 2 0 002-2M9 7a2 2 0 012-2h2a2 2 0 012 2m0 10V7"),
    ]
    mobile_html = []
    for k, href, ik, lbl, path_d in mobile_items:
        mcls = "text-[#D97706] font-bold" if k == active_nav else "text-slate-600 hover:text-[#D97706]"
        b = '<span data-cmp-badge class="absolute top-1 right-3 px-1.5 rounded-full bg-[#D97706] text-white text-[9px] font-bold">0</span>' if k == "compare" else ""
        mobile_html.append(
            f'<a href="{root}{href}" class="flex flex-col items-center justify-center py-2 relative {mcls}">{b}'
            f'<svg class="w-5 h-5 mb-0.5" fill="none" stroke="currentColor" stroke-width="2" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" d="{path_d}"/></svg>'
            f'<span data-i18n="{ik}">{lbl}</span></a>'
        )

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>{esc(title)}</title>
  <meta name="description" content="{esc(description)}" />
  <meta name="robots" content="{esc(robots)}" />
  <meta name="theme-color" content="#0F2942" />
  <link rel="canonical" href="{esc(canonical)}" />
  <link rel="alternate" hreflang="en-IN" href="{esc(canonical)}" />
  <link rel="alternate" hreflang="hi-IN" href="{esc(canonical)}?lang=hi" />
  <link rel="alternate" hreflang="bn-IN" href="{esc(canonical)}?lang=bn" />
  <link rel="alternate" hreflang="te-IN" href="{esc(canonical)}?lang=te" />
  <link rel="alternate" hreflang="ta-IN" href="{esc(canonical)}?lang=ta" />
  <link rel="alternate" hreflang="gu-IN" href="{esc(canonical)}?lang=gu" />
  <link rel="alternate" hreflang="ml-IN" href="{esc(canonical)}?lang=ml" />
  <link rel="alternate" hreflang="x-default" href="{esc(canonical)}" />

  <meta property="og:title" content="{esc(title)}" />
  <meta property="og:description" content="{esc(description)}" />
  <meta property="og:url" content="{esc(canonical)}" />
  <meta property="og:type" content="website" />
  <meta property="og:site_name" content="{esc(site_name)}" />
  <meta name="twitter:card" content="summary_large_image" />
  <meta name="twitter:title" content="{esc(title)}" />
  <meta name="twitter:description" content="{esc(description)}" />

{ads_tag}

  <link rel="preconnect" href="https://fonts.googleapis.com" />
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
  <link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=Plus+Jakarta+Sans:wght@600;700;800&family=Noto+Sans+Bengali:wght@400;600;700&family=Noto+Sans+Devanagari:wght@400;600;700&family=Noto+Sans+Gujarati:wght@400;600;700&family=Noto+Sans+Malayalam:wght@400;600;700&family=Noto+Sans+Tamil:wght@400;600;700&family=Noto+Sans+Telugu:wght@400;600;700&display=swap" rel="stylesheet" />

  <script src="https://cdn.tailwindcss.com"></script>
  <script>
    tailwind.config = {{
      theme: {{ extend: {{ colors: {{ navy: {{ DEFAULT: '#0F2942', dark: '#091B2C', light: '#1B3D5E' }}, saffron: {{ DEFAULT: '#D97706', light: '#F59E0B', soft: '#FEF3C7' }}, canvas: '#F4F7FA' }} }} }}
    }};
  </script>
  <link rel="stylesheet" href="{root}assets/styles.css" />
{ld_html}
</head>
<body data-root="{root}" data-page="{esc(page_id)}" class="text-slate-700 antialiased selection:bg-amber-500 selection:text-white">

  <header class="sticky top-0 z-40 bg-white/95 backdrop-blur border-b border-slate-200 shadow-xs">
    <div class="max-w-7xl mx-auto px-3 sm:px-6 lg:px-8 h-16 flex items-center justify-between gap-2 sm:gap-4">
      <a href="{root}index.html" class="flex items-center gap-2 shrink-0 focus:outline-none">
        {LOGO_SVG}
        <div class="leading-tight">
          <div class="font-display font-extrabold text-[15px] sm:text-[17px] text-[#0F2942] tracking-tight">ExamDesk <span class="text-[#D97706]">India</span></div>
          <div class="hidden sm:block text-[10px] font-semibold uppercase tracking-wider text-slate-500" data-i18n="brandTag">Structured Govt Exam Portal</div>
        </div>
      </a>

      <nav class="hidden lg:flex items-center gap-0.5 text-sm font-medium text-slate-600" aria-label="Main navigation">
        {''.join(nav_links)}
      </nav>

      <div class="flex items-center gap-1.5 sm:gap-2 shrink-0">
        <div class="relative flex items-center">
          <svg class="w-4 h-4 text-[#0F2942] absolute left-2.5 pointer-events-none" fill="none" stroke="currentColor" stroke-width="2" viewBox="0 0 24 24" aria-hidden="true">
            <path stroke-linecap="round" stroke-linejoin="round" d="M21 12a9 9 0 01-9 9m9-9a9 9 0 00-9-9m9 9H3m9 9a9 9 0 01-9-9m9 9c1.657 0 3-4.03 3-9s-1.343-9-3-9m0 18c-1.657 0-3-4.03-3-9s1.343-9 3-9m-9 9a9 9 0 019-9"/>
          </svg>
          <select id="langSelect" aria-label="Select Language"
            class="pl-8 pr-6 py-1.5 rounded-full text-xs font-semibold border border-slate-300 bg-slate-50 hover:bg-white text-[#0F2942] focus:border-[#D97706] focus:ring-2 focus:ring-amber-100 outline-none cursor-pointer transition max-w-[140px] sm:max-w-[195px]">
            <option value="en">English</option>
            <option value="hi">हिन्दी (Hindi)</option>
            <option value="bn">বাংলা (Bengali)</option>
            <option value="te">తెలుగు (Telugu)</option>
            <option value="ta">தமிழ் (Tamil)</option>
            <option value="gu">ગુજરાતી (Gujarati)</option>
            <option value="ml">മലയാളം (Malayalam)</option>
          </select>
        </div>

        <button id="adZonesBtn" type="button"
          class="inline-flex items-center gap-1.5 px-2.5 sm:px-3 py-1.5 rounded-full text-xs font-semibold border border-slate-300 bg-white hover:bg-slate-50 text-slate-700 transition cursor-pointer">
          <span id="adDot" class="w-2 h-2 rounded-full bg-slate-400"></span>
          <span class="hidden sm:inline" data-i18n="adZonesLabel">Ad Zones</span>
        </button>
      </div>
    </div>

    <div id="langBanner" class="hidden bg-amber-50 border-t border-amber-200/80">
      <div class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-1.5 flex flex-wrap items-center justify-between gap-2 text-[11px] sm:text-xs text-amber-900">
        <div class="flex items-center gap-2">
          <span class="w-2 h-2 rounded-full bg-[#D97706] shrink-0"></span>
          <span id="langBannerText">Native UI active. Translate detailed prose via Google Translate?</span>
        </div>
        <div class="flex items-center gap-2 shrink-0">
          <button id="loadGoogleTranslateBtn" type="button" class="px-2.5 py-1 rounded-md bg-[#D97706] hover:bg-amber-700 text-white font-semibold cursor-pointer transition">Translate via Google Translate</button>
          <div id="google_translate_element" class="hidden"></div>
          <button id="dismissLangBanner" type="button" class="text-amber-700 hover:text-amber-950 font-bold px-1 cursor-pointer" aria-label="Dismiss">✕</button>
        </div>
      </div>
    </div>
  </header>

  {body_html}

  <footer class="bg-[#0F2942] text-slate-300 pt-10 pb-8 border-t border-slate-800 mt-12">
    <div class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
      <div class="grid grid-cols-2 sm:grid-cols-4 gap-6 pb-8 border-b border-white/10 text-xs">
        <div>
          <h3 class="font-display font-bold text-white text-sm mb-3" data-i18n="ftBoards">Exam Boards</h3>
          <ul class="space-y-1.5 text-slate-400">
            {footer_boards_html}
          </ul>
        </div>
        <div>
          <h3 class="font-display font-bold text-white text-sm mb-3" data-i18n="ftTools">Portal Tools</h3>
          <ul class="space-y-1.5 text-slate-400">
            <li><a href="{root}updates.html" class="hover:text-white transition" data-i18n="navUpdates">Updates</a></li>
            <li><a href="{root}exams.html" class="hover:text-white transition" data-i18n="navExams">Exams</a></li>
            <li><a href="{root}eligibility.html" class="hover:text-white transition" data-i18n="navEligibility">Eligibility</a></li>
            <li><a href="{root}compare.html" class="hover:text-white transition" data-i18n="navCompare">Compare</a></li>
            <li><a href="{root}checklist.html" class="hover:text-white transition" data-i18n="navChecklist">Checklist</a></li>
            <li><a href="{root}cutoffs.html" class="hover:text-white transition" data-i18n="navCutoffs">Cutoffs</a></li>
          </ul>
        </div>
        <div>
          <h3 class="font-display font-bold text-white text-sm mb-3" data-i18n="ftLangs">Regional Editions</h3>
          <ul class="space-y-1.5 text-slate-400">
            <li><button type="button" data-ft-lang="en" class="hover:text-white cursor-pointer">English</button></li>
            <li><button type="button" data-ft-lang="hi" class="hover:text-white cursor-pointer">हिन्दी (Hindi)</button></li>
            <li><button type="button" data-ft-lang="bn" class="hover:text-white cursor-pointer">বাংলা (Bengali)</button></li>
            <li><button type="button" data-ft-lang="te" class="hover:text-white cursor-pointer">తెలుగు (Telugu)</button></li>
            <li><button type="button" data-ft-lang="ta" class="hover:text-white cursor-pointer">தமிழ் (Tamil)</button></li>
            <li><button type="button" data-ft-lang="gu" class="hover:text-white cursor-pointer">ગુજરાતી (Gujarati)</button></li>
            <li><button type="button" data-ft-lang="ml" class="hover:text-white cursor-pointer">മലയാളം (Malayalam)</button></li>
          </ul>
        </div>
        <div>
          <h3 class="font-display font-bold text-white text-sm mb-3" data-i18n="ftPolicies">Information &amp; Policies</h3>
          <ul class="space-y-1.5 text-slate-400">
            <li><a href="{root}about.html" class="hover:text-white transition" data-i18n="polAbout">About</a></li>
            <li><a href="{root}contact.html" class="hover:text-white transition" data-i18n="polContact">Contact</a></li>
            <li><a href="{root}privacy.html" class="hover:text-white transition" data-i18n="polPrivacy">Privacy Policy</a></li>
            <li><a href="{root}editorial-policy.html" class="hover:text-white transition" data-i18n="polEditorial">Editorial Policy</a></li>
            <li><a href="{root}disclaimer.html" class="hover:text-white transition" data-i18n="polDisclaimer">Disclaimer</a></li>
          </ul>
        </div>
      </div>

      <div class="pt-6 flex flex-col md:flex-row md:items-center justify-between gap-3 text-[11px] text-slate-400">
        <p class="max-w-3xl" data-i18n="footerDisclaimer">Disclaimer: ExamDesk India is an independent educational guide. Dates, fees, vacancies, and cutoffs are indicative. Always verify latest details on the official recruitment notification before applying.</p>
        <div class="shrink-0 font-semibold text-slate-200">
          <span data-i18n="footerCopy">© 2026 ExamDesk India. All rights reserved.</span>
          <span class="block text-[10px] text-slate-400 font-normal mt-0.5">Data v{esc(cfg.get('dataVersion', '1.0'))} • Updated {esc(cfg.get('lastUpdatedDisplay', today_display()))}</span>
        </div>
      </div>
    </div>
  </footer>

  <nav class="lg:hidden fixed bottom-0 left-0 right-0 z-40 bg-white/95 backdrop-blur border-t border-slate-200 shadow-lg" aria-label="Mobile navigation">
    <div class="grid grid-cols-5 h-15 text-[10px] font-semibold">
      {''.join(mobile_html)}
    </div>
  </nav>

  <div id="toast" class="hidden fixed bottom-20 lg:bottom-6 left-1/2 -translate-x-1/2 z-[60] bg-[#0F2942] text-white px-4 py-2.5 rounded-xl shadow-xl text-xs font-semibold border border-white/15 whitespace-nowrap"></div>

  <script id="portal-data-embedded" type="application/json">{safe_json}</script>
  <script src="{root}assets/portal.js"></script>
</body>
</html>
"""


def breadcrumb_html(items: List[Tuple[str, Optional[str]]]) -> str:
    parts = []
    for idx, (label, href) in enumerate(items):
        if idx > 0:
            parts.append('<span class="text-slate-400">/</span>')
        if href:
            parts.append(f'<a href="{href}" class="hover:text-[#D97706] transition">{esc(label)}</a>')
        else:
            parts.append(f'<span class="text-[#0F2942] font-semibold">{esc(label)}</span>')
    return f'<nav aria-label="Breadcrumb" class="flex flex-wrap items-center gap-1.5 text-xs text-slate-500 mb-4">{"".join(parts)}</nav>'


def breadcrumb_jsonld(site_url: str, items: List[Tuple[str, Optional[str]]]) -> Dict[str, Any]:
    els = []
    for pos, (name, url) in enumerate(items, 1):
        entry = {"@type": "ListItem", "position": pos, "name": name}
        if url:
            entry["item"] = url if url.startswith("http") else (site_url.rstrip("/") + "/" + url.lstrip("/"))
        els.append(entry)
    return {"@type": "BreadcrumbList", "itemListElement": els}


# ---------------------------------------------------------------------------
# Page Builders
# ---------------------------------------------------------------------------
def build_home_page(data: Dict[str, Any]) -> str:
    cfg = data["config"]
    site_url = cfg["siteUrl"].rstrip("/") + "/"
    exams = data["exams"]
    updates = sorted(data.get("updates", []), key=lambda u: str(u.get("datePosted", "")), reverse=True)
    boards = []
    for e in exams:
        if e["board"] not in boards:
            boards.append(e["board"])

    top_updates_html = "\n".join(
        f"""<article class="bg-white rounded-2xl border border-slate-200 hover:border-[#D97706] p-4 flex flex-col gap-2 transition shadow-xs">
  <div class="flex items-center justify-between gap-2">
    <span class="px-2 py-0.5 rounded text-[10px] font-bold border {board_meta(u['board'])['badge_cls']}">{esc(u['board'])}</span>
    <span class="px-2 py-0.5 rounded-full text-[10px] font-bold border {status_cls(u.get('status',''))}">{esc(u.get('status',''))}</span>
  </div>
  <h3 class="font-display font-bold text-sm text-[#0F2942] leading-snug">{esc(u['title'])}</h3>
  <p class="text-[11px] text-slate-600">{esc(u.get('summary',''))}</p>
  <div class="mt-auto pt-2 border-t border-slate-100 flex items-center justify-between text-[11px]">
    <a href="exams/{esc(u['examId'])}.html" class="font-bold text-[#D97706] hover:underline">Exam Guide →</a>
    <a href="{safe_url(u.get('url'))}" target="_blank" rel="noopener noreferrer" class="font-bold text-[#059669] hover:underline">Official ↗</a>
  </div>
</article>"""
        for u in updates[:4]
    )

    board_cards_html = "\n".join(
        f"""<a href="boards/{board_meta(b)['slug']}.html" class="bg-white rounded-2xl border border-slate-200 hover:border-[#D97706] hover:shadow-md p-5 transition flex flex-col">
  <div class="flex items-center justify-between mb-2">
    <span class="px-2.5 py-0.5 rounded text-xs font-bold border {board_meta(b)['badge_cls']}">{esc(b)}</span>
    <span class="text-xs font-bold text-slate-500">{sum(1 for e in exams if e['board'] == b)} exams</span>
  </div>
  <h3 class="font-display font-bold text-base text-[#0F2942] mb-1">{esc(board_meta(b)['full'])}</h3>
  <p class="text-xs text-slate-600 leading-relaxed mb-3">{esc(board_meta(b)['summary'])}</p>
  <span class="mt-auto text-xs font-bold text-[#D97706]">Explore {esc(b)} Guide →</span>
</a>"""
        for b in boards
    )

    popular = sorted(exams, key=lambda e: e.get("pop", 0), reverse=True)[:6]
    pop_html = "\n".join(
        f"""<article class="bg-white rounded-2xl border border-slate-200 hover:border-[#D97706] hover:shadow-md p-5 transition flex flex-col">
  <div class="flex items-center justify-between gap-2 mb-2">
    <span class="px-2 py-0.5 rounded text-[10px] font-bold border {board_meta(e['board'])['badge_cls']}">{esc(e['board'])}</span>
    <span class="px-2 py-0.5 rounded-full text-[10px] font-bold border {status_cls(e.get('status','Awaited'))}">{esc(e.get('status','Awaited'))}</span>
  </div>
  <h3 class="font-display font-bold text-base text-[#0F2942] mb-1"><a href="exams/{esc(e['id'])}.html" class="hover:text-[#D97706]">{esc(e['name'])}</a></h3>
  <p class="text-xs text-slate-600 mb-3">{esc(e['overview'])}</p>
  <div class="text-xs font-semibold text-slate-700 mb-3">{esc(QUAL_SHORT.get(e['qual'], e['qual']))} • {e['minAge']}–{e['maxAge']} yrs • <span class="text-[#059669]">{esc(e['payLabel'])}</span></div>
  <div class="mt-auto pt-3 border-t border-slate-100 flex items-center justify-between">
    <button type="button" data-cmp-toggle="{esc(e['id'])}" class="px-2.5 py-1.5 rounded-lg text-[11px] font-bold border border-slate-300 bg-white text-slate-700 hover:bg-slate-50 cursor-pointer">+ Compare</button>
    <a href="exams/{esc(e['id'])}.html" class="px-3 py-1.5 rounded-lg bg-[#D97706] hover:bg-amber-700 text-white text-[11px] font-bold">Full Guide →</a>
  </div>
</article>"""
        for e in popular
    )

    hub_tiles = [
        ("updates.html", "Updates & Alerts", "Track active notices, exam windows, deadlines & results across all boards.", "bg-emerald-50 text-emerald-700 border-emerald-200"),
        ("exams.html", f"All {len(exams)} Exam Guides", "Dedicated syllabus, pattern, fee & salary pages for every major exam.", "bg-blue-50 text-blue-700 border-blue-200"),
        ("eligibility.html", "Eligibility Checker", "Filter matching exams by qualification, age & reservation relaxation.", "bg-indigo-50 text-indigo-700 border-indigo-200"),
        ("compare.html", "Compare Up to 4 Exams", "Side-by-side matrix for age, pay scale, fee, stages & official portals.", "bg-amber-50 text-amber-800 border-amber-200"),
        ("checklist.html", "Document Checklist", "Auto-saved prep list plus anti-rejection photo/certificate rules.", "bg-rose-50 text-rose-700 border-rose-200"),
        ("cutoffs.html", "Cutoff Visualizer", "Indicative category-wise normalized score ranges & trend tables.", "bg-sky-50 text-sky-700 border-sky-200"),
    ]
    tiles_html = "\n".join(
        f"""<a href="{h}" class="rounded-2xl border p-4 bg-white hover:shadow-md hover:border-[#D97706] transition flex flex-col gap-1.5">
  <span class="inline-block self-start px-2.5 py-0.5 rounded-full text-[10px] font-bold border {c}">Section</span>
  <h3 class="font-display font-bold text-sm sm:text-base text-[#0F2942]">{esc(lbl)}</h3>
  <p class="text-xs text-slate-600 leading-relaxed">{esc(desc)}</p>
</a>"""
        for h, lbl, desc, c in hub_tiles
    )

    home_faqs = [
        ("Which government exams can I apply for after 10th or 12th pass?", "After 10th pass you can apply for RRB Group D, India Post GDS, India Post MTS, SSC MTS & Havaldar, and SSC GD Constable. After 12th pass you can apply for RRB NTPC UG, RRB Technician, SSC CHSL, SSC Stenographer, and India Post Postman & Mail Guard."),
        ("How does age relaxation work for OBC, SC, ST, and PwBD categories?", "Typically OBC (Non-Creamy Layer) receives +3 years, SC/ST receives +5 years, and PwBD receives +10 years over the General upper age limit. Always verify exact cutoff dates on the official notification."),
        ("Is ExamDesk India affiliated with RRB, SSC, India Post, IBPS, or SBI?", "No. ExamDesk India is an independent, free educational guide created to help aspirants compare exams, understand patterns, and navigate straight to official government and banking recruitment websites."),
        ("Where do I check official exam dates and submit applications?", "Every exam guide links directly to the relevant official recruitment portal — such as rrbapply.gov.in, indiapost.gov.in, ssc.gov.in, ibps.in, and sbi.co.in/careers. Applications should only be submitted on those official sites."),
        ("Are all tools free and available without registration?", "Yes. Eligibility screening, 4-exam side-by-side comparison, document checklists, cutoff charts, and all 24 individual exam guides are free with no account or login needed."),
    ]
    faqs_html = "\n".join(
        f"""<details class="group bg-white rounded-2xl border border-slate-200 overflow-hidden" {'open' if i == 0 else ''}>
  <summary class="px-5 py-3.5 font-display font-bold text-sm text-[#0F2942] cursor-pointer flex items-center justify-between gap-3 list-none hover:bg-slate-50">
    <span>{esc(q)}</span><span class="text-slate-400 group-open:rotate-180 transition-transform shrink-0">▾</span>
  </summary>
  <div class="px-5 pb-4 pt-1 text-xs sm:text-sm text-slate-600 leading-relaxed border-t border-slate-100">{esc(a)}</div>
</details>"""
        for i, (q, a) in enumerate(home_faqs)
    )

    body = f"""
  <section class="hero-bg text-white">
    <div class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 pt-10 pb-12 sm:pt-14 sm:pb-14">
      <div class="max-w-3xl mx-auto text-center">
        <div class="inline-flex flex-wrap items-center justify-center gap-2 px-3.5 py-1.5 rounded-full bg-white/10 border border-white/15 text-xs font-semibold text-amber-300 mb-5">
          <span class="w-2 h-2 rounded-full bg-emerald-400"></span>
          <span>Official-Pattern Structured Guide • {len(boards)} Major Boards • {len(exams)} Dedicated Exam Guides</span>
        </div>
        <h1 class="font-display text-3xl sm:text-4xl lg:text-[44px] font-extrabold tracking-tight leading-[1.16] text-white" data-i18n="heroTitle">
          Every Major RRB, India Post, SSC, IBPS &amp; SBI Exam — All in One Place
        </h1>
        <p class="mt-4 text-sm sm:text-base text-slate-300 leading-relaxed max-w-2xl mx-auto" data-i18n="heroSub">
          Check your eligibility instantly, compare up to 4 exams side by side, explore syllabus &amp; historical cutoffs, and prepare your documents in 7 Indian languages.
        </p>

        <div class="mt-7 relative max-w-2xl mx-auto text-left">
          <div class="flex items-center bg-white rounded-2xl shadow-2xl shadow-black/30 p-1.5">
            <svg class="w-5 h-5 text-slate-400 ml-3 shrink-0" fill="none" stroke="currentColor" stroke-width="2" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" d="M21 21l-4.35-4.35M17 11a6 6 0 11-12 0 6 6 0 0112 0z"/></svg>
            <input id="heroSearch" type="search" autocomplete="off" class="w-full px-3 py-2.5 text-sm sm:text-base text-slate-900 placeholder:text-slate-400 bg-transparent focus:outline-none" placeholder="Search exam, board, or qualification (e.g. NTPC, GDS, 10th, CGL)..." />
            <button id="heroSearchBtn" type="button" class="px-4 sm:px-5 py-2.5 rounded-xl bg-[#D97706] hover:bg-amber-700 text-white text-sm font-bold shrink-0 cursor-pointer transition" data-i18n="searchBtn">Search</button>
          </div>
          <div id="searchDropdown" class="hidden absolute left-0 right-0 mt-2 bg-white rounded-2xl shadow-2xl border border-slate-200 overflow-hidden z-30 max-h-80 overflow-y-auto thin-scroll"></div>
        </div>

        <div class="mt-7 grid grid-cols-2 sm:grid-cols-4 gap-3 max-w-2xl mx-auto">
          <div class="rounded-xl bg-white/10 border border-white/15 px-3 py-2.5"><div class="font-display font-extrabold text-xl text-white">{len(exams)}</div><div class="text-[11px] text-slate-300" data-i18n="statExams">Structured Exams</div></div>
          <div class="rounded-xl bg-white/10 border border-white/15 px-3 py-2.5"><div class="font-display font-extrabold text-xl text-white">{len(boards)}</div><div class="text-[11px] text-slate-300" data-i18n="statBoards">Major Boards</div></div>
          <div class="rounded-xl bg-white/10 border border-white/15 px-3 py-2.5"><div class="font-display font-extrabold text-xl text-amber-300">7</div><div class="text-[11px] text-slate-300" data-i18n="statLangs">Indian Languages</div></div>
          <div class="rounded-xl bg-white/10 border border-white/15 px-3 py-2.5"><div class="font-display font-extrabold text-sm sm:text-base text-emerald-300 pt-0.5">{esc(cfg.get('lastUpdatedDisplay', today_display()))}</div><div class="text-[11px] text-slate-300" data-i18n="statUpdated">Last Updated</div></div>
        </div>
      </div>
    </div>
  </section>

  {render_ad_slot('adSlotTop', 'leaderboard')}

  <main class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-6 space-y-12">

    <section>
      <div class="flex items-end justify-between gap-3 mb-4">
        <div>
          <h2 class="font-display text-2xl font-extrabold text-[#0F2942]">Explore Portal Sections</h2>
          <p class="text-xs sm:text-sm text-slate-600">Dedicated, fast-loading pages for every tool and exam category.</p>
        </div>
      </div>
      <div class="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-4">
        {tiles_html}
      </div>
    </section>

    <section>
      <div class="flex items-end justify-between gap-3 mb-4">
        <div>
          <h2 class="font-display text-2xl font-extrabold text-[#0F2942]" data-i18n="updTitle">Latest Updates &amp; Exam Alerts</h2>
          <p class="text-xs sm:text-sm text-slate-600">Recent status highlights across central government and banking exams.</p>
        </div>
        <a href="updates.html" class="text-xs font-bold text-[#D97706] hover:underline shrink-0">View All {len(updates)} Updates →</a>
      </div>
      <div class="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-3.5">
        {top_updates_html}
      </div>
    </section>

    <section>
      <div class="flex items-end justify-between gap-3 mb-4">
        <div>
          <h2 class="font-display text-2xl font-extrabold text-[#0F2942]">Browse by Recruiting Board</h2>
          <p class="text-xs sm:text-sm text-slate-600">Dedicated hub guides for each major Indian recruitment authority.</p>
        </div>
      </div>
      <div class="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-5 gap-4">
        {board_cards_html}
      </div>
    </section>

    <section>
      <div class="flex items-end justify-between gap-3 mb-4">
        <div>
          <h2 class="font-display text-2xl font-extrabold text-[#0F2942]">Popular Exam Guides</h2>
          <p class="text-xs sm:text-sm text-slate-600">Detailed standalone guides covering eligibility, syllabus, salary, dates &amp; application steps.</p>
        </div>
        <a href="exams.html" class="text-xs font-bold text-[#D97706] hover:underline shrink-0">Browse All {len(exams)} Exams →</a>
      </div>
      <div class="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4 sm:gap-5">
        {pop_html}
      </div>
    </section>

    {render_ad_slot('adSlotMid', 'rectangle')}

    <section class="bg-white rounded-2xl border border-slate-200 p-6 sm:p-8 prose-block max-w-none">
      <h2>How ExamDesk India Helps Government &amp; Banking Job Aspirants</h2>
      <p>Preparing for Indian competitive examinations requires tracking notifications across multiple authorities—Railways (RRB), India Post, Staff Selection Commission (SSC), IBPS, and State Bank of India (SBI)—each with distinct qualification thresholds, age relaxation rules, exam patterns, and application fees. ExamDesk India brings these 24 core recruitment pathways together into clean, structured, individually indexed guides so students spend less time decoding fragmented circulars and more time studying.</p>
      <p>Unlike single-page directories that hide critical information inside popups, every exam, board, tool, and policy on ExamDesk India has its own dedicated page. Use the <a href="eligibility.html" class="text-[#D97706] font-semibold underline">Eligibility Checker</a> to shortlist exams matching your qualification and category, open the <a href="compare.html" class="text-[#D97706] font-semibold underline">Comparison Matrix</a> to weigh salary scales and exam stages side by side, and review the <a href="checklist.html" class="text-[#D97706] font-semibold underline">Document Readiness Checklist</a> before uploading scans on application day.</p>
      <h3>Committed to Verified, Independent Guidance</h3>
      <p>All guidance on this portal is written independently for educational planning. Dates, vacancies, and cutoffs are updated periodically and always link directly to the official recruitment board portal. For full details on sourcing and verification, read our <a href="editorial-policy.html" class="text-[#D97706] font-semibold underline">Editorial Policy</a>, <a href="about.html" class="text-[#D97706] font-semibold underline">About page</a>, and <a href="disclaimer.html" class="text-[#D97706] font-semibold underline">Disclaimer</a>.</p>
    </section>

    <section>
      <div class="mb-4">
        <h2 class="font-display text-2xl font-extrabold text-[#0F2942]" data-i18n="faqTitle">Frequently Asked Questions</h2>
      </div>
      <div id="homeFaqList" class="space-y-2.5">
        {faqs_html}
      </div>
    </section>

    {render_ad_slot('adSlotBottom', 'leaderboard')}
  </main>"""

    ld = [
        {
            "@type": "WebSite",
            "name": cfg.get("siteName", "ExamDesk India"),
            "url": site_url,
            "inLanguage": ["en-IN", "hi-IN", "bn-IN", "te-IN", "ta-IN", "gu-IN", "ml-IN"],
            "dateModified": cfg.get("lastUpdated", today_iso()),
            "potentialAction": {
                "@type": "SearchAction",
                "target": f"{site_url}exams.html?q={{search_term_string}}",
                "query-input": "required name=search_term_string",
            },
        },
        {
            "@type": "FAQPage",
            "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in home_faqs],
        },
    ]
    return render_page(
        data=data, rel_path="index.html", root="./", page_id="home", active_nav="home",
        title="ExamDesk India — Guide to RRB, India Post, SSC, IBPS & SBI Exams",
        description="Structured multi-language portal with 24 dedicated guides for RRB, India Post, SSC, IBPS & SBI exams, live alerts, eligibility checker, comparison matrix, cutoffs, and document checklist.",
        body_html=body, jsonld_items=ld,
    )


def build_updates_page(data: Dict[str, Any]) -> str:
    cfg = data["config"]
    updates = sorted(data.get("updates", []), key=lambda u: str(u.get("datePosted", "")), reverse=True)
    cards = "\n".join(
        f"""<article class="bg-white rounded-2xl border border-slate-200 hover:border-[#D97706] p-5 flex flex-col gap-2.5 transition shadow-xs">
  <div class="flex items-center justify-between gap-2">
    <span class="px-2 py-0.5 rounded text-[10px] font-bold border {board_meta(u['board'])['badge_cls']}">{esc(u['board'])}</span>
    <span class="px-2 py-0.5 rounded-full text-[10px] font-bold border {status_cls(u.get('status',''))}">{esc(u.get('status',''))}</span>
  </div>
  <h2 class="font-display font-bold text-base text-[#0F2942] leading-snug">{esc(u['title'])}</h2>
  <p class="text-xs text-slate-600 leading-relaxed">{esc(u.get('summary',''))}</p>
  <div class="text-xs text-slate-500 space-y-1 mt-auto pt-3 border-t border-slate-100">
    {f'<div><strong>Exam Date:</strong> {esc(u["examDate"])}</div>' if u.get('examDate') else ''}
    {f'<div><strong>Deadline:</strong> {esc(u["deadline"])}</div>' if u.get('deadline') else ''}
    {f'<div><strong>Vacancies:</strong> {esc(u["vacancies"])}</div>' if u.get('vacancies') else ''}
  </div>
  <div class="flex items-center justify-between gap-2 pt-2">
    {f'<a href="exams/{esc(u["examId"])}.html" class="text-xs font-bold text-[#D97706] hover:underline">View Details →</a>' if u.get('examId') else '<span></span>'}
    <a href="{safe_url(u.get('url'))}" target="_blank" rel="noopener noreferrer" class="text-xs font-bold text-[#059669] hover:underline">Official Site ↗</a>
  </div>
</article>"""
        for u in updates
    )
    body = f"""
  <main class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8 space-y-8">
    {breadcrumb_html([("Home", "index.html"), ("Latest Updates & Exam Alerts", None)])}
    <div class="bg-white rounded-2xl border border-slate-200 p-6 shadow-xs">
      <div class="text-xs font-bold uppercase tracking-wider text-[#059669] mb-1">Updated {esc(cfg.get('lastUpdatedDisplay', today_display()))}</div>
      <h1 class="font-display text-3xl font-extrabold text-[#0F2942]" data-i18n="updTitle">Latest Updates &amp; Exam Alerts</h1>
      <p class="text-sm text-slate-600 mt-2 max-w-3xl">Track ongoing notifications, exam schedules, application deadlines, and published shortlist results across RRB, India Post, SSC, IBPS, and SBI. Always confirm final dates on the linked official board portal.</p>
      <div class="mt-5 space-y-3 pt-4 border-t border-slate-100">
        <div class="flex items-center gap-1.5 overflow-x-auto no-scrollbar pb-1" id="updateStatusPills"></div>
        <div class="flex flex-wrap items-center justify-between gap-2">
          <div class="flex items-center gap-1.5 overflow-x-auto no-scrollbar pb-1" id="updateBoardPills"></div>
          <span class="text-xs font-semibold text-slate-500">Showing <strong id="updateCount" class="text-[#0F2942]">{len(updates)}</strong> updates</span>
        </div>
      </div>
    </div>

    {render_ad_slot('adSlotTop', 'leaderboard')}

    <div id="updatesGrid" class="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4 sm:gap-5">
      {cards}
    </div>

    <section class="bg-white rounded-2xl border border-slate-200 p-6 prose-block">
      <h2>How to Use These Exam Alerts Safely</h2>
      <p>Each alert card tracks the current recruitment status—<strong>Open</strong> (accepting forms), <strong>Ongoing</strong> (exam cycle in progress), <strong>Upcoming</strong> (scheduled next stage), <strong>Result Out</strong> (shortlist or final result live), <strong>Awaited</strong> (notice expected), or <strong>Completed</strong>. Recruitment calendars are occasionally revised due to administrative reasons, so always treat the official notice linked on each card as final authority.</p>
      <ul>
        <li><strong>Railways (RRB):</strong> Centralized notices hosted at <a href="https://www.rrbapply.gov.in/" target="_blank" rel="noopener noreferrer" class="text-blue-600 underline">rrbapply.gov.in</a>.</li>
        <li><strong>India Post GDS:</strong> Merit lists and engagements at <a href="https://www.indiapost.gov.in/gdsonlineengagement" target="_blank" rel="noopener noreferrer" class="text-blue-600 underline">indiapost.gov.in/gdsonlineengagement</a>.</li>
        <li><strong>Staff Selection Commission (SSC):</strong> Calendars and corrigenda at <a href="https://ssc.gov.in/" target="_blank" rel="noopener noreferrer" class="text-blue-600 underline">ssc.gov.in</a>.</li>
        <li><strong>IBPS &amp; SBI:</strong> Banking notifications at <a href="https://www.ibps.in/" target="_blank" rel="noopener noreferrer" class="text-blue-600 underline">ibps.in</a> and <a href="https://sbi.co.in/careers" target="_blank" rel="noopener noreferrer" class="text-blue-600 underline">sbi.co.in/careers</a>.</li>
      </ul>
    </section>

    {render_ad_slot('adSlotBottom', 'leaderboard')}
  </main>"""
    ld = [breadcrumb_jsonld(cfg["siteUrl"], [("Home", "index.html"), ("Updates", "updates.html")])]
    return render_page(
        data=data, rel_path="updates.html", root="./", page_id="updates", active_nav="updates",
        title="Latest Govt Exam Updates & Alerts 2026–2027 | ExamDesk India",
        description="Filter ongoing recruitment notices, exam dates, deadlines, and result updates for RRB, India Post, SSC, IBPS, and SBI exams.",
        body_html=body, jsonld_items=ld,
    )


def build_exams_page(data: Dict[str, Any]) -> str:
    cfg = data["config"]
    exams = sorted(data["exams"], key=lambda e: e.get("pop", 0), reverse=True)
    cards = "\n".join(
        f"""<article class="bg-white rounded-2xl border border-slate-200 hover:border-[#D97706] hover:shadow-md transition p-5 flex flex-col">
  <div class="flex items-center justify-between gap-2 mb-2">
    <div class="flex items-center gap-1.5 flex-wrap">
      <span class="px-2 py-0.5 rounded text-[10px] font-bold border {board_meta(e['board'])['badge_cls']}">{esc(e['board'])}</span>
      <span class="px-2 py-0.5 rounded-full text-[10px] font-bold border {status_cls(e.get('status','Awaited'))}">{esc(e.get('status','Awaited'))}</span>
    </div>
    <span class="text-[10px] font-semibold text-emerald-700 bg-emerald-50 border border-emerald-200 px-2 py-0.5 rounded">{esc(FREQ_LABELS.get(e.get('freqKey','freqAnnual'),'Annual'))}</span>
  </div>
  <h2 class="font-display font-bold text-[#0F2942] text-base leading-snug mb-1"><a href="exams/{esc(e['id'])}.html" class="hover:text-[#D97706]">{esc(e['name'])}</a></h2>
  <p class="text-xs text-slate-500 mb-3">{esc(e['overview'])}</p>
  <div class="grid grid-cols-2 gap-2 text-xs mb-3">
    <div class="bg-slate-50 rounded-lg p-2 border border-slate-100"><div class="text-[10px] text-slate-400 font-semibold">Qualification</div><div class="font-bold text-slate-800">{esc(QUAL_SHORT.get(e['qual'], e['qual']))}</div></div>
    <div class="bg-slate-50 rounded-lg p-2 border border-slate-100"><div class="text-[10px] text-slate-400 font-semibold">Age Limit</div><div class="font-bold text-slate-800">{e['minAge']}–{e['maxAge']} yrs</div></div>
    <div class="bg-slate-50 rounded-lg p-2 border border-slate-100 col-span-2"><div class="text-[10px] text-slate-400 font-semibold">Pay Scale</div><div class="font-bold text-[#059669]">{esc(e['payLabel'])}</div></div>
  </div>
  <div class="text-[11px] text-slate-600 mb-3"><strong>Selection Mode:</strong> {esc(e['stages'])}</div>
  <div class="mt-auto pt-3 border-t border-slate-100 flex items-center justify-between gap-2">
    <button type="button" data-cmp-toggle="{esc(e['id'])}" class="px-2.5 py-1.5 rounded-lg text-[11px] font-bold border border-slate-300 bg-white text-slate-700 hover:bg-slate-50 cursor-pointer">+ Compare</button>
    <a href="exams/{esc(e['id'])}.html" class="px-3 py-1.5 rounded-lg bg-[#D97706] hover:bg-amber-700 text-white text-[11px] font-bold">View Details →</a>
  </div>
</article>"""
        for e in exams
    )
    body = f"""
  <main class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8 space-y-6">
    {breadcrumb_html([("Home", "index.html"), ("All Exam Guides", None)])}
    <div class="flex flex-col sm:flex-row sm:items-end justify-between gap-3">
      <div>
        <h1 class="font-display text-3xl font-extrabold text-[#0F2942]" data-i18n="dirTitle">Structured Exam Directory</h1>
        <p class="text-sm text-slate-600 mt-1">All {len(exams)} major government and banking exams — each linked to its own dedicated syllabus, eligibility, salary &amp; application guide.</p>
      </div>
      <div class="text-xs font-semibold text-slate-600 bg-white border border-slate-200 px-3 py-1.5 rounded-full self-start">
        <span data-i18n="showingLabel">Showing</span>: <strong id="examCount" class="text-[#0F2942]">{len(exams)}</strong> / <span id="examTotal">{len(exams)}</span>
      </div>
    </div>

    <div class="bg-white rounded-2xl border border-slate-200 p-4 shadow-xs space-y-3.5">
      <div class="relative">
        <div class="flex items-center border border-slate-300 rounded-xl bg-slate-50 focus-within:border-[#D97706] focus-within:bg-white p-1">
          <input id="heroSearch" type="search" autocomplete="off" class="w-full px-3 py-1.5 text-sm bg-transparent outline-none" placeholder="Search exam, board, or qualification..." />
          <button id="heroSearchBtn" type="button" class="px-4 py-1.5 rounded-lg bg-[#D97706] text-white text-xs font-bold cursor-pointer" data-i18n="searchBtn">Search</button>
        </div>
        <div id="searchDropdown" class="hidden absolute left-0 right-0 mt-1 bg-white rounded-xl shadow-xl border border-slate-200 z-30 max-h-72 overflow-y-auto"></div>
      </div>
      <div id="boardPills" class="flex items-center gap-2 overflow-x-auto no-scrollbar pb-1"></div>
      <div class="flex flex-col sm:flex-row sm:items-center justify-between gap-3 pt-2.5 border-t border-slate-100">
        <div class="flex items-center gap-1.5 flex-wrap">
          <span class="text-[11px] font-bold uppercase tracking-wider text-slate-400 mr-1" data-i18n="qualFilterLabel">Qualification:</span>
          <button type="button" data-qual-pill="all" class="qual-pill px-2.5 py-1 rounded-lg text-xs font-semibold bg-[#0F2942] text-white cursor-pointer" data-i18n="allOpt">All</button>
          <button type="button" data-qual-pill="10" class="qual-pill px-2.5 py-1 rounded-lg text-xs font-semibold bg-slate-100 text-slate-700 cursor-pointer" data-i18n="q10">10th Pass</button>
          <button type="button" data-qual-pill="12" class="qual-pill px-2.5 py-1 rounded-lg text-xs font-semibold bg-slate-100 text-slate-700 cursor-pointer" data-i18n="q12">12th Pass</button>
          <button type="button" data-qual-pill="iti" class="qual-pill px-2.5 py-1 rounded-lg text-xs font-semibold bg-slate-100 text-slate-700 cursor-pointer" data-i18n="qIti">ITI / Diploma</button>
          <button type="button" data-qual-pill="grad" class="qual-pill px-2.5 py-1 rounded-lg text-xs font-semibold bg-slate-100 text-slate-700 cursor-pointer" data-i18n="qGrad">Graduate</button>
        </div>
        <div class="flex items-center gap-2 shrink-0">
          <label for="sortSelect" class="text-xs font-semibold text-slate-500" data-i18n="sortLabel">Sort:</label>
          <select id="sortSelect" class="rounded-lg border border-slate-300 bg-slate-50 px-2.5 py-1.5 text-xs font-semibold text-slate-800 outline-none">
            <option value="popular" data-i18n="sortPopular">Popular</option>
            <option value="pay" data-i18n="sortPay">Pay Scale (High → Low)</option>
            <option value="qual" data-i18n="sortQual">Qualification (Low → High)</option>
          </select>
          <button id="resetFiltersBtn" type="button" class="text-xs font-semibold text-[#D97706] hover:underline cursor-pointer" data-i18n="resetBtn">Reset</button>
        </div>
      </div>
    </div>

    {render_ad_slot('adSlotTop', 'leaderboard')}

    <div id="examGrid" class="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4 sm:gap-5">
      {cards}
    </div>

    {render_ad_slot('adSlotBottom', 'leaderboard')}
  </main>"""
    ld = [breadcrumb_jsonld(cfg["siteUrl"], [("Home", "index.html"), ("Exams", "exams.html")])]
    return render_page(
        data=data, rel_path="exams.html", root="./", page_id="exams", active_nav="exams",
        title="All 24 Government & Banking Exam Guides (RRB, India Post, SSC, IBPS, SBI) | ExamDesk India",
        description="Browse and filter complete guides for 24 major Indian government and banking exams by board, qualification, age limit, and salary.",
        body_html=body, jsonld_items=ld,
    )


def build_eligibility_page(data: Dict[str, Any]) -> str:
    cfg = data["config"]
    exams = data["exams"]
    qual_groups = [
        ("10", "10th Pass (Matric / SSLC) Exams", "Entry-level railway, postal, SSC, and paramilitary roles open to candidates who have passed Class 10 from a recognized board."),
        ("12", "12th Pass (Higher Secondary) Exams", "Clerical, data-entry, stenography, and postal delivery posts open after completing Class 12."),
        ("iti", "ITI / Diploma Technical Exams", "Locomotive running and technical maintenance cadres requiring ITI/Act Apprenticeship, 3-year diploma, or relevant PCM stream."),
        ("grad", "Graduate (Any Discipline) Exams", "Premier administrative, officer, inspector, clerical banking, and railway non-technical categories open to graduates."),
        ("spec", "Engineering / Specialist Degree Exams", "Technical engineer, specialist officer (IT, Law, Agri, HR, Risk), and experienced banking officer posts."),
    ]
    tables_html = []
    for qk, heading, intro in qual_groups:
        grp = [e for e in exams if e["qual"] == qk]
        if not grp:
            continue
        rows = "\n".join(
            f"""<tr class="hover:bg-slate-50">
  <td class="px-4 py-2.5 font-bold text-[#0F2942]"><a href="exams/{esc(e['id'])}.html" class="hover:text-[#D97706] hover:underline">{esc(e['name'])}</a></td>
  <td class="px-4 py-2.5">{esc(e['board'])}</td>
  <td class="px-4 py-2.5">{e['minAge']}–{e['maxAge']} yrs</td>
  <td class="px-4 py-2.5 text-[#059669] font-semibold">{esc(e['payLabel'])}</td>
</tr>"""
            for e in grp
        )
        tables_html.append(f"""
<div class="bg-white rounded-2xl border border-slate-200 overflow-hidden">
  <div class="p-4 sm:p-5 bg-slate-50 border-b border-slate-200">
    <h3 class="font-display font-bold text-base sm:text-lg text-[#0F2942]">{esc(heading)} ({len(grp)})</h3>
    <p class="text-xs text-slate-600 mt-0.5">{esc(intro)}</p>
  </div>
  <div class="overflow-x-auto"><table class="w-full text-left text-xs sm:text-sm border-collapse min-w-[560px]">
    <thead class="bg-white border-b border-slate-200 text-[11px] uppercase text-slate-500"><tr><th class="px-4 py-2.5">Exam</th><th class="px-4 py-2.5">Board</th><th class="px-4 py-2.5">Age (UR)</th><th class="px-4 py-2.5">Indicative Pay</th></tr></thead>
    <tbody class="divide-y divide-slate-100">{rows}</tbody>
  </table></div>
</div>""")

    body = f"""
  <main class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8 space-y-8">
    {breadcrumb_html([("Home", "index.html"), ("Eligibility Checker", None)])}

    <div class="bg-white rounded-2xl border border-slate-200 shadow-sm overflow-hidden">
      <div class="bg-gradient-to-r from-[#0F2942] to-[#1B3D5E] px-6 py-6 text-white">
        <div class="text-[11px] font-bold uppercase tracking-wider text-amber-300 mb-1" data-i18n="eligTag">Interactive Screening Tool</div>
        <h1 class="font-display text-2xl sm:text-3xl font-extrabold" data-i18n="eligTitle">Instant Exam Eligibility Checker</h1>
        <p class="text-xs sm:text-sm text-slate-300 mt-1 max-w-2xl" data-i18n="eligSub">Enter your education, age, category, and preferred sector to instantly see which exams you qualify for with age-relaxation breakdown.</p>
      </div>
      <form id="eligForm" class="p-5 sm:p-7 space-y-4">
        <div class="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-5 gap-4">
          <div>
            <label for="eligQual" class="block text-xs font-bold text-slate-700 mb-1" data-i18n="eligQualLbl">Education Qualification</label>
            <select id="eligQual" class="w-full rounded-xl border border-slate-300 px-3 py-2.5 text-sm bg-white outline-none focus:border-[#D97706]">
              <option value="10" data-i18n="q10">10th Pass</option>
              <option value="12" data-i18n="q12">12th Pass</option>
              <option value="iti" data-i18n="qIti">ITI / Diploma</option>
              <option value="grad" selected data-i18n="qGrad">Graduate</option>
              <option value="spec" data-i18n="qSpec">Engineering / Specialist</option>
            </select>
          </div>
          <div>
            <label for="eligAge" class="block text-xs font-bold text-slate-700 mb-1" data-i18n="eligAgeLbl">Your Age (Years)</label>
            <input id="eligAge" type="number" min="15" max="60" value="23" required class="w-full rounded-xl border border-slate-300 px-3 py-2.5 text-sm outline-none focus:border-[#D97706]" />
          </div>
          <div>
            <label for="eligCat" class="block text-xs font-bold text-slate-700 mb-1" data-i18n="eligCatLbl">Reservation Category</label>
            <select id="eligCat" class="w-full rounded-xl border border-slate-300 px-3 py-2.5 text-sm bg-white outline-none focus:border-[#D97706]">
              <option value="GEN">General / UR (+0)</option>
              <option value="EWS">EWS (+0)</option>
              <option value="OBC">OBC-NCL (+3 yrs)</option>
              <option value="SC">SC (+5 yrs)</option>
              <option value="ST">ST (+5 yrs)</option>
              <option value="PWBD">PwBD (+10 yrs)</option>
            </select>
          </div>
          <div>
            <label for="eligSector" class="block text-xs font-bold text-slate-700 mb-1" data-i18n="eligSectorLbl">Preferred Sector</label>
            <select id="eligSector" class="w-full rounded-xl border border-slate-300 px-3 py-2.5 text-sm bg-white outline-none focus:border-[#D97706]">
              <option value="ALL" data-i18n="secAll">All Sectors</option>
              <option value="RRB" data-i18n="secRrb">Railways (RRB)</option>
              <option value="India Post" data-i18n="secPost">Postal (India Post)</option>
              <option value="SSC" data-i18n="secSsc">SSC (Central Govt)</option>
              <option value="BANK" data-i18n="secBank">Banking (IBPS &amp; SBI)</option>
            </select>
          </div>
          <div class="flex items-end">
            <button type="submit" class="w-full py-2.5 px-4 rounded-xl bg-[#059669] hover:bg-emerald-700 text-white text-sm font-bold shadow-xs cursor-pointer transition" data-i18n="eligBtn">Check Eligibility</button>
          </div>
        </div>
        <p class="text-[11px] text-slate-500" data-i18n="eligNote">* Indicative age relaxation shown (OBC +3, SC/ST +5, PwBD +10 yrs). Verify latest details on the official recruitment notification.</p>
      </form>
      <div id="eligResultsArea" class="hidden border-t border-slate-200 bg-[#F4F7FA] p-5 sm:p-7">
        <h2 class="font-display font-bold text-base text-[#0F2942] mb-4" id="eligSummaryTitle"></h2>
        <div id="eligResultsGrid" class="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-3.5"></div>
      </div>
    </div>

    {render_ad_slot('adSlotTop', 'leaderboard')}

    <section class="bg-white rounded-2xl border border-slate-200 p-6 prose-block">
      <h2>Understanding Standard Age Relaxation Rules</h2>
      <p>Central government ministries, Railway Recruitment Boards, and public-sector banking exams generally provide upper-age-limit relaxation above the Unreserved (UR) ceiling based on reservation category. Exact cut-off reference dates (for example, 1 January or 1 August of the recruitment year) vary by notice, so treat the table below as indicative planning guidance.</p>
      <div class="overflow-x-auto my-4">
        <table class="w-full text-left text-xs sm:text-sm border border-slate-200 rounded-xl overflow-hidden">
          <thead class="bg-slate-100"><tr><th class="px-4 py-2.5">Category</th><th class="px-4 py-2.5">Typical Upper Age Relaxation</th><th class="px-4 py-2.5">Required Supporting Proof</th></tr></thead>
          <tbody class="divide-y divide-slate-100">
            <tr><td class="px-4 py-2 font-bold">General / UR &amp; EWS</td><td class="px-4 py-2">No age relaxation (+0 yrs)</td><td class="px-4 py-2">10th Matric DOB proof (EWS cert for reservation)</td></tr>
            <tr><td class="px-4 py-2 font-bold">OBC (Non-Creamy Layer)</td><td class="px-4 py-2">+3 years (typically)</td><td class="px-4 py-2">Valid Central Govt OBC-NCL certificate</td></tr>
            <tr><td class="px-4 py-2 font-bold">SC / ST</td><td class="px-4 py-2">+5 years (typically)</td><td class="px-4 py-2">Standard Caste / Tribe certificate</td></tr>
            <tr><td class="px-4 py-2 font-bold">PwBD (UR)</td><td class="px-4 py-2">+10 years (typically; cumulative in many notices)</td><td class="px-4 py-2">Valid Disability certificate (≥40%)</td></tr>
            <tr><td class="px-4 py-2 font-bold">Ex-Servicemen</td><td class="px-4 py-2">Military service rendered + 3 yrs (post-wise rules)</td><td class="px-4 py-2">Discharge book / Service certificate</td></tr>
          </tbody>
        </table>
      </div>
    </section>

    <section class="space-y-5">
      <h2 class="font-display text-2xl font-extrabold text-[#0F2942]">Exams Grouped by Minimum Qualification</h2>
      {''.join(tables_html)}
    </section>

    {render_ad_slot('adSlotBottom', 'leaderboard')}
  </main>"""
    ld = [breadcrumb_jsonld(cfg["siteUrl"], [("Home", "index.html"), ("Eligibility Checker", "eligibility.html")])]
    return render_page(
        data=data, rel_path="eligibility.html", root="./", page_id="eligibility", active_nav="eligibility",
        title="Govt Exam Eligibility Checker & Age Relaxation Guide | ExamDesk India",
        description="Check which RRB, India Post, SSC, IBPS, and SBI exams you qualify for based on 10th, 12th, ITI, Graduate, age, and reservation category.",
        body_html=body, jsonld_items=ld,
    )


def build_compare_page(data: Dict[str, Any]) -> str:
    cfg = data["config"]
    flagship = [next((e for e in data["exams"] if e["id"] == eid), None) for eid in ["ssc-cgl", "rrb-ntpc", "ibps-po", "sbi-po"]]
    flagship = [e for e in flagship if e]
    rows_def = [
        ("Board", lambda e: esc(e["board"])),
        ("Qualification", lambda e: esc(QUAL_SHORT.get(e["qual"], e["qual"]))),
        ("Age Limit (UR)", lambda e: f"{e['minAge']}–{e['maxAge']} yrs"),
        ("Pay Scale", lambda e: f'<strong class="text-[#059669]">{esc(e["payLabel"])}</strong>'),
        ("Selection Stages", lambda e: esc(e["stages"])),
        ("Application Fee", lambda e: esc(e["fee"])),
    ]
    pre_rows = "\n".join(
        f'<tr><td class="py-3 px-4 sticky-col border-r border-slate-100 font-bold text-slate-600 text-xs">{lbl}</td>'
        + "".join(f'<td class="py-3 px-4 text-slate-700">{fn(e)}</td>' for e in flagship)
        + "</tr>"
        for lbl, fn in rows_def
    )
    body = f"""
  <main class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8 space-y-8">
    {breadcrumb_html([("Home", "index.html"), ("Compare Exams", None)])}

    <div class="bg-white rounded-2xl border border-slate-200 shadow-sm overflow-hidden">
      <div class="p-5 sm:p-6 border-b border-slate-100 flex flex-col sm:flex-row sm:items-center justify-between gap-3">
        <div>
          <h1 class="font-display text-2xl sm:text-3xl font-extrabold text-[#0F2942]" data-i18n="cmpTitle">Side-by-Side Comparison Matrix</h1>
          <p class="text-xs sm:text-sm text-slate-600 mt-1" data-i18n="cmpSub">Compare up to 4 exams simultaneously across qualification, age, pay scale, fee, stages &amp; official portal.</p>
        </div>
        <div class="flex items-center gap-2 shrink-0">
          <button id="printCompareBtn" type="button" class="px-3 py-2 rounded-xl border border-slate-300 bg-white hover:bg-slate-50 text-xs font-semibold text-slate-700 cursor-pointer" data-i18n="printBtn">Print</button>
          <button id="clearCompareBtn" type="button" class="px-3 py-2 rounded-xl bg-[#0F2942] hover:bg-[#1B3D5E] text-white text-xs font-bold cursor-pointer" data-i18n="clearBtn">Clear All</button>
        </div>
      </div>

      <div class="p-4 sm:px-6 bg-slate-50 border-b border-slate-200 grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-3">
        <select id="cmpSlot0" aria-label="Select Exam 1" class="cmp-slot rounded-xl border border-slate-300 bg-white px-3 py-2 text-xs font-semibold text-slate-800 outline-none focus:border-[#D97706]"></select>
        <select id="cmpSlot1" aria-label="Select Exam 2" class="cmp-slot rounded-xl border border-slate-300 bg-white px-3 py-2 text-xs font-semibold text-slate-800 outline-none focus:border-[#D97706]"></select>
        <select id="cmpSlot2" aria-label="Select Exam 3" class="cmp-slot rounded-xl border border-slate-300 bg-white px-3 py-2 text-xs font-semibold text-slate-800 outline-none focus:border-[#D97706]"></select>
        <select id="cmpSlot3" aria-label="Select Exam 4" class="cmp-slot rounded-xl border border-slate-300 bg-white px-3 py-2 text-xs font-semibold text-slate-800 outline-none focus:border-[#D97706]"></select>
      </div>

      <div class="overflow-x-auto thin-scroll">
        <table class="w-full text-left border-collapse min-w-[760px]">
          <thead id="cmpThead">
            <tr class="bg-slate-100 border-b border-slate-200 text-xs">
              <th class="py-3 px-4 sticky-col border-r border-slate-200 text-[11px] font-bold uppercase text-slate-600">Parameter</th>
              {''.join(f'<th class="py-3 px-4 font-display font-bold text-[#0F2942] min-w-[170px]"><a href="exams/{esc(e["id"])}.html">{esc(e["name"])}</a></th>' for e in flagship)}
            </tr>
          </thead>
          <tbody id="cmpTbody" class="divide-y divide-slate-100 text-xs sm:text-[13px]">{pre_rows}</tbody>
        </table>
      </div>
    </div>

    {render_ad_slot('adSlotTop', 'leaderboard')}

    <section class="bg-white rounded-2xl border border-slate-200 p-6 prose-block">
      <h2>Popular Comparison Ideas</h2>
      <p>Not sure which exam track fits your strengths? Use these quick presets to compare closely aligned options side by side:</p>
      <div class="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-3 not-prose mt-3">
        <a href="compare.html?ids=ssc-cgl,rrb-ntpc,ibps-po,sbi-po" class="p-4 rounded-xl bg-slate-50 border border-slate-200 hover:border-[#D97706] transition text-xs"><strong class="text-[#0F2942] block text-sm mb-1">Top Graduate Officer Exams</strong>SSC CGL vs RRB NTPC vs IBPS PO vs SBI PO</a>
        <a href="compare.html?ids=rrb-group-d,ind-gds,ssc-mts,ssc-gd" class="p-4 rounded-xl bg-slate-50 border border-slate-200 hover:border-[#D97706] transition text-xs"><strong class="text-[#0F2942] block text-sm mb-1">Best 10th-Pass Govt Exams</strong>Group D vs GDS vs SSC MTS vs SSC GD</a>
        <a href="compare.html?ids=ssc-chsl,ssc-steno,ind-postman,rrb-tech" class="p-4 rounded-xl bg-slate-50 border border-slate-200 hover:border-[#D97706] transition text-xs"><strong class="text-[#0F2942] block text-sm mb-1">Top 12th-Pass &amp; Technical</strong>CHSL vs Steno vs Postman vs Technician</a>
        <a href="compare.html?ids=ibps-clerk,sbi-clerk,ibps-rrb,ssc-chsl" class="p-4 rounded-xl bg-slate-50 border border-slate-200 hover:border-[#D97706] transition text-xs"><strong class="text-[#0F2942] block text-sm mb-1">Clerical (No-Interview) Roles</strong>IBPS Clerk vs SBI Clerk vs RRB vs CHSL</a>
        <a href="compare.html?ids=rrb-je,ssc-je,ibps-so,sbi-so" class="p-4 rounded-xl bg-slate-50 border border-slate-200 hover:border-[#D97706] transition text-xs"><strong class="text-[#0F2942] block text-sm mb-1">Engineering &amp; Specialist Roles</strong>RRB JE vs SSC JE vs IBPS SO vs SBI SO</a>
      </div>
    </section>

    {render_ad_slot('adSlotBottom', 'leaderboard')}
  </main>"""
    ld = [breadcrumb_jsonld(cfg["siteUrl"], [("Home", "index.html"), ("Compare Exams", "compare.html")])]
    return render_page(
        data=data, rel_path="compare.html", root="./", page_id="compare", active_nav="compare",
        title="Compare Indian Govt & Banking Exams Side by Side | ExamDesk India",
        description="Compare up to 4 RRB, India Post, SSC, IBPS, and SBI exams side by side on qualification, age limit, pay scale, fee, stages, and official portals.",
        body_html=body, jsonld_items=ld,
    )


def build_checklist_page(data: Dict[str, Any]) -> str:
    cfg = data["config"]
    static_groups = [
        ("Identity & Photos", ["Passport-size photo (light background)", "Clear black-ink signature scan", "Aadhaar / PAN / Voter ID", "Left thumb impression scan (Banking)"]),
        ("Educational Certificates", ["10th Matric certificate (DOB proof)", "12th / ITI / Diploma marksheets", "Graduation degree / provisional"]),
        ("Category & Reservation", ["Valid Caste / EWS certificate (FY)", "PwBD / Ex-Serviceman certificate (if applicable)", "Domicile certificate (state-quota posts)"]),
        ("Technical & Digital", ["Handwritten declaration scan (IBPS/SBI)", "Active email & mobile for OTP", "Valid driving license (if post requires)"]),
    ]
    pre_html = "".join(
        f'<div><div class="text-xs font-bold uppercase tracking-wider text-[#0F2942] mb-2 border-b border-slate-100 pb-1">{esc(n)}</div><ul class="list-disc list-inside text-sm text-slate-700 space-y-1">'
        + "".join(f"<li>{esc(it)}</li>" for it in its) + "</ul></div>"
        for n, its in static_groups
    )
    body = f"""
  <main class="max-w-5xl mx-auto px-4 sm:px-6 lg:px-8 py-8 space-y-8">
    {breadcrumb_html([("Home", "index.html"), ("Document Readiness Checklist", None)])}

    <div class="bg-white rounded-2xl border border-slate-200 shadow-sm p-6 sm:p-8">
      <div class="flex items-start justify-between gap-3 mb-3">
        <div>
          <h1 class="font-display text-2xl sm:text-3xl font-extrabold text-[#0F2942]" data-i18n="chkTitle">Document Readiness Checklist</h1>
          <p class="text-xs sm:text-sm text-slate-600 mt-1" data-i18n="chkSub">Auto-saved locally so you never miss a document on form day.</p>
        </div>
        <span id="chkPercent" class="px-3 py-1 rounded-full bg-emerald-50 text-[#059669] border border-emerald-200 text-sm font-extrabold shrink-0">0%</span>
      </div>
      <div class="w-full h-3 bg-slate-100 rounded-full overflow-hidden mb-6">
        <div id="chkBar" class="h-full bg-[#059669] transition-all duration-300" style="width:0%"></div>
      </div>
      <div id="chkGroups" class="space-y-6">{pre_html}</div>
      <div class="mt-6 pt-4 border-t border-slate-100 flex items-center justify-between gap-3">
        <span class="text-xs text-slate-500">Progress stays in your own browser (localStorage) — nothing is uploaded.</span>
        <button id="chkResetBtn" type="button" class="text-xs font-semibold text-rose-600 hover:underline cursor-pointer" data-i18n="resetBtn">Reset</button>
      </div>
    </div>

    {render_ad_slot('adSlotTop', 'leaderboard')}

    <section class="bg-white rounded-2xl border border-slate-200 p-6 sm:p-8 prose-block">
      <h2>Top Mistakes That Cause Application Form Rejection</h2>
      <p>Every recruitment cycle, thousands of eligible candidates lose their attempt during initial scrutiny or Document Verification (DV) due to avoidable upload and certificate errors. Reviewing these checks before submitting your online form prevents last-minute rejections.</p>
      <ul>
        <li><strong>Outdated OBC-NCL or EWS Certificates:</strong> Most central government and banking notices require Non-Creamy Layer or EWS certificates issued within the valid financial year or prior to the closing date specified in the advertisement.</li>
        <li><strong>Incorrect Photograph Specifications:</strong> Blurred selfies, dark backgrounds, sunglasses, caps, or old photographs often trigger automated rejection. Capture a clear, front-facing passport photo against a plain light background and keep printed copies for exam day and DV.</li>
        <li><strong>Signature in ALL CAPS:</strong> IBPS, SBI, SSC, and RRB notices typically forbid signatures written in block capital letters. Sign normally in black ink on plain white paper.</li>
        <li><strong>Name / DOB Mismatches:</strong> Ensure your full name, father's/mother's name, and date of birth match exactly across your Class 10 Matriculation certificate, government photo ID, and online registration form.</li>
        <li><strong>Handwritten Declaration (Banking):</strong> For IBPS and SBI exams, copy the exact declaration text printed in the current recruitment notification—never reuse a declaration text saved from an older year.</li>
      </ul>
      <h3>Smart File Organization Tip</h3>
      <p>Keep one clearly named folder on your laptop or cloud drive containing master JPG/PDF scans labeled by document type and year (for example, <code>10th_Certificate.pdf</code>, <code>Passport_Photo_2026.jpg</code>, <code>Signature_BlackInk.jpg</code>). Before each exam, resize a copy to match that specific portal's exact KB and pixel dimension guidelines.</p>
    </section>

    {render_ad_slot('adSlotBottom', 'leaderboard')}
  </main>"""
    ld = [breadcrumb_jsonld(cfg["siteUrl"], [("Home", "index.html"), ("Document Checklist", "checklist.html")])]
    return render_page(
        data=data, rel_path="checklist.html", root="./", page_id="checklist", active_nav="checklist",
        title="Govt Exam Document Readiness Checklist & Anti-Rejection Guide | ExamDesk India",
        description="Interactive auto-saved document checklist for RRB, India Post, SSC, IBPS, and SBI exams with photo, signature, and reservation certificate tips.",
        body_html=body, jsonld_items=ld,
    )


def build_cutoffs_page(data: Dict[str, Any]) -> str:
    cfg = data["config"]
    cutoffs = data.get("cutoffs", {})
    tables = []
    for cid, obj in cutoffs.items():
        rows = "\n".join(
            f'<tr class="hover:bg-slate-50"><td class="px-4 py-2 font-bold" style="color:{esc(col)}">{esc(cat)}</td><td class="px-4 py-2 font-semibold">~{lo}–{hi} / {obj["max"]}</td></tr>'
            for cat, lo, hi, col in obj["rows"]
        )
        link = f'<a href="exams/{esc(cid)}.html" class="text-xs font-bold text-[#D97706] hover:underline">Open Exam Guide →</a>' if any(e["id"] == cid for e in data["exams"]) else ""
        tables.append(f"""
<div class="bg-white rounded-2xl border border-slate-200 overflow-hidden">
  <div class="p-4 bg-slate-50 border-b border-slate-200 flex items-center justify-between gap-2">
    <h3 class="font-display font-bold text-sm sm:text-base text-[#0F2942]">{esc(obj['label'])}</h3>{link}
  </div>
  <table class="w-full text-left text-xs sm:text-sm">
    <thead class="border-b border-slate-200 text-[11px] uppercase text-slate-500"><tr><th class="px-4 py-2">Category</th><th class="px-4 py-2">Indicative Range</th></tr></thead>
    <tbody class="divide-y divide-slate-100">{rows}</tbody>
  </table>
</div>""")

    body = f"""
  <main class="max-w-6xl mx-auto px-4 sm:px-6 lg:px-8 py-8 space-y-8">
    {breadcrumb_html([("Home", "index.html"), ("Historical Cutoffs", None)])}

    <div class="bg-white rounded-2xl border border-slate-200 shadow-sm p-6 sm:p-8">
      <h1 class="font-display text-2xl sm:text-3xl font-extrabold text-[#0F2942]" data-i18n="cutTitle">Historical Cutoff Visualizer</h1>
      <p class="text-xs sm:text-sm text-slate-600 mt-1 mb-5" data-i18n="cutSub">Compare indicative category-wise normalized cutoff score ranges.</p>
      <div class="max-w-sm mb-5">
        <label for="cutExamSelect" class="block text-[11px] font-bold uppercase tracking-wider text-slate-500 mb-1" data-i18n="cutSelectLbl">Select Exam</label>
        <select id="cutExamSelect" class="w-full rounded-xl border border-slate-300 bg-slate-50 px-3 py-2 text-sm font-semibold text-[#0F2942] outline-none focus:border-[#D97706]"></select>
      </div>
      <div id="cutChartWrap" class="space-y-3.5"></div>
      <div class="mt-5 pt-4 border-t border-slate-100 flex flex-wrap gap-3 text-xs font-bold text-slate-600" id="cutLegend"></div>
      <p class="mt-3 text-[11px] text-slate-400" data-i18n="cutDisclaimer">* Indicative historical estimates only. Verify latest details on the official recruitment notification.</p>
    </div>

    {render_ad_slot('adSlotTop', 'leaderboard')}

    <section class="space-y-4">
      <h2 class="font-display text-2xl font-extrabold text-[#0F2942]">Indicative Reference Cutoff Tables</h2>
      <div class="grid grid-cols-1 md:grid-cols-2 gap-4">{''.join(tables)}</div>
    </section>

    <section class="bg-white rounded-2xl border border-slate-200 p-6 sm:p-8 prose-block">
      <h2>How Normalization &amp; Cutoffs Work in Multi-Shift Exams</h2>
      <p>Large-scale examinations like SSC CGL, RRB NTPC, IBPS PO, and SBI Clerk are conducted over multiple days and shifts, where question paper difficulty inevitably fluctuates slightly. Conducting boards apply statistical normalization formulas to adjust raw scores so candidates in tougher shifts are not disadvantaged relative to easier shifts.</p>
      <ul>
        <li><strong>Qualifying vs. Merit Cutoffs:</strong> In exams such as SSC CGL Tier-1 and SSC MTS Session-1, cutoffs decide who advances to the next stage without necessarily counting toward final merit.</li>
        <li><strong>Sectional vs. Overall Cutoffs:</strong> IBPS exams typically enforce both sectional and overall cutoffs, whereas SBI PO and SBI Clerk Prelims generally rely on overall cutoff scores only.</li>
        <li><strong>Zone / State Variation:</strong> RRB and clerical banking exams (IBPS Clerk, SBI Clerk, IBPS RRB) release cutoffs by railway zone or state, meaning target scores vary noticeably across regions and vacancy counts.</li>
      </ul>
      <p>Always aim at least 8–12% above the upper end of historical indicative ranges in timed mock tests to maintain a comfortable buffer against tougher competition or shifting vacancy totals.</p>
    </section>

    {render_ad_slot('adSlotBottom', 'leaderboard')}
  </main>"""
    ld = [breadcrumb_jsonld(cfg["siteUrl"], [("Home", "index.html"), ("Cutoffs", "cutoffs.html")])]
    return render_page(
        data=data, rel_path="cutoffs.html", root="./", page_id="cutoffs", active_nav="cutoffs",
        title="Historical Cutoff Visualizer & Normalization Guide | ExamDesk India",
        description="Explore indicative category-wise normalized cutoff ranges for SSC CGL, RRB NTPC, IBPS PO, and SBI Clerk with reference tables and strategy notes.",
        body_html=body, jsonld_items=ld,
    )


def build_policy_pages(data: Dict[str, Any]) -> Dict[str, str]:
    cfg = data["config"]
    contact = cfg.get("contact", {})
    pub_name = contact.get("publisherName", "Prasoon Sinha")
    email = contact.get("email", "prasoonsinha2002@gmail.com")
    country = contact.get("country", "India")
    resp_win = contact.get("responseWindow", "Usually within 2–3 business days")
    upd = cfg.get("lastUpdatedDisplay", today_display())

    pages = {}

    def wrap_policy(slug: str, heading: str, subtitle: str, content_html: str, desc: str) -> str:
        body = f"""
  <main class="max-w-4xl mx-auto px-4 sm:px-6 lg:px-8 py-8 space-y-6">
    {breadcrumb_html([("Home", "index.html"), (heading, None)])}
    <article class="bg-white rounded-2xl border border-slate-200 shadow-sm p-6 sm:p-10 prose-block">
      <div class="text-xs font-bold uppercase tracking-wider text-[#059669] mb-1">Last Updated: {esc(upd)}</div>
      <h1 class="font-display text-3xl font-extrabold text-[#0F2942] mb-2">{esc(heading)}</h1>
      <p class="text-sm text-slate-600 mb-6 pb-4 border-b border-slate-100">{esc(subtitle)}</p>
      {content_html}
    </article>
  </main>"""
        ld = [breadcrumb_jsonld(cfg["siteUrl"], [("Home", "index.html"), (heading, slug)])]
        return render_page(
            data=data, rel_path=slug, root="./", page_id="policy", active_nav="",
            title=f"{heading} | ExamDesk India", description=desc, body_html=body, jsonld_items=ld,
        )

    pages["about.html"] = wrap_policy(
        "about.html",
        "About ExamDesk India",
        "An independent, free, multi-language reference guide for Indian competitive examinations.",
        f"""
      <p><strong>ExamDesk India</strong> is an independent educational portal created and maintained by <strong>{esc(pub_name)}</strong> ({esc(country)}). Our goal is simple: help aspirants across India navigate major government and public-sector banking examinations through clear, structured, distraction-free guides without paywalls or mandatory registration.</p>
      <h2>What We Cover</h2>
      <p>The portal currently indexes <strong>{len(data['exams'])} dedicated exam guides</strong> across five core recruiting authorities: <strong>Railway Recruitment Boards (RRB)</strong>, <strong>India Post</strong>, <strong>Staff Selection Commission (SSC)</strong>, <strong>IBPS</strong>, and <strong>State Bank of India (SBI)</strong>. Every exam guide includes qualification criteria, category-wise age relaxation tables, selection stages, core syllabus areas, indicative salary ranges, application fee notes, and direct links to official recruitment portals.</p>
      <h2>Why Multi-Language Access Matters</h2>
      <p>Competitive exam aspirants prepare from every state and linguistic background. ExamDesk India provides instant interface translation across seven languages—English, Hindi, Bengali, Telugu, Tamil, Gujarati, and Malayalam—so navigation, eligibility screening, document checklists, and comparisons stay accessible to regional-medium learners.</p>
      <h2>Independence &amp; Funding</h2>
      <p>ExamDesk India is not affiliated with any government ministry, recruitment board, or bank. All tools and guides remain completely free to use and may be supported by display advertising (such as Google AdSense) disclosed transparently in our <a href="privacy.html" class="text-[#D97706] underline">Privacy Policy</a>.</p>
      <p>Have a correction, suggestion, or broken link to flag? Reach out via our <a href="contact.html" class="text-[#D97706] underline">Contact page</a>.</p>""",
        "Learn about ExamDesk India, its mission, publisher, exam coverage, and commitment to free multi-language exam guidance.",
    )

    pages["contact.html"] = wrap_policy(
        "contact.html",
        "Contact Us",
        "Questions, official notice corrections, broken link reports, or advertising inquiries.",
        f"""
      <p>We welcome feedback from aspirants, educators, and readers—especially timely updates whenever a recruitment board publishes a revised exam calendar, syllabus change, or corrigendum.</p>
      <div class="p-5 rounded-xl bg-slate-50 border border-slate-200 my-4 not-prose space-y-2 text-sm">
        <div><strong class="text-[#0F2942]">Publisher / Editor:</strong> {esc(pub_name)}</div>
        <div><strong class="text-[#0F2942]">Email:</strong> <a href="mailto:{esc(email)}" class="text-[#D97706] font-bold underline">{esc(email)}</a></div>
        <div><strong class="text-[#0F2942]">Location:</strong> {esc(country)}</div>
        <div><strong class="text-[#0F2942]">Typical Response Time:</strong> {esc(resp_win)}</div>
        <div class="pt-2"><a href="mailto:{esc(email)}?subject=ExamDesk%20India%20Inquiry" class="inline-block px-4 py-2 rounded-lg bg-[#0F2942] hover:bg-[#1B3D5E] text-white text-xs font-bold">Send Email ↗</a></div>
      </div>
      <h2>How to Report an Exam Data Correction</h2>
      <p>To help us verify and update pages quickly, please include:</p>
      <ol>
        <li>The exact ExamDesk India page URL (for example, <code>exams/ssc-cgl.html</code>).</li>
        <li>The field that needs updating (exam date, vacancy count, fee, age limit, or broken link).</li>
        <li>A link to the official recruitment board notice or circular confirming the change.</li>
      </ol>
      <h2>Privacy &amp; Legal Requests</h2>
      <p>Please direct any privacy inquiries, content removal requests, or partnership discussions to <a href="mailto:{esc(email)}" class="text-[#D97706] underline">{esc(email)}</a>. Review our <a href="privacy.html" class="text-[#D97706] underline">Privacy Policy</a> and <a href="disclaimer.html" class="text-[#D97706] underline">Disclaimer</a> for additional details.</p>""",
        "Contact ExamDesk India for exam data corrections, feedback, privacy inquiries, or partnerships.",
    )

    pages["privacy.html"] = wrap_policy(
        "privacy.html",
        "Privacy Policy",
        "How ExamDesk India handles browser storage, cookies, third-party advertising, and visitor privacy.",
        f"""
      <p>This Privacy Policy explains how <strong>ExamDesk India</strong> (maintained by {esc(pub_name)}) collects, uses, and protects information when you visit this website.</p>
      <h2>1. Information We Store Locally</h2>
      <p>ExamDesk India does not require account registration, logins, or personal form submissions. Interactive conveniences—specifically your selected display language (<code>examdesk_lang</code>), checked Document Checklist items (<code>examdesk_chk</code>), and selected Comparison Tray exams (<code>examdesk_compare</code>)—are stored solely inside your own browser using <code>localStorage</code>. This information is not uploaded to or sold by ExamDesk India.</p>
      <h2>2. Cookies &amp; Third-Party Advertising (Google AdSense)</h2>
      <p>We may display advertisements served by third-party advertising networks, including <strong>Google AdSense</strong>. Please note the following:</p>
      <ul>
        <li>Third-party vendors, including Google, use cookies to serve ads based on a visitor's prior visits to this website or other websites on the internet.</li>
        <li>Google's use of advertising cookies enables Google and its partners to serve personalized or contextual ads to visitors based on their visits to ExamDesk India and/or other sites across the web.</li>
        <li>You may opt out of personalized advertising at any time by visiting <a href="https://adssettings.google.com/" target="_blank" rel="noopener noreferrer" class="text-blue-600 underline">Google Ads Settings</a> or <a href="https://www.aboutads.info/choices/" target="_blank" rel="noopener noreferrer" class="text-blue-600 underline">aboutads.info</a>.</li>
      </ul>
      <h2>3. Standard Web Server Logs &amp; Third-Party Links</h2>
      <p>This site is hosted on standard HTTPS static hosting (such as GitHub Pages), which may automatically record technical server logs (such as IP address, browser type, and timestamp) for security and reliability. Our pages also link directly to external official recruitment portals (<code>rrbapply.gov.in</code>, <code>indiapost.gov.in</code>, <code>ssc.gov.in</code>, <code>ibps.in</code>, <code>sbi.co.in</code>) and Google Fonts/Translate; those external services operate under their own privacy policies.</p>
      <h2>4. Children's Privacy</h2>
      <p>ExamDesk India provides educational reference material intended for examination aspirants and does not knowingly collect personal identifying information from children under 13.</p>
      <h2>5. Your Choices &amp; Privacy Rights</h2>
      <p>You can clear locally stored preferences at any time through your browser settings or the Reset button on the Checklist and Compare pages. Visitors from regions covered by applicable privacy laws (including India's DPDP framework, EU/UK GDPR, and US state laws) may contact us at <a href="mailto:{esc(email)}" class="text-[#D97706] underline">{esc(email)}</a> with any privacy question.</p>
      <h2>6. Policy Updates</h2>
      <p>We may update this Privacy Policy periodically as site features or advertising configurations change. The latest revision date is displayed at the top of this page.</p>""",
        "Privacy Policy for ExamDesk India covering localStorage, cookies, Google AdSense advertising disclosures, and opt-out links.",
    )

    pages["editorial-policy.html"] = wrap_policy(
        "editorial-policy.html",
        "Editorial Policy",
        "How exam guides are researched, verified, labeled, and updated across ExamDesk India.",
        f"""
      <p>Accuracy and clarity matter when students plan months of exam preparation around eligibility thresholds and notification deadlines. Our editorial workflow follows four principles:</p>
      <h2>1. Primary Official Sourcing</h2>
      <p>Whenever recruitment notices, calendars, fee structures, or selection rules are summarized, our primary sources are the official recruitment board portals: <code>rrbapply.gov.in</code>, <code>indiapost.gov.in</code>, <code>ssc.gov.in</code>, <code>ibps.in</code>, and <code>sbi.co.in/careers</code>. Every exam guide links straight back to the official portal so candidates can verify original PDF notifications directly.</p>
      <h2>2. Transparent Distinction Between Fact &amp; Estimate</h2>
      <p>Historical cutoff ranges and approximate monthly gross pay ranges fluctuate by shift difficulty, zone, DA revisions, and city category (X/Y/Z HRA). We clearly label those figures as <strong>indicative</strong> or <strong>approximate</strong> rather than presenting them as guaranteed final numbers.</p>
      <h2>3. Visible Timestamps &amp; Version Tracking</h2>
      <p>Every build stamps a visible data version and last-updated date in the site footer and on individual exam guides. When official calendars change, updates are entered into our structured master dataset (<code>portal_data.json</code>) so every linked board hub, comparison row, and alert card updates consistently.</p>
      <h2>4. Corrections &amp; Feedback</h2>
      <p>If a reader spots an outdated date, typographical error, or broken external link, we review submitted reports promptly once cross-checked against an official notice. Send correction notes to <a href="mailto:{esc(email)}" class="text-[#D97706] underline">{esc(email)}</a>.</p>""",
        "Read the ExamDesk India Editorial Policy detailing official sourcing, estimate labeling, update cycles, and correction standards.",
    )

    pages["disclaimer.html"] = wrap_policy(
        "disclaimer.html",
        "Disclaimer & Terms of Use",
        "Important non-affiliation, accuracy, and external-link terms for using ExamDesk India.",
        f"""
      <h2>1. Independent Educational Guide — Not a Government Website</h2>
      <p><strong>ExamDesk India</strong> is an independent, privately operated educational information portal. It is <strong>not</strong> affiliated with, endorsed by, or operated by any Railway Recruitment Board (RRB), the Department of Posts (India Post), the Staff Selection Commission (SSC), IBPS, State Bank of India (SBI), or any Ministry of the Government of India.</p>
      <h2>2. Informational Purpose Only</h2>
      <p>All eligibility checkers, comparison tables, salary bands, age relaxation guides, syllabus outlines, and historical cutoff ranges on this site are provided solely for informational and planning purposes. Recruitment rules, exam patterns, fees, vacancies, and dates can change at any time through official corrigenda.</p>
      <h2>3. Verify Before Applying</h2>
      <p>Never make application, fee payment, or travel decisions based solely on a third-party summary. Always read the complete official recruitment notification and submit applications exclusively on the respective official government or banking portal.</p>
      <h2>4. External Links &amp; Advertising</h2>
      <p>Links to third-party or government websites are provided for visitor convenience; ExamDesk India has no control over external site uptime, content, or policies. Advertising placements, when active, are served through third-party ad platforms and do not constitute an endorsement of advertised products or coaching services.</p>
      <h2>5. Contact</h2>
      <p>For questions about these terms or to request a clarification, email <a href="mailto:{esc(email)}" class="text-[#D97706] underline">{esc(email)}</a>.</p>""",
        "Disclaimer and Terms of Use for ExamDesk India explaining non-affiliation, indicative data, and official verification rules.",
    )
    return pages


def build_404_page(data: Dict[str, Any]) -> str:
    body = """
  <main class="max-w-3xl mx-auto px-4 sm:px-6 lg:px-8 py-16 text-center">
    <div class="bg-white rounded-2xl border border-slate-200 p-8 sm:p-12 shadow-xs">
      <div class="font-display font-extrabold text-6xl text-[#D97706]">404</div>
      <h1 class="font-display text-2xl sm:text-3xl font-extrabold text-[#0F2942] mt-3">Page Not Found</h1>
      <p class="text-sm text-slate-600 mt-2 max-w-md mx-auto">The page you requested could not be found or may have moved to its own dedicated section.</p>
      <div class="mt-6 flex flex-wrap justify-center gap-3">
        <a href="index.html" class="px-4 py-2.5 rounded-xl bg-[#0F2942] hover:bg-[#1B3D5E] text-white text-xs font-bold">Go to Home</a>
        <a href="exams.html" class="px-4 py-2.5 rounded-xl bg-[#D97706] hover:bg-amber-700 text-white text-xs font-bold">Browse All Exams</a>
        <a href="eligibility.html" class="px-4 py-2.5 rounded-xl border border-slate-300 bg-white text-slate-700 text-xs font-bold hover:bg-slate-50">Eligibility Checker</a>
      </div>
    </div>
  </main>"""
    return render_page(
        data=data, rel_path="404.html", root="./", page_id="404", active_nav="",
        title="Page Not Found (404) | ExamDesk India",
        description="The requested ExamDesk India page could not be found.",
        body_html=body, include_adsense=False, robots="noindex, follow",
    )


def build_board_pages(data: Dict[str, Any]) -> Dict[str, str]:
    cfg = data["config"]
    out = {}
    boards = []
    for e in data["exams"]:
        if e["board"] not in boards:
            boards.append(e["board"])

    for b in boards:
        meta = board_meta(b)
        b_exams = [e for e in data["exams"] if e["board"] == b]
        b_updates = [u for u in data.get("updates", []) if u.get("board") == b]
        official_url = cfg.get("officialSources", {}).get(b, b_exams[0]["url"] if b_exams else "#")
        other_boards = [ob for ob in boards if ob != b]

        rows_html = "\n".join(
            f"""<tr class="hover:bg-slate-50">
  <td class="px-4 py-3 font-bold text-[#0F2942]"><a href="../exams/{esc(e['id'])}.html" class="hover:text-[#D97706] hover:underline">{esc(e['name'])}</a></td>
  <td class="px-4 py-3">{esc(QUAL_SHORT.get(e['qual'], e['qual']))}</td>
  <td class="px-4 py-3">{e['minAge']}–{e['maxAge']} yrs</td>
  <td class="px-4 py-3 font-semibold text-[#059669]">{esc(e['payLabel'])}</td>
  <td class="px-4 py-3"><span class="px-2 py-0.5 rounded-full text-[10px] font-bold border {status_cls(e.get('status','Awaited'))}">{esc(e.get('status','Awaited'))}</span></td>
  <td class="px-4 py-3"><a href="../exams/{esc(e['id'])}.html" class="text-xs font-bold text-[#D97706] hover:underline">Full Guide →</a></td>
</tr>"""
            for e in b_exams
        )

        upd_html = ""
        if b_updates:
            u_cards = "\n".join(
                f"""<div class="p-4 rounded-xl bg-slate-50 border border-slate-200 flex flex-col gap-1.5">
  <div class="flex items-center justify-between"><span class="text-xs font-bold text-[#0F2942]">{esc(u['title'])}</span><span class="px-2 py-0.5 rounded-full text-[10px] font-bold border {status_cls(u.get('status',''))}">{esc(u.get('status',''))}</span></div>
  <p class="text-xs text-slate-600">{esc(u.get('summary',''))}</p>
</div>"""
                for u in b_updates
            )
            upd_html = f'<section class="bg-white rounded-2xl border border-slate-200 p-6"><h2 class="font-display text-xl font-extrabold text-[#0F2942] mb-3">Latest {esc(b)} Alerts</h2><div class="space-y-3">{u_cards}</div></section>'

        other_links = " ".join(
            f'<a href="{board_meta(ob)["slug"]}.html" class="px-3 py-1.5 rounded-full border border-slate-200 bg-white hover:border-[#D97706] text-xs font-bold text-[#0F2942] transition">{esc(ob)}</a>'
            for ob in other_boards
        )

        rel_path = f"boards/{meta['slug']}.html"
        body = f"""
  <main class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8 space-y-8">
    {breadcrumb_html([("Home", "../index.html"), ("Exams", "../exams.html"), (b, None)])}

    <div class="bg-white rounded-2xl border border-slate-200 p-6 sm:p-8 shadow-xs">
      <span class="inline-block px-2.5 py-0.5 rounded text-xs font-bold border {meta['badge_cls']} mb-2">{esc(b)}</span>
      <h1 class="font-display text-3xl font-extrabold text-[#0F2942]">{esc(meta['full'])}</h1>
      <p class="text-sm text-slate-600 mt-2 max-w-3xl leading-relaxed">{esc(meta['summary'])}</p>
      <div class="mt-5 grid grid-cols-1 sm:grid-cols-3 gap-3 text-xs">
        <div class="p-3 rounded-xl bg-slate-50 border border-slate-100"><div class="text-slate-400 font-semibold">Covered Exams</div><div class="font-bold text-[#0F2942] text-sm mt-0.5">{len(b_exams)} Structured Guides</div></div>
        <div class="p-3 rounded-xl bg-slate-50 border border-slate-100"><div class="text-slate-400 font-semibold">Last Updated</div><div class="font-bold text-[#0F2942] text-sm mt-0.5">{esc(cfg.get('lastUpdatedDisplay', today_display()))}</div></div>
        <div class="p-3 rounded-xl bg-emerald-50 border border-emerald-200"><div class="text-emerald-700 font-semibold">Official Recruitment Portal</div><a href="{safe_url(official_url)}" target="_blank" rel="noopener noreferrer" class="font-bold text-emerald-900 underline break-all">{esc(official_url)}</a></div>
      </div>
    </div>

    {render_ad_slot('adSlotTop', 'leaderboard')}

    <section class="bg-white rounded-2xl border border-slate-200 overflow-hidden shadow-xs">
      <div class="p-5 border-b border-slate-100">
        <h2 class="font-display text-xl font-extrabold text-[#0F2942]">All {esc(b)} Exams at a Glance</h2>
      </div>
      <div class="overflow-x-auto">
        <table class="w-full text-left text-xs sm:text-sm border-collapse min-w-[680px]">
          <thead class="bg-slate-50 border-b border-slate-200 text-[11px] uppercase text-slate-500">
            <tr><th class="px-4 py-3">Exam Name</th><th class="px-4 py-3">Qualification</th><th class="px-4 py-3">Age (UR)</th><th class="px-4 py-3">Pay Scale</th><th class="px-4 py-3">Status</th><th class="px-4 py-3">Guide</th></tr>
          </thead>
          <tbody class="divide-y divide-slate-100">{rows_html}</tbody>
        </table>
      </div>
    </section>

    {upd_html}

    <section class="bg-white rounded-2xl border border-slate-200 p-6 sm:p-8 prose-block">
      <h2>How {esc(b)} Recruitment Works</h2>
      <p>{esc(meta['cycle_note'])}</p>
      <h3>Typical Application Fee Pattern</h3>
      <p>{esc(meta['typical_fee'])}</p>
      <h3>Preparation Focus</h3>
      <p>{esc(meta['prep_focus'])}</p>
    </section>

    <section class="space-y-3">
      <h2 class="font-display text-lg font-extrabold text-[#0F2942]">Explore Other Recruiting Boards</h2>
      <div class="flex flex-wrap gap-2">{other_links}</div>
    </section>

    {render_ad_slot('adSlotBottom', 'leaderboard')}
  </main>"""
        ld = [breadcrumb_jsonld(cfg["siteUrl"], [("Home", "index.html"), ("Exams", "exams.html"), (b, rel_path)])]
        out[rel_path] = render_page(
            data=data, rel_path=rel_path, root="../", page_id="board", active_nav="exams",
            title=f"{meta['full']} Exams Guide, Eligibility & Syllabus | ExamDesk India",
            description=f"Complete guide to all {len(b_exams)} {b} exams: eligibility, age limit, pay scale, selection pattern, official portal link, and alerts.",
            body_html=body, jsonld_items=ld,
        )
    return out


def build_exam_pages(data: Dict[str, Any]) -> Dict[str, str]:
    cfg = data["config"]
    out = {}
    all_exams = data["exams"]

    for e in all_exams:
        eid = e["id"]
        board = e["board"]
        meta = board_meta(board)
        rel_path = f"exams/{eid}.html"
        qual_full = QUAL_LABELS.get(e["qual"], e["qual"])
        qual_short = QUAL_SHORT.get(e["qual"], e["qual"])
        stages = [s.strip() for s in str(e.get("stages", "")).split("→") if s.strip()]
        stages_html = " ".join(
            f'<span class="px-3 py-1.5 rounded-xl bg-slate-50 border border-slate-200 text-xs font-bold text-[#0F2942]">{idx}. {esc(st)}</span>'
            for idx, st in enumerate(stages, 1)
        )
        syllabus_list = e.get("syllabus") or []
        syllabus_html = "\n".join(
            f'<li class="p-3 rounded-xl bg-slate-50 border border-slate-100 text-xs sm:text-sm font-semibold text-slate-800">{esc(topic)}</li>'
            for topic in syllabus_list
        )

        # Category-wise age relaxation table computed cleanly from minAge/maxAge
        min_a, max_a = int(e["minAge"]), int(e["maxAge"])
        relax_rows = [
            ("General / Unreserved (UR)", f"{min_a}–{max_a} yrs", "+0 yrs"),
            ("Economically Weaker Section (EWS)", f"{min_a}–{max_a} yrs", "+0 yrs (quota applies)"),
            ("OBC (Non-Creamy Layer)", f"{min_a}–{max_a + 3} yrs", "+3 yrs (indicative)"),
            ("SC / ST", f"{min_a}–{max_a + 5} yrs", "+5 yrs (indicative)"),
            ("PwBD (UR)", f"{min_a}–{max_a + 10} yrs", "+10 yrs (indicative)"),
        ]
        age_table_rows = "\n".join(
            f'<tr class="hover:bg-slate-50"><td class="px-4 py-2.5 font-semibold">{c}</td><td class="px-4 py-2.5 font-bold text-[#0F2942]">{rng}</td><td class="px-4 py-2.5 text-slate-600">{note}</td></tr>'
            for c, rng, note in relax_rows
        )

        # Cutoffs block if available
        cut_html = ""
        if eid in data.get("cutoffs", {}):
            cobj = data["cutoffs"][eid]
            c_rows = "\n".join(
                f'<tr><td class="px-4 py-2 font-bold" style="color:{esc(col)}">{esc(cat)}</td><td class="px-4 py-2 font-semibold">~{lo}–{hi} / {cobj["max"]}</td></tr>'
                for cat, lo, hi, col in cobj["rows"]
            )
            cut_html = f"""
<section class="bg-white rounded-2xl border border-slate-200 p-6">
  <div class="flex flex-wrap items-center justify-between gap-2 mb-3">
    <h2 class="font-display text-xl font-extrabold text-[#0F2942]">Indicative Historical Cutoffs — {esc(cobj['label'])}</h2>
    <a href="../cutoffs.html" class="text-xs font-bold text-[#D97706] hover:underline">Open Visualizer →</a>
  </div>
  <table class="w-full text-left text-xs sm:text-sm border border-slate-200 rounded-xl overflow-hidden">
    <thead class="bg-slate-50 border-b border-slate-200 text-[11px] uppercase text-slate-500"><tr><th class="px-4 py-2">Category</th><th class="px-4 py-2">Estimated Range</th></tr></thead>
    <tbody class="divide-y divide-slate-100">{c_rows}</tbody>
  </table>
  <p class="text-[11px] text-slate-400 mt-2">* Indicative ranges from past cycles only; actual cutoffs shift by difficulty, zone, and vacancies.</p>
</section>"""

        # Related exams (same board)
        peers = [x for x in all_exams if x["board"] == board and x["id"] != eid]
        peer_cards = "\n".join(
            f"""<a href="{esc(p['id'])}.html" class="p-4 rounded-xl bg-white border border-slate-200 hover:border-[#D97706] transition block">
  <div class="text-xs font-bold text-[#0F2942]">{esc(p['name'])}</div>
  <div class="text-[11px] text-slate-500 mt-0.5">{esc(QUAL_SHORT.get(p['qual'], p['qual']))} • {p['minAge']}–{p['maxAge']} yrs • {esc(p['payLabel'])}</div>
</a>"""
            for p in peers
        )
        cmp_pair = f"{eid},{peers[0]['id']}" if peers else eid

        exam_faqs = [
            (f"What is the minimum qualification for {e['name']}?", f"Candidates generally need {qual_full} from a recognized board, university, or institute to apply for {e['name']}. Check post-specific equivalences on the official {board} notification."),
            (f"What is the age limit and relaxation for {e['name']}?", f"The indicative General (UR) age band is {min_a}–{max_a} years. Standard central relaxation rules typically add +3 years for OBC-NCL, +5 years for SC/ST, and +10 years for PwBD ({e['relax']})."),
            (f"What is the salary range for {e['name']}?", f"The approximate gross monthly salary range is {e['payLabel']}, including Basic Pay, DA, HRA, and admissible allowances depending on posting city and role."),
            (f"What is the official website to apply for {e['name']}?", f"Applications and official notices for {e['name']} are published directly on {e['url']}. Avoid submitting fees or documents on unofficial third-party sites."),
        ]
        faqs_html = "\n".join(
            f"""<details class="group bg-white rounded-xl border border-slate-200 overflow-hidden" {'open' if i == 0 else ''}>
  <summary class="px-4 py-3 font-display font-bold text-sm text-[#0F2942] cursor-pointer flex items-center justify-between gap-3 list-none hover:bg-slate-50">
    <span>{esc(q)}</span><span class="text-slate-400 group-open:rotate-180 transition-transform shrink-0">▾</span>
  </summary>
  <div class="px-4 pb-3.5 pt-1 text-xs sm:text-sm text-slate-600 leading-relaxed border-t border-slate-100">{esc(a)}</div>
</details>"""
            for i, (q, a) in enumerate(exam_faqs)
        )

        notes_box = f'<div class="mt-4 p-3.5 rounded-xl bg-sky-50 border border-sky-200 text-xs text-sky-900"><strong>Note:</strong> {esc(e["notes"])}</div>' if e.get("notes") else ""

        body = f"""
  <main class="max-w-5xl mx-auto px-4 sm:px-6 lg:px-8 py-8 space-y-7">
    {breadcrumb_html([("Home", "../index.html"), ("Exams", "../exams.html"), (board, f"../boards/{meta['slug']}.html"), (e["acronym"], None)])}

    <section class="bg-white rounded-2xl border border-slate-200 shadow-sm overflow-hidden">
      <div class="bg-gradient-to-r from-[#0F2942] to-[#1B3D5E] px-6 py-6 text-white">
        <div class="flex flex-wrap items-center gap-2 mb-2">
          <span class="px-2.5 py-0.5 rounded bg-[#D97706] text-[10px] font-bold uppercase tracking-wider">{esc(board)}</span>
          <span class="px-2.5 py-0.5 rounded-full text-[10px] font-bold border {status_cls(e.get('status','Awaited'))}">{esc(e.get('status','Awaited'))}</span>
          <span class="text-[11px] text-slate-300">Updated {esc(e.get('lastUpdated', cfg.get('lastUpdated', today_iso())))}</span>
        </div>
        <h1 class="font-display text-2xl sm:text-3xl font-extrabold leading-tight">{esc(e['name'])}</h1>
        <p class="text-xs sm:text-sm text-slate-200 mt-2 max-w-3xl">{esc(e['overview'])}</p>
        <div class="mt-5 flex flex-wrap gap-2.5">
          <button type="button" data-cmp-toggle="{esc(eid)}" class="px-4 py-2 rounded-xl border border-slate-300 bg-white text-slate-700 text-xs font-bold cursor-pointer">+ Compare</button>
          <a href="../compare.html?ids={esc(cmp_pair)}" class="px-4 py-2 rounded-xl bg-white/15 hover:bg-white/25 text-white border border-white/25 text-xs font-bold">Compare Side by Side →</a>
          <a href="{safe_url(e['url'])}" target="_blank" rel="noopener noreferrer" class="px-4 py-2 rounded-xl bg-[#059669] hover:bg-emerald-700 text-white text-xs font-bold">Official Website ↗</a>
        </div>
      </div>

      <div class="grid grid-cols-2 sm:grid-cols-4 divide-y sm:divide-y-0 sm:divide-x divide-slate-100 text-xs">
        <div class="p-4"><div class="text-slate-400 font-semibold">Qualification</div><div class="font-bold text-[#0F2942] mt-0.5">{esc(qual_short)}</div></div>
        <div class="p-4"><div class="text-slate-400 font-semibold">Age Limit (UR)</div><div class="font-bold text-[#0F2942] mt-0.5">{min_a}–{max_a} years</div></div>
        <div class="p-4"><div class="text-slate-400 font-semibold">Indicative Pay</div><div class="font-bold text-[#059669] mt-0.5">{esc(e['payLabel'])}</div></div>
        <div class="p-4"><div class="text-slate-400 font-semibold">Frequency</div><div class="font-bold text-[#0F2942] mt-0.5">{esc(FREQ_LABELS.get(e.get('freqKey','freqAnnual'),'Annual'))}</div></div>
      </div>
    </section>

    {render_ad_slot('adSlotTop', 'leaderboard')}

    <section class="bg-white rounded-2xl border border-slate-200 p-6 sm:p-8 prose-block">
      <h2>1. {esc(e['name'])} Overview</h2>
      <p>{esc(e['overview'])} This examination is conducted by <strong>{esc(meta['full'])}</strong>. {esc(meta['cycle_note'])}</p>
      <p><strong>Exam Cycle &amp; Current Status:</strong> {esc(e.get('cycle', 'Annual'))} — currently marked <strong>{esc(e.get('status', 'Awaited'))}</strong>. Because schedules and vacancy figures can change via official corrigenda, always verify final dates directly on the official portal before submitting fees.</p>
      {notes_box}

      <h2>2. Eligibility Criteria &amp; Age Relaxation</h2>
      <p>To appear for <strong>{esc(e['name'])}</strong>, candidates generally must hold <strong>{esc(qual_full)}</strong> from a recognized board or university and satisfy the nationality and medical fitness norms defined in the active advertisement. The indicative category-wise age ceiling is shown below (exact reference cutoff dates vary by notification):</p>
      <div class="overflow-x-auto my-3 not-prose">
        <table class="w-full text-left text-xs sm:text-sm border border-slate-200 rounded-xl overflow-hidden">
          <thead class="bg-slate-50 border-b border-slate-200 text-[11px] uppercase text-slate-500"><tr><th class="px-4 py-2.5">Category</th><th class="px-4 py-2.5">Indicative Age Range</th><th class="px-4 py-2.5">Relaxation Note</th></tr></thead>
          <tbody class="divide-y divide-slate-100">{age_table_rows}</tbody>
        </table>
      </div>
      <p class="text-xs text-slate-500">Summary rule on record: {esc(e['relax'])}. Test your exact profile in the <a href="../eligibility.html" class="text-[#D97706] font-semibold underline">Eligibility Checker</a>.</p>

      <h2>3. Selection Process &amp; Exam Pattern</h2>
      <div class="flex flex-wrap gap-2 my-3 not-prose">{stages_html}</div>
      <p><strong>Pattern Summary:</strong> {esc(e.get('pattern', 'Check official notification for latest stage-wise marking scheme.'))}</p>
      <p>{esc(meta['prep_focus'])}</p>

      <h2>4. Core Syllabus Areas</h2>
      <ul class="grid grid-cols-1 sm:grid-cols-2 gap-2.5 my-3 not-prose list-none pl-0">
        {syllabus_html}
      </ul>
      <p>Always download the detailed topic-wise syllabus PDF attached to the current year's official advertisement, especially for post-specific trade, technical, or descriptive paper requirements.</p>
    </section>

    <div class="flex justify-center">{render_ad_slot('adSlotMid', 'rectangle')}</div>

    <section class="bg-white rounded-2xl border border-slate-200 p-6 sm:p-8 prose-block">
      <h2>5. Salary Structure, Perks &amp; Career Progression</h2>
      <p>Selected candidates generally receive an approximate monthly gross pay of <strong class="text-[#059669]">{esc(e['payLabel'])}</strong>. Actual in-hand salary depends on basic pay level, Dearness Allowance (DA), House Rent Allowance (HRA based on X/Y/Z city classification), Transport Allowance, and statutory deductions such as NPS/PF.</p>

      <h2>6. Important Dates, Vacancies &amp; Application Fee</h2>
      <div class="overflow-x-auto my-3 not-prose">
        <table class="w-full text-left text-xs sm:text-sm border border-slate-200 rounded-xl overflow-hidden">
          <tbody class="divide-y divide-slate-100">
            <tr><th class="px-4 py-2.5 bg-slate-50 w-44">Recruitment Cycle</th><td class="px-4 py-2.5">{esc(e.get('cycle', 'Annual'))}</td></tr>
            <tr><th class="px-4 py-2.5 bg-slate-50">Application Window</th><td class="px-4 py-2.5">{esc(e.get('appStart', 'TBA'))} → {esc(e.get('appEnd', 'TBA'))}</td></tr>
            <tr><th class="px-4 py-2.5 bg-slate-50">Exam Date / Stage</th><td class="px-4 py-2.5">{esc(e.get('examDate', 'Per notice'))}</td></tr>
            <tr><th class="px-4 py-2.5 bg-slate-50">Vacancies</th><td class="px-4 py-2.5">{esc(e.get('vacancies', 'As per notice'))}</td></tr>
            <tr><th class="px-4 py-2.5 bg-slate-50">Application Fee</th><td class="px-4 py-2.5">{esc(e.get('fee', 'Check official notice'))}</td></tr>
            <tr><th class="px-4 py-2.5 bg-slate-50">Official Portal</th><td class="px-4 py-2.5"><a href="{safe_url(e['url'])}" target="_blank" rel="noopener noreferrer" class="text-blue-600 underline font-semibold">{esc(e['url'])}</a></td></tr>
          </tbody>
        </table>
      </div>

      <h2>7. Step-by-Step: How to Apply</h2>
      <ol>
        <li>Open the official portal: <a href="{safe_url(e['url'])}" target="_blank" rel="noopener noreferrer" class="text-blue-600 underline">{esc(e['url'])}</a>.</li>
        <li>Download and read the active recruitment advertisement PDF to confirm your exact post eligibility and cutoff date.</li>
        <li>Complete One-Time Registration (OTR) or new candidate registration using an active email ID and mobile number.</li>
        <li>Upload a recent light-background passport photo, clear black-ink signature, and required certificates—review our <a href="../checklist.html" class="text-[#D97706] font-semibold underline">Document Readiness Checklist</a> first.</li>
        <li>Pay the applicable fee ({esc(e['fee'])}) through approved online modes and save a PDF/printed copy of the final submitted form and fee receipt.</li>
      </ol>
    </section>

    {cut_html}

    <section class="space-y-2.5">
      <h2 class="font-display text-xl font-extrabold text-[#0F2942]">{esc(e['name'])} — Frequently Asked Questions</h2>
      {faqs_html}
    </section>

    <section class="space-y-3">
      <div class="flex items-center justify-between">
        <h2 class="font-display text-xl font-extrabold text-[#0F2942]">More {esc(board)} Exam Guides</h2>
        <a href="../boards/{meta['slug']}.html" class="text-xs font-bold text-[#D97706] hover:underline">View All {esc(board)} →</a>
      </div>
      <div class="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-3">{peer_cards}</div>
    </section>

    {render_ad_slot('adSlotBottom', 'leaderboard')}
  </main>"""

        ld = [
            breadcrumb_jsonld(cfg["siteUrl"], [("Home", "index.html"), ("Exams", "exams.html"), (board, f"boards/{meta['slug']}.html"), (e["name"], rel_path)]),
            {"@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in exam_faqs]},
        ]
        out[rel_path] = render_page(
            data=data, rel_path=rel_path, root="../", page_id="exam", active_nav="exams",
            title=f"{e['name']} — Eligibility, Syllabus, Salary, Dates & How to Apply | ExamDesk India",
            description=f"Complete guide to {e['name']} ({board}): {qual_short} eligibility, {min_a}–{max_a} yrs age limit, {e['payLabel']} salary, pattern, syllabus, fees & official portal.",
            body_html=body, jsonld_items=ld,
        )
    return out


# ---------------------------------------------------------------------------
# Build Orchestrator + CSV Sync + Live Watcher/Server
# ---------------------------------------------------------------------------
def export_csv(target_dir: Path, data: Dict[str, Any]) -> Path:
    csv_path = target_dir / "exams_master.csv"
    with open(csv_path, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=CSV_FIELDS, extrasaction="ignore")
        w.writeheader()
        for e in data["exams"]:
            row = dict(e)
            if isinstance(row.get("syllabus"), list):
                row["syllabus"] = " | ".join(str(x).strip() for x in row["syllabus"])
            w.writerow(row)
    return csv_path


def import_csv_into_data(target_dir: Path, data: Dict[str, Any]) -> Dict[str, Any]:
    csv_path = target_dir / "exams_master.csv"
    if not csv_path.exists():
        raise FileNotFoundError(f"Missing {csv_path}")
    new_exams = []
    with open(csv_path, "r", encoding="utf-8-sig", newline="") as f:
        for row in csv.DictReader(f):
            eid = (row.get("id") or "").strip()
            if not eid:
                continue
            qual = (row.get("qual") or "grad").strip().lower()
            if qual not in QUAL_TO_QKEY:
                qual = "grad"
            new_exams.append({
                "id": eid,
                "board": (row.get("board") or "").strip(),
                "acronym": (row.get("acronym") or eid.upper()).strip(),
                "name": (row.get("name") or eid).strip(),
                "qual": qual,
                "qKey": QUAL_TO_QKEY[qual],
                "minAge": int(float(row.get("minAge") or 18)),
                "maxAge": int(float(row.get("maxAge") or 30)),
                "relax": (row.get("relax") or "OBC +3 • SC/ST +5").strip(),
                "pay": int(float(row.get("pay") or 0)),
                "payLabel": (row.get("payLabel") or "").strip(),
                "freqKey": (row.get("freqKey") or "freqAnnual").strip(),
                "fee": (row.get("fee") or "").strip(),
                "stages": (row.get("stages") or "").strip(),
                "url": (row.get("url") or "").strip(),
                "notificationUrl": (row.get("notificationUrl") or row.get("url") or "").strip(),
                "pop": int(float(row.get("pop") or 50)),
                "cycle": (row.get("cycle") or "").strip(),
                "status": (row.get("status") or "").strip(),
                "vacancies": (row.get("vacancies") or "").strip(),
                "appStart": (row.get("appStart") or "").strip(),
                "appEnd": (row.get("appEnd") or "").strip(),
                "examDate": (row.get("examDate") or "").strip(),
                "lastUpdated": (row.get("lastUpdated") or today_iso()).strip(),
                "syllabus": [s.strip() for s in (row.get("syllabus") or "").split("|") if s.strip()],
                "pattern": (row.get("pattern") or "").strip(),
                "overview": (row.get("overview") or "").strip(),
                "notes": (row.get("notes") or "").strip(),
            })
    if not new_exams:
        raise ValueError("No valid rows found in exams_master.csv")
    data["exams"] = new_exams
    return data


def bump_version(data: Dict[str, Any]) -> None:
    cfg = data.setdefault("config", {})
    t_iso = today_iso()
    cfg["lastUpdated"] = t_iso
    cfg["lastUpdatedDisplay"] = today_display()
    prefix = t_iso.replace("-", ".")
    cur = str(cfg.get("dataVersion", f"{prefix}.0"))
    if cur.startswith(prefix + "."):
        try:
            seq = int(cur.split(".")[-1]) + 1
        except ValueError:
            seq = 1
        cfg["dataVersion"] = f"{prefix}.{seq}"
    else:
        cfg["dataVersion"] = f"{prefix}.1"


def build_site(target_dir: Path, bump: bool = False, refresh_csv: bool = False) -> Dict[str, Any]:
    target_dir.mkdir(parents=True, exist_ok=True)
    backup_existing_site(target_dir)

    data_path = target_dir / "portal_data.json"
    if data_path.exists():
        data = json.loads(data_path.read_text(encoding="utf-8"))
    else:
        data = json.loads(DEFAULT_PORTAL_DATA_JSON)
        atomic_write(data_path, json.dumps(data, ensure_ascii=False, indent=2) + "\n")

    # Ensure config.contact exists (never overwrite user edits)
    cfg = data.setdefault("config", {})
    if "contact" not in cfg:
        cfg["contact"] = {
            "publisherName": "Prasoon Sinha",
            "email": "prasoonsinha2002@gmail.com",
            "country": "India",
            "responseWindow": "Usually within 2–3 business days",
        }
        atomic_write(data_path, json.dumps(data, ensure_ascii=False, indent=2) + "\n")
    if bump:
        bump_version(data)
        atomic_write(data_path, json.dumps(data, ensure_ascii=False, indent=2) + "\n")

    # Write shared assets
    atomic_write(target_dir / "assets" / "styles.css", STYLES_CSS)
    atomic_write(target_dir / "assets" / "portal.js", PORTAL_JS)

    # Generate all HTML pages
    generated: Dict[str, str] = {}
    generated["index.html"] = build_home_page(data)
    generated["updates.html"] = build_updates_page(data)
    generated["exams.html"] = build_exams_page(data)
    generated["eligibility.html"] = build_eligibility_page(data)
    generated["compare.html"] = build_compare_page(data)
    generated["checklist.html"] = build_checklist_page(data)
    generated["cutoffs.html"] = build_cutoffs_page(data)
    generated.update(build_policy_pages(data))
    generated.update(build_board_pages(data))
    generated.update(build_exam_pages(data))
    error_404 = build_404_page(data)

    for rel, html_text in generated.items():
        atomic_write(target_dir / rel, html_text)
    atomic_write(target_dir / "404.html", error_404)

    # Generate ads.txt, sitemap.xml, robots.txt, .gitignore
    ads = cfg.get("adsense", {})
    pub_id = str(ads.get("publisherId", "pub-3278670821504977")).strip()
    cert_id = str(ads.get("certAuthId", "f08c47fec0942fa0")).strip()
    if pub_id:
        atomic_write(target_dir / "ads.txt", f"google.com, {pub_id}, DIRECT, {cert_id}\n")

    site_url = str(cfg.get("siteUrl", "https://prasoon1180.github.io/ExamHub/")).rstrip("/") + "/"
    lastmod = cfg.get("lastUpdated", today_iso())
    sm_entries = []
    for rel in sorted(generated.keys()):
        if rel == "index.html":
            loc, prio, freq = site_url, "1.0", "daily"
        elif rel in ("updates.html", "exams.html", "eligibility.html", "compare.html", "checklist.html", "cutoffs.html"):
            loc, prio, freq = site_url + rel, "0.9", "daily" if rel == "updates.html" else "weekly"
        elif rel.startswith("boards/") or rel.startswith("exams/"):
            loc, prio, freq = site_url + rel, "0.8", "weekly"
        else:
            loc, prio, freq = site_url + rel, "0.4", "monthly"
        sm_entries.append(
            f"  <url>\n    <loc>{esc(loc)}</loc>\n    <lastmod>{lastmod}</lastmod>\n"
            f"    <changefreq>{freq}</changefreq>\n    <priority>{prio}</priority>\n  </url>"
        )
    atomic_write(
        target_dir / "sitemap.xml",
        '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        + "\n".join(sm_entries) + "\n</urlset>\n",
    )
    atomic_write(target_dir / "robots.txt", f"User-agent: *\nAllow: /\n\nSitemap: {site_url}sitemap.xml\n")
    sync_gitignore(target_dir)

    if refresh_csv or not (target_dir / "exams_master.csv").exists():
        export_csv(target_dir, data)

    print(
        f"[BUILD OK {datetime.now().strftime('%H:%M:%S')}] "
        f"{len(generated)} content pages + 404.html | sitemap.xml ({len(sm_entries)} URLs) | "
        f"assets/styles.css + assets/portal.js | v{cfg.get('dataVersion')}"
    )
    return data


class PortalWatcher(threading.Thread):
    def __init__(self, target_dir: Path, stop_event: threading.Event, interval: float = 1.5):
        super().__init__(daemon=True)
        self.target_dir = target_dir
        self.stop_event = stop_event
        self.interval = interval
        self.json_path = target_dir / "portal_data.json"
        self.csv_path = target_dir / "exams_master.csv"
        self.h_json = file_hash(self.json_path)
        self.h_csv = file_hash(self.csv_path)

    def run(self) -> None:
        while not self.stop_event.wait(self.interval):
            try:
                cj = file_hash(self.json_path)
                cc = file_hash(self.csv_path)
                if cc and cc != self.h_csv:
                    print("\n[WATCH] exams_master.csv changed -> importing & rebuilding all pages...")
                    data = json.loads(self.json_path.read_text(encoding="utf-8"))
                    data = import_csv_into_data(self.target_dir, data)
                    atomic_write(self.json_path, json.dumps(data, ensure_ascii=False, indent=2) + "\n")
                    build_site(self.target_dir, bump=True, refresh_csv=False)
                    self.h_json = file_hash(self.json_path)
                    self.h_csv = file_hash(self.csv_path)
                elif cj and cj != self.h_json:
                    print("\n[WATCH] portal_data.json changed -> rebuilding all pages...")
                    build_site(self.target_dir, bump=True, refresh_csv=True)
                    self.h_json = file_hash(self.json_path)
                    self.h_csv = file_hash(self.csv_path)
            except Exception as exc:
                print(f"[WATCH ERROR] {exc}")
                self.h_json = file_hash(self.json_path)
                self.h_csv = file_hash(self.csv_path)


def make_handler(target_dir: Path):
    class NoCacheHandler(http.server.SimpleHTTPRequestHandler):
        def __init__(self, *args, **kwargs):
            super().__init__(*args, directory=str(target_dir), **kwargs)

        def end_headers(self) -> None:
            self.send_header("Cache-Control", "no-store, no-cache, must-revalidate, max-age=0")
            super().end_headers()

    return NoCacheHandler


def serve_and_watch(target_dir: Path, port: int, open_browser: bool) -> None:
    stop_event = threading.Event()
    PortalWatcher(target_dir, stop_event).start()
    srv = http.server.ThreadingHTTPServer(("127.0.0.1", port), make_handler(target_dir))
    url = f"http://127.0.0.1:{port}/"
    print(f"\n[LIVE] Multi-page portal running at {url}")
    print(f"       Folder: {target_dir}")
    print("       Auto-rebuilds ALL pages on save to portal_data.json or exams_master.csv.")
    print("       Press Ctrl+C to stop.\n")
    if open_browser:
        threading.Timer(0.6, lambda: webbrowser.open(url)).start()
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        print("\n[STOP] Stopped cleanly.")
    finally:
        stop_event.set()
        srv.server_close()


def main() -> None:
    p = argparse.ArgumentParser(description="Build AdSense-ready multi-page ExamDesk India portal")
    p.add_argument("--dir", default=str(DEFAULT_TARGET_DIR))
    p.add_argument("--port", type=int, default=8000)
    p.add_argument("--serve", action="store_true", help="Keep running live watcher + preview server")
    p.add_argument("--no-browser", action="store_true")
    p.add_argument("--export-csv", action="store_true")
    p.add_argument("--import-csv", action="store_true")
    args = p.parse_args()

    target = Path(args.dir).expanduser().resolve()
    print(f"Target folder: {target}")

    if args.import_csv:
        dp = target / "portal_data.json"
        if not dp.exists():
            build_site(target)
        data = json.loads(dp.read_text(encoding="utf-8"))
        data = import_csv_into_data(target, data)
        atomic_write(dp, json.dumps(data, ensure_ascii=False, indent=2) + "\n")
        build_site(target, bump=True, refresh_csv=False)
        return

    data = build_site(target, bump=False, refresh_csv=args.export_csv)
    if args.export_csv:
        print("[EXPORT OK]", export_csv(target, data))
        return
    if args.serve:
        serve_and_watch(target, args.port, not args.no_browser)


if __name__ == "__main__":
    main()
