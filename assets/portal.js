(function () {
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
