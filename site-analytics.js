/*
 * 独立站通用访问埋点 —— 上报到 metaver.vip 后台统计（/admin/analytics）
 *
 * 用法：把本文件放到站点根目录，在每个 HTML 页面的 </head> 前加：
 *   <script src="/site-analytics.js" defer></script>
 * 子路径站点（如 GitHub Pages 的 /FreePhoto/）也可以用绝对路径 /site-analytics.js。
 * 单文件小游戏可以把整段内容直接内联进 <script> 标签。
 *
 * 设计要点：
 * - 无框架依赖，兼容静态页与 Vite SPA；拦截 history.pushState/replaceState 与 popstate/hashchange，
 *   所以前端路由跳转也会记为一次 PAGE_VIEW。
 * - 用 text/plain 发送 JSON：属于 CORS 安全列表内的简单请求，不触发预检，
 *   少一次网络往返，页面卸载时上报成功率更高。
 * - 站点标识由服务端按 Origin 白名单判定，本脚本不传 site，也无法伪造其他站点数据；
 *   白名单在 andy-homepage 的 lib/analytics.ts (ANALYTICS_COLLECT_ORIGINS)。
 * - 所有异常静默处理，埋点失败绝不影响页面。
 */
(function () {
  "use strict";

  if (navigator.doNotTrack === "1" || navigator.globalPrivacyControl || location.hostname !== "aipmandy.github.io" || !location.pathname.startsWith("/FreeCover/")) return;
  var ENDPOINT = "https://metaver.vip/api/analytics/collect";
  var SESSION_KEY = "site_analytics_session";
  var PLAIN_TEXT = "text/plain;charset=UTF-8";

  function sessionId() {
    try {
      var value = window.localStorage.getItem(SESSION_KEY);
      if (!value) {
        value =
          window.crypto && typeof window.crypto.randomUUID === "function"
            ? window.crypto.randomUUID()
            : "s-" + Date.now().toString(36) + "-" + Math.random().toString(36).slice(2);
        window.localStorage.setItem(SESSION_KEY, value);
      }
      return value;
    } catch (e) {
      return undefined;
    }
  }

  // Only transmit a fixed source category. No query, referrer URL, content or filename.
  function source() {
    try {
      if (new URLSearchParams(location.search).has("utm_source")) return "utm:campaign";
      if (!document.referrer) return;
      const h = new URL(document.referrer).hostname.toLowerCase().replace(/^www\./,"");
      const known = ["google.com","google.cn","bing.com","baidu.com","duckduckgo.com","sogou.com",
        "chatgpt.com","perplexity.ai","doubao.com","claude.ai","deepseek.com","gemini.google.com",
        "weixin.qq.com","weibo.com","x.com","t.co","zhihu.com","xiaohongshu.com","douyin.com","linkedin.com","reddit.com",
        "github.com","aipmandy.github.io","metaver.vip","lovexff.vip","qileme.top","a6no1.cn","k.a6no1.cn","game.a6no1.cn"];
      const domain = known.find(d => h === d || h.endsWith("." + d));
      return "https://" + (domain || "external.invalid");
    } catch {}
  }
  function currentPath() {
    return window.location.pathname || "/";
  }

  function send(payload) {
    if (navigator.doNotTrack === "1" || navigator.globalPrivacyControl) return;
    var body;
    try {
      body = JSON.stringify(payload);
    } catch (e) {
      return;
    }

    try {
      if (navigator.sendBeacon) {
        var blob = new Blob([body], { type: PLAIN_TEXT });
        if (navigator.sendBeacon(ENDPOINT, blob)) return;
      }
    } catch (e) {
      /* 降级到 fetch */
    }

    try {
      fetch(ENDPOINT, {
        method: "POST",
        headers: { "Content-Type": PLAIN_TEXT },
        body: body,
        keepalive: true,
        mode: "cors",
        credentials: "omit"
      }).catch(function () {});
    } catch (e) {
      /* 埋点失败不影响页面 */
    }
  }

  var lastPath = null;

  function trackPageView() {
    var path = currentPath();
    if (path === lastPath) return;
    lastPath = path;
    send({
      type: "PAGE_VIEW",
      path: path,
      sessionId: sessionId(),
      referrer: source(), target: "aw:v1"
    });
  }

  // Only fixed actions leave the editor. Do not capture labels, file links or project data.
  let example = false;
  document.addEventListener("freekit:step", function (e) {
    const step = e.detail;
    if (!step || step.product !== "FreeCover") return;
    if (step.event === "demo") { example = true; return; }
    if (example || !["export", "brief_copied", "consult_visit"].includes(step.event)) return;
    send({type: "EVENT", path: currentPath(), sessionId: sessionId(), target: "aw:" + step.event});
  });
  document.addEventListener("click", function (e) {
    if (!e.isTrusted || example) return;
    const el = e.target.closest?.("a[href], button");
    if (!el) return;
    send({type: "CLICK", path: currentPath(), sessionId: sessionId(), target: el.tagName === "A" ? "link" : "button"});
  }, true);
  trackPageView();
})();
