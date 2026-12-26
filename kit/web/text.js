// The words of both pages. The language menu works like the one on jzeno.online and keeps the same choice. Words: words/CODE.json, English is in the HTML.
// code: [name, flag, the word "language", English name]
const LANGS = {
  "en": ["English", "gb", "Language", "English"],
  "vi": ["Tiếng Việt", "vn", "Ngôn ngữ", "Vietnamese"],
  "zh-Hans": ["简体中文", "cn", "语言", "Chinese (Simplified)"],
  "zh-Hant": ["繁體中文", "tw", "語言", "Chinese (Traditional)"],
  "ja": ["日本語", "jp", "言語", "Japanese"],
  "ko": ["한국어", "kr", "언어", "Korean"],
  "de": ["Deutsch", "de", "Sprache", "German"],
  "fr": ["Français", "fr", "Langue", "French"],
  "es": ["Español", "es", "Idioma", "Spanish"],
  "pt": ["Português", "br", "Idioma", "Portuguese"],
  "hi": ["हिन्दी", "in", "भाषा", "Hindi"],
  "id": ["Bahasa Indonesia", "id", "Bahasa", "Indonesian"],
  "ar": ["العربية", "sa", "اللغة", "Arabic"],
  "ru": ["Русский", "ru", "Язык", "Russian"],
  "it": ["Italiano", "it", "Lingua", "Italian"],
  "th": ["ไทย", "th", "ภาษา", "Thai"],
  "tr": ["Türkçe", "tr", "Dil", "Turkish"],
  "nl": ["Nederlands", "nl", "Taal", "Dutch"],
  "sv": ["Svenska", "se", "Språk", "Swedish"],
  "pl": ["Polski", "pl", "Język", "Polish"],
  "ms": ["Bahasa Melayu", "my", "Bahasa", "Malay"],
  "uk": ["Українська", "ua", "Мова", "Ukrainian"],
  "ro": ["Română", "ro", "Limbă", "Romanian"],
  "bn": ["বাংলা", "bd", "ভাষা", "Bangla"],
  "fil": ["Filipino", "ph", "Wika", "Filipino"],
  "he": ["עברית", "il", "שפה", "Hebrew"],
  "no": ["Norsk bokmål", "no", "Språk", "Norwegian"],
  "da": ["Dansk", "dk", "Sprog", "Danish"],
  "fi": ["Suomi", "fi", "Kieli", "Finnish"],
  "cs": ["Čeština", "cz", "Jazyk", "Czech"],
  "el": ["Ελληνικά", "gr", "Γλώσσα", "Greek"],
  "af": ["Afrikaans", "za", "Taal", "Afrikaans"],
  "sq": ["Shqip", "al", "Gjuha", "Albanian"],
  "am": ["አማርኛ", "et", "ቋንቋ", "Amharic"],
  "hy": ["Հայերեն", "am", "Լեզու", "Armenian"],
  "as": ["অসমীয়া", "in", "ভাষা", "Assamese"],
  "az": ["Azərbaycan", "az", "Dil", "Azerbaijani"],
  "eu": ["Euskara", "es-pv", "Hizkuntza", "Basque"],
  "be": ["Беларуская", "by", "Мова", "Belarusian"],
  "bs": ["Bosanski", "ba", "Jezik", "Bosnian"],
  "bg": ["Български", "bg", "Език", "Bulgarian"],
  "my": ["မြန်မာ", "mm", "ဘာသာစကား", "Burmese"],
  "ca": ["Català", "es-ct", "Idioma", "Catalan"],
  "hr": ["Hrvatski", "hr", "Jezik", "Croatian"],
  "et": ["Eesti", "ee", "Keel", "Estonian"],
  "gl": ["Galego", "es-ga", "Idioma", "Galician"],
  "ka": ["ქართული", "ge", "ენა", "Georgian"],
  "gu": ["ગુજરાતી", "in", "ભાષા", "Gujarati"],
  "ha": ["Hausa", "ng", "Harshe", "Hausa"],
  "hu": ["Magyar", "hu", "Nyelv", "Hungarian"],
  "is": ["Íslenska", "is", "Tungumál", "Icelandic"],
  "ig": ["Igbo", "ng", "Asụsụ", "Igbo"],
  "ga": ["Gaeilge", "ie", "Teanga", "Irish"],
  "jv": ["Basa Jawa", "id", "Basa", "Javanese"],
  "kn": ["ಕನ್ನಡ", "in", "ಭಾಷೆ", "Kannada"],
  "kk": ["Қазақ тілі", "kz", "Тіл", "Kazakh"],
  "km": ["ខ្មែរ", "kh", "ភាសា", "Khmer"],
  "ku": ["Kurdî", "iq", "Ziman", "Kurdish"],
  "ky": ["Кыргызча", "kg", "Тил", "Kyrgyz"],
  "lo": ["ລາວ", "la", "ພາສາ", "Lao"],
  "lv": ["Latviešu", "lv", "Valoda", "Latvian"],
  "lt": ["Lietuvių", "lt", "Kalba", "Lithuanian"],
  "lb": ["Lëtzebuergesch", "lu", "Sprooch", "Luxembourgish"],
  "mk": ["Македонски", "mk", "Јазик", "Macedonian"],
  "mg": ["Malagasy", "mg", "Fiteny", "Malagasy"],
  "ml": ["മലയാളം", "in", "ഭാഷ", "Malayalam"],
  "mt": ["Malti", "mt", "Lingwa", "Maltese"],
  "mi": ["Te Reo Māori", "nz", "Reo", "Maori"],
  "mr": ["मराठी", "in", "भाषा", "Marathi"],
  "mn": ["Монгол", "mn", "Хэл", "Mongolian"],
  "ne": ["नेपाली", "np", "भाषा", "Nepali"],
  "or": ["ଓଡ଼ିଆ", "in", "ଭାଷା", "Odia"],
  "ps": ["پښتو", "af", "ژبه", "Pashto"],
  "fa": ["فارسی", "ir", "زبان", "Persian"],
  "pa": ["ਪੰਜਾਬੀ", "in", "ਭਾਸ਼ਾ", "Punjabi"],
  "rm": ["Rumantsch", "ch", "Lingua", "Romansh"],
  "sr": ["Српски", "rs", "Језик", "Serbian"],
  "si": ["සිංහල", "lk", "භාෂාව", "Sinhala"],
  "sk": ["Slovenčina", "sk", "Jazyk", "Slovak"],
  "sl": ["Slovenščina", "si", "Jezik", "Slovenian"],
  "so": ["Soomaali", "so", "Luqadda", "Somali"],
  "su": ["Basa Sunda", "id", "Basa", "Sundanese"],
  "sw": ["Kiswahili", "ke", "Lugha", "Swahili"],
  "gsw": ["Schwiizerdütsch", "ch", "Sprach", "Swiss German"],
  "ta": ["தமிழ்", "in", "மொழி", "Tamil"],
  "te": ["తెలుగు", "in", "భాష", "Telugu"],
  "ur": ["اردو", "pk", "زبان", "Urdu"],
  "uz": ["Oʻzbek", "uz", "Til", "Uzbek"],
  "cy": ["Cymraeg", "gb-wls", "Iaith", "Welsh"],
  "yo": ["Yorùbá", "ng", "Èdè", "Yoruba"],
  "zu": ["isiZulu", "za", "Ulimi", "Zulu"],
};
const RTL = ['ar', 'fa', 'he', 'ps', 'ur'], KEY = 'portfolio-language', here = new URL('./', import.meta.url).href, $ = s => document.querySelector(s);
const read = async code => { const r = await fetch(`${here}words/${code}.json`); if (!r.ok) throw Error(`words/${code}.json is missing`); return r.json(); };
const english = await read('en'); let words = english;
export const say = k => words[k] ?? english[k];

const safe = s => s.replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' })[c]);
const rich = (s, href) => safe(s).replace(/\*([^*]+)\*/g, '<b dir="auto">$1</b>').replace(/\[([^\]]+)\]/g, `<a href="${href}">$1</a>`);
function known(tag) {
  if (!tag) return; if (tag in LANGS) return tag; const [base, region] = tag.toLowerCase().split('-');
  if (base === 'zh') return /^(hant|tw|hk|mo)$/.test(region ?? '') ? 'zh-Hant' : 'zh-Hans';
  return ({ nb: 'no', nn: 'no', tl: 'fil', iw: 'he', in: 'id' })[base] ?? (base in LANGS ? base : undefined);
}

const menu = $('#language'), panel = menu.querySelector('.locale-panel'), head = menu.querySelector('summary'), find = document.createElement('input'), list = document.createElement('div'), rows = [];
find.type = 'search'; find.className = 'locale-search'; find.autocomplete = 'off'; find.spellcheck = false; list.className = 'locale-list'; panel.append(find, list);
for (const [code, [name, flag, , inEnglish]] of Object.entries(LANGS)) {
  const b = document.createElement('button'); b.type = 'button'; b.lang = code; b.innerHTML = `<img class="locale-flag" src="${here}flags/${flag}.svg" alt="" loading="lazy"><span>${name}</span>`;
  b.onclick = () => { apply(code, true); menu.open = false; head.focus(); }; list.append(b); rows.push({ b, code, text: `${name} ${inEnglish} ${code}`.toLowerCase() });
}
const sift = () => { const q = find.value.trim().toLowerCase(); for (const r of rows) r.b.hidden = !r.text.includes(q); }; find.oninput = sift;
menu.addEventListener('toggle', () => { if (menu.open) { find.value = ''; sift(); requestAnimationFrame(() => find.focus()); } });
addEventListener('pointerdown', e => { if (!menu.contains(e.target)) menu.open = false; });
menu.addEventListener('keydown', e => { if (e.key === 'Escape' && menu.open) { menu.open = false; head.focus(); } });

let last;
async function apply(code, save) {
  last = code; let w = english; try { w = code === 'en' ? english : await read(code); } catch (e) { console.error(e); } if (last !== code) return; words = w;
  const [name, flag, title] = LANGS[code]; document.documentElement.lang = code; document.documentElement.dir = RTL.includes(code) ? 'rtl' : 'ltr';
  for (const e of document.querySelectorAll('[data-t]')) { const x = rich(say(e.dataset.t), e.dataset.href); e.innerHTML = 'lines' in e.dataset ? x.split(/(?<=[.!?。！？।։።။។])\s*/).map(y => `<span>${y}</span>`).join(' ') : x; }
  for (const e of document.querySelectorAll('[data-hint]')) { e.placeholder = say(e.dataset.hint); e.setAttribute('aria-label', say(e.dataset.hint)); }
  head.querySelector('img').src = `${here}flags/${flag}.svg`; head.querySelector('.locale-current').textContent = name; head.setAttribute('aria-label', `${title}: ${name}`); find.placeholder = `${title} (${rows.length})…`; find.setAttribute('aria-label', title);
  for (const r of rows) r.b.setAttribute('aria-pressed', r.code === code);
  if (save) { const u = new URL(location.href); u.searchParams.set('lang', code); history.replaceState(null, '', u); try { localStorage.setItem(KEY, code); } catch { } }
  dispatchEvent(new Event('words'));
}
let kept; try { kept = localStorage.getItem(KEY); } catch { }
await apply(known(new URLSearchParams(location.search).get('lang')) ?? known(kept) ?? navigator.languages.map(known).find(Boolean) ?? 'en');
