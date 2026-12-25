"use strict";
const ui = {
  uz: {
    title: "Operatsion tizimlar va Linux",
    home: "Mundarija", setup: "Labni sozlash", practice: "Mashqlar", missions: "Topshiriqlar", reference: "Lug‘at", scores: "Natijalar",
    book: "Darslik", contents: "Shu sahifada", labs: "Amaliy ishlar", next: "Keyingi", prev: "Oldingi", related: "Bog‘liq mavzular",
    steps: "Avval Labni sozlang. Boblarni o‘qib, P mashqlarini ko‘rsatma bilan, M topshiriqlarini mustaqil bajaring.",
    draft: "Tarjima dastlabki nusxa. Ayrim yangilanishlar faqat yaponcha matnda bor.",
    rules: "Umumiy qoidalar", search: "Bob, vazifa yoki buyruqni qidiring", empty: "Hech narsa topilmadi", read: "1-bobdan boshlash"
  },
  ru: {
    title: "Операционные системы и Linux",
    home: "Содержание", setup: "Настройка Lab", practice: "Упражнения", missions: "Задания", reference: "Справочник", scores: "Результаты",
    book: "Учебник", contents: "На этой странице", labs: "Практикум", next: "Далее", prev: "Назад", related: "По теме",
    steps: "Сначала настройте Lab. Читайте главы, выполняйте упражнения P по инструкции, а задания M самостоятельно.",
    draft: "Черновой перевод. Часть обновлений доступна только на японском.",
    rules: "Общие правила", search: "Поиск главы, задания или команды", empty: "Ничего не найдено", read: "Начать с главы 1"
  },
  ja: {
    title: "OSとLinuxの基本操作",
    home: "目次", setup: "初回準備", practice: "練習", missions: "自力課題", reference: "早見表", scores: "採点サイト",
    book: "教科書", contents: "このページの見出し", labs: "練習と自力課題", next: "次へ", prev: "前へ", related: "あわせて確認",
    steps: "初回はLabを準備します。本文を読んだら、Pでは手順を見ながら練習し、Mでは自分でコマンドを選びます。",
    draft: "",
    rules: "共通の手順", search: "章・課題・コマンドを検索", empty: "該当する教材がありません", read: "第1章から読む"
  }
};
const $ = selector => document.querySelector(selector);
const app = $("#app");
const note = $("#notice");
const chapters = Array.from({length:12}, (_,i)=>String(i+1).padStart(2,"0"));
const tasks = ["P0","P1","M1","P2","M2","P3","M3","P4","M4","P5","M5","P6","M6","M7"];
const topics = [["01","03","04"],["04","05"],["06","07"],["08","09"],["10"],["11"],["12"],["06","07","10","11"]];
const study = [...chapters,"afterword"];
const main = ["home","setup","practice","missions","reference","scores"];
const books = {};
let lang = "uz", t, api = "";
const esc = value => String(value).replaceAll("&","&amp;").replaceAll("<","&lt;").replaceAll(">","&gt;").replaceAll('"',"&quot;");
const link = (id,label) => '<a href="#'+lang+'/'+id+'">'+esc(label)+'</a>';
const title = id => books[lang][id]?.title || t[id];
const route = () => location.hash.slice(1).split("/");
function navigate(id) { location.hash = lang+"/"+id; }
function language() {
  const [selected] = route();
  if (Object.hasOwn(ui,selected)) lang = selected;
  t = ui[lang];

  document.documentElement.lang = lang;

  for (const button of document.querySelectorAll("#langs button")) {
    button.setAttribute("aria-pressed",button.lang === lang);
    button.onclick = () => {location.hash = button.lang+"/"+(route()[1] || "home");};
  }
  $(".brand").href = "#"+lang+"/home";
}
function terminal() {
  return '<div class="terminal" aria-hidden="true"><span>● &nbsp;● &nbsp;● &nbsp; &nbsp; ubuntu</span><br><b>$</b> id -un<br>ssm-user<br><b>$</b> pwd<br>/home/ssm-user<br><b>$</b> ▌</div>';
}
function list(ids) {
  return ids.map(id=>'<a class="row" data-id="'+id+'" href="#'+lang+'/'+id+'"><b>'+id+'</b><span>'+
    esc(title(id).replace(/^(第\d+章|Глава \d+\.|\d+-bob\.|[PM]\d\.?)\s*/,""))+'</span>'+
    '<i>→</i>'+'</a>').join("");
}
function home() {
  return '<section class="welcome"><div><small>JDU &nbsp; / &nbsp; 2026</small><h1>'+t.title+'</h1><p>'+t.steps+'</p><div class="links">'+link("setup",t.setup)+link("01",t.read+" →")+'</div></div>'+terminal()+'</section>'+
    '<input id="search" type="search" placeholder="'+t.search+'" aria-label="'+t.search+'"><p id="empty" hidden>'+t.empty+'</p>'+
    '<div class="columns"><section><h2>'+t.book+'</h2>'+list(chapters)+'<p>'+link("afterword",title("afterword"))+' · '+link("reference",t.reference)+'</p></section>'+
    '<section><h2>'+t.labs+'</h2>'+list(tasks)+'</section></div>';
}
const info = {
  ja: ["採点サイトを開く", "教員から案内された採点サイトを開き、JDUのGoogleアカウントでログインします。初回だけ、本人のLabを連携します。", "サイトのURLは授業でお知らせします。"],
  ru: ["Открыть проверку", "Войдите на отдельный сайт проверки с аккаунтом Google университета JDU. При первом входе подключите свой Lab.", "Адрес сайта сообщит преподаватель."],
  uz: ["Baholash saytini ochish", "Baholash saytiga JDU Google hisobingiz bilan kiring. Birinchi marta o‘z Lab muhitingizni bog‘lang.", "Sayt manzilini o‘qituvchidan oling."]
};
function grading(id) {
  const task = tasks.includes(id) ? id : "";
  const url = api+"/checks?lang="+lang+(task?"&amp;task="+task:"");
  return '<div class="status"><p>'+info[lang][1]+'</p>'+(api ? '<a target="_blank" rel="noopener noreferrer" href="'+url+'">'+info[lang][0]+' '+task+' ↗</a>' : '<strong>'+info[lang][2]+' '+task+'</strong>')+'</div>';
}
function reader(id) {
  if (id === "scores") return '<h1>'+t.scores+'</h1>'+grading(id)+list(tasks);
  const task = tasks.includes(id);
  const seq = task ? tasks : study;
  const n = seq.indexOf(id);
  const related = task ? topics[+id[1]] : tasks.filter(task=>topics[+task[1]].includes(id));
  const guide = id.startsWith("P") ? "practice":"missions";
  const aside = '<aside><h2>'+t.related+'</h2>'+
    (task ? link(guide,t.rules) : "")+related.map(k=>link(k,title(k))).join("")+
    link("reference",t.reference)+link("home",t.home)+'</aside>';
  const next = n<0 ? "" : '<div class="pager">'+link(seq[n-1]||"home","← "+t.prev+" · "+title(seq[n-1]||"home"))+
    link(seq[n+1]||"home",t.next+" · "+title(seq[n+1]||"home")+" →")+'</div>';
  const guideList = ["practice","missions"].includes(id) ? list(tasks.filter(k=>k[0]===id[0].toUpperCase())) : "";
  return '<div class="reader"><article><h1>'+esc(title(id))+'</h1>'+guideList+(task?grading(id):"")+
    '<div id="toc"></div><div id="body">'+books[lang][id].body.replaceAll('href="#','href="#'+lang+'/')+'</div>'+next+'</article>'+aside+'</div>';
}
function wire() {
  if ($("#search")) {
    const rows = [...document.querySelectorAll(".row")];
    const index = rows.map(row=> {
      const doc = new DOMParser().parseFromString(books[lang][row.dataset.id].body,"text/html");
      return (row.dataset.id+" "+title(row.dataset.id)+" "+doc.body.textContent).toLowerCase();
    });
    $("#search").oninput = e=>{
      const q = e.target.value.trim().toLowerCase();
      rows.forEach((row,i)=>{row.hidden = !index[i].includes(q);});
      $("#empty").hidden = rows.some(row=>!row.hidden);
    };
  }
  if ($("#toc")) {
    const headings = [...document.querySelectorAll("#body h2")];
    if (!headings.length) headings.push(...document.querySelectorAll("#body h3"));
    if (headings.length > 1) {
      $("#toc").innerHTML = '<details><summary>'+t.contents+'</summary></details>';
      for (const h of headings) {
        const btn = document.createElement("button");
        btn.textContent = h.textContent;
        btn.onclick = ()=>{ h.tabIndex=-1; h.focus(); h.scrollIntoView(); };
        $("#toc details").append(btn);
      }
    }
    for (const img of document.querySelectorAll("#body img")) {
      const a = document.createElement("a");
      a.href = img.src; a.target = "_blank"; a.rel="noreferrer";
      img.replaceWith(a); a.append(img);
    }
  }
}
async function render() {
  language();

  const selected = lang;
  note.textContent="";
  try {
    if (!books[selected]) {
      const res = await fetch(selected+".json");
      if (!res.ok) throw Error();
      books[selected] = await res.json();
    }
    if (selected !== lang) return;
    const id = route()[1] || "home";
    if (!Object.hasOwn(books[lang],id) && !["scores","home"].includes(id)) return navigate("home");
    document.title = title(id)+" · OS & Linux";

    app.innerHTML = '<nav class="menu">'+main.map(k=>link(k,t[k])).join("")+'</nav>'+
      (t.draft?'<p class="draft">'+t.draft+'</p>':"")+(id==="home"?home():reader(id));
    const active = tasks.includes(id) ? (id.startsWith("P")?"practice":"missions") : id;
    $('.menu a[href="#'+lang+'/'+active+'"]')?.setAttribute("aria-current","page");
    wire();
    app.focus({preventScroll:true});
    window.scrollTo(0,0);
  } catch {note.textContent="Reload · Обновить · 再読み込み";}
}
async function start() {
  try {
    const config = await (await fetch("config.json",{cache:"no-store"})).json();
    if (/^https:\/\/[a-z0-9]+\.execute-api\.[a-z0-9-]+\.amazonaws\.com$/.test(config.api)) api = config.api;
  } catch { /* The public reader also works before the teacher publishes the grading URL. */ }
  window.addEventListener("hashchange",render);
  render();
}
start();
