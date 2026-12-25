// Keep previously shared bookmarks working. New pages use ordinary links.
function followBookmark() {
  const match = /^#(ja|ru|uz)\/(home|setup|practice|missions|reference|afterword|scores|0[1-9]|1[0-2]|P[0-6]|M[1-7])$/.exec(location.hash);
  if (!match) return;
  const [, lang, key] = match;
  const page = /^\d/.test(key) ? "c" + key : key.toLowerCase();
  const home = lang === "ja" ? "index.html" : lang + ".html";
  location.replace(key === "home" ? home : lang + "-" + page + ".html");
}
window.addEventListener("hashchange", followBookmark);
followBookmark();
