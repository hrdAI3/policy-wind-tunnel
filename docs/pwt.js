/* ===================================================================
   Policy Wind Tunnel — application logic
   Model math (GALLUP / SHIFT_COEF / calibration / applyShock) is ported
   VERBATIM from the original so the Dobbs verdict still lands on truth.
   Renderer, interaction, loading and motion are upgraded.
   =================================================================== */
(function () {
  "use strict";

  /* =================================================================
     i18n
     ================================================================= */
  var T = {
    en: {
      nav_what: "Overview", nav_how: "Method", nav_open: "Open problem",
      kicker: "Policy Wind Tunnel",
      h1: "Fire a shock. Watch opinion move.",
      lead: "Every particle is one real respondent from the World Values Survey, Wave 7 — 97,220 people across 66 societies, coloured by political lean (left ↔ right). Pick a policy scenario and watch the relevant opinion shift. The Dobbs abortion case is the worked example, calibrated to real Gallup data.",
      lg_left: "left", lg_right: "right", lg_pl: "pro-life", lg_pc: "pro-choice",
      lg_reject: "rejects", lg_accept: "accepts", lg_strict: "stricter", lg_open: "more open",
      scroll: "Method & evidence",
      lbl_scenario: "Scenario", lbl_live: "Live simulation", lbl_tech: "Technical view",
      fig_globe: "FIG. 1 — Respondent globe", fig_dist: "Stance distribution by party", fig_verdict: "What really happened after Dobbs (Gallup, measured)",
      rf_step: "Real event · 2022 Dobbs", rf_h: "What really happened in the polls after the Supreme Court overturned Roe", rf_tag: "Real data · not simulated",
      rf_src: "% who call themselves pro-choice · source Gallup Values &amp; Beliefs / Pew (2021 → 2022) · per 100 people",
      rf_note: "Press Replay and the globe below animates these <b>2,596</b> real U.S. respondents, playing out this real shift — the headline numbers ARE the Gallup-measured truth above.",
      ph_custom: "Describe a policy shock…  (e.g. Supreme Court overturns same-sex marriage)",
      dir_up: "→ pro-choice", dir_down: "→ pro-life",
      fire: "▶ Replay: see what really happened", reset: "Reset", scn_prefix: "Scenario",
      stage_ttl: "WVS Wave 7 · 97,220 respondents",
      ax_lo: "pro-life 0.0", ax_mid: "0.5 threshold", ax_hi: "1.0 pro-choice",
      st_idle: "IDLE", st_running: "RUNNING", st_done: "COMPLETE",
      st_round: "ROUND", st_simmed: "respondents simulated", st_elapsed: "ELAPSED",
      feed_ttl: "Simulated reactions · illustrative role-play", feed_wait: "Run the simulation — illustrative, template-generated reactions stream here (not transcripts of real people).",
      pole_pc: "PRO-CHOICE", pole_pl: "PRO-LIFE", eq_line: "0.5 threshold",
      geo_cap: "position = home society", leg_left: "pro-life", leg_right: "pro-choice",
      step_pick: "Pick a scenario", step_run: "Replay", st_simmed_s: "simulated",
      lead2: "Each glowing dot is one real U.S. respondent. Pick a scenario, run it, and watch the crowd's stance migrate between red (pro-life) and blue (pro-choice).",
      scope_note: "⚗ Calibrated &amp; validated on <b>abortion / Dobbs only</b>. The \"pro-choice share\" is the <b>verification target</b> (it is what Gallup measures). Other issues are illustrative only.",
      vs_mini: "⚡ Same blind test, our by-group forecast is <b>3× more accurate</b> than just asking GPT (0.030 vs 0.087 error) · out-of-sample",
      sample_btn: "🔍 See one real agent's data + how it moves",
      cal_sticker: "CAL: DOBBS/ABORTION · DIR ✓ · BASELINE ✓ · MAG: INTERVAL-ONLY · MAE 0.037 (= uniform 0.037)",
      cal_class_lbl: "CALIBRATION CLASS",
      abstract_strip: "WHAT: by-party pro-choice-share prediction on real WVS. HOW: cluster→seed→shock→aggregate (pwt, 95 tests). TRUST: direction ✓, baseline ✓, diff-sign transfers 85%, but MAE ties baseline 0.037≈0.037 — Dobbs only.",
      h1_app: "An instrument, not an oracle.",
      hero_oracle_lead: "We simulate a real population and ask: can a policy shock's by-party opinion split be predicted? Each glowing dot is one real U.S. respondent, coloured by political lean.",
      active_zone: "ACTIVE MEASUREMENT ZONE",
      band_interval: "interval-only · magnitude is exogenous (news salience)",
      band_caption: "The dashed line is the uniform baseline. Watch it stay on top of the model line — intensity-weighting does not separate from it (illustrative).",
      led_eye: "VALIDATION LEDGER",
      led_h: "What it passes — and what it ties.",
      led_pass_chip: "PASS",
      led_pass_body: "DIRECTION ✓ · BASELINE-SHARE vs GALLUP ✓ · DIFFERENTIAL SIGN transfers out-of-sample on 2 independent shocks (immigration + court-confidence) · polarizing diff-sign 8/8 · all folds 17/20 = 85%",
      led_null_chip: "NULL RESULT",
      led_eq_l: "INTENSITY-WEIGHTED MAE",
      led_eq_r: "UNIFORM BASELINE",
      led_null_cap: "Intensity-weighting does NOT beat a uniform baseline on absolute by-party MAE. A shock's magnitude is exogenous (news salience) → we report an interval, never a point. This is the result we are proudest of being honest about.",
      led_st_dir: "DIRECTION",
      led_st_dir_v: "✓ matched",
      led_st_diff: "DIFF-SIGN",
      led_st_diff_v: "✓ transfers (85%)",
      led_st_mae: "MAGNITUDE MAE",
      led_st_mae_v: "✗ ties baseline",
      scope_eye: "THE BOX IT WORKS IN",
      scope_fence_body: "Calibrated and validated on ABORTION / DOBBS only. The 'pro-choice share' is the verification target — Gallup measures exactly that. Dobbs is the cleanest natural experiment available (one sharp shock + by-party before/after truth). Other issues in the simulator are illustrative only. The real-LLM role-play path is still NO-GO on the differential.",
      us_hero: "United States · {n} modelled respondents",
      layout_geo: "World", layout_val: "Value",
      sphere_cap: "Each particle = one real WVS Wave 7 respondent — 97,220 people, 66 societies. The 2,596 U.S. respondents are calibrated and animated.",
      vd_empty: "Run a simulation — this readout will tell you, in plain words, what just happened.",
      shock: "Shock strength", mob_dem: "Dem mobilization", mob_indep: "Indep mobilization", mob_rep: "Rep mobilization",
      adv_sum: "Advanced parameters — shock strength + per-party mobilization",
      th_sub: "Subgroup", th_base: "Baseline", th_now: "Model", th_md: "Model Δ", th_td: "Gallup Δ", th_v: "Verdict",
      tip: "With all mobilization at 1.0×, Independents (sitting on the 0.5 line) jump more than Democrats — backwards from reality. To match the real Dobbs numbers you must crank Dem mobilization well above the others. That asymmetry is the unsolved problem.",
      disc: "This canvas is an illustrative instrument. Baseline shares are real Gallup figures; the on-click dynamics — agents, quotes, live deltas — are a simplified demo built for intuition, not the backend. Custom scenarios apply the same threshold-crossing mechanism; the only calibrated case is Dobbs.",
      foot_cite1: "Data — World Values Survey Association, Wave 7 (2017–2022). Cite WVS when using.",
      foot_cite2: "Ground truth — Gallup Values & Beliefs (May 2022); Pew Research abortion series.",
      foot_tag: "Simulate to predict · calibrate to reality · report the gaps honestly.",
      grp_dem: "Democrats", grp_indep: "Independents", grp_rep: "Republicans", grp_all: "All adults",
      v_hit: "hit", v_near: "near", v_miss: "miss", lang: "EN",
      loading: "Decoding 97,220 respondents",
      scn_dobbs: "Roe overturned", scn_samesex: "Same-sex acceptance shock",
      scn_immig: "Immigration backlash", scn_custom: "Custom",
      scn_dobbs_lbl: "SCOTUS Dobbs draft leak — Roe overturned (May 2022) · drives real WVS Q184 (abortion)",
      scn_samesex_lbl: "Pro-acceptance shock on homosexuality — drives real WVS Q182 (illustrative dynamics)",
      scn_immig_lbl: "Backlash pushing stricter immigration — drives real WVS Q121 (illustrative dynamics)",
      scn_custom_lbl: "Custom shock (illustrative — uses the sliders)",
      tag_calibrated: "calibrated", tag_illus: "illustrative", tag_yours: "yours",
      vd_head_up: "After {scn}, support for the {side} side grew by about {n} points — now {post} in 100 Americans lean {side}.",
      vd_head_flat: "After {scn}, opinion barely moved — about {n} in 100 Americans changed which side of the middle they sit on.",
      side_choice: "pro-choice", side_life: "pro-life",
      vd_baseline: "baseline", vd_model: "after shock",
      vd_sub: "2,596 real U.S. respondents (WVS, calibrated to Gallup). We count who crosses the 0.5 threshold, simulated over 4 rounds.",
      vd_explain: "Each person sits somewhere from strongly pro-life to strongly pro-choice. We count how many land on the {side} side of the middle line (0.5). A shock pushes people one way, and some cross.",
      tech_intro: "Democrats, Independents, and Republicans each span the whole spectrum from pro-life to pro-choice. The headline stat counts only those right of the midline (0.5). A shock slides everyone one way; some cross that midline and flip the headline.",
      foot2: "\u2190 Back to the overview",
      vd_real: "Compared to reality — {real} The model matches direction and overall size; the Dem-vs-Indep gap is the part it still gets wrong.",
      vd_real_dobbs: "Real Gallup/Pew after Dobbs: about +6 overall, Democrats +13, Independents +7.",
      vd_real_generic: "Illustrative scenario with no calibrated ground truth — read the numbers as a what-if, not a measurement.",
      gl_hardest: "mobilized hardest", gl_moderate: "moved moderately", gl_barely: "barely budged",
      gl_droppedhard: "dropped hardest", gl_dropmod: "dropped moderately", gl_flat: "barely budged",
      in100: "in 100",
      churchgoer: "weekly churchgoer", suburban: "suburban", urban: "urban", rural: "rural",
      retired: "retired", student: "student", veteran: "veteran", parent: "parent of two",
      smallbiz: "small-business owner", nurse: "nurse", teacher: "teacher", firstvoter: "first-time voter"
    },
    zh: {
      nav_what: "总览", nav_how: "原理", nav_open: "开放难题",
      kicker: "政策风洞",
      h1: "放一记冲击,看意见移动。",
      lead: "每个粒子都是一位真实受访者 —— WVS 第 7 轮,66 个社会、97,220 人,按左右政治倾向着色。选一个政策情景放下冲击,看相关人群的意见如何移动。以真实 Gallup 校准的 Dobbs 堕胎案为样例。",
      lg_left: "左", lg_right: "右", lg_pl: "pro-life", lg_pc: "pro-choice",
      lg_reject: "反对", lg_accept: "接受", lg_strict: "更严", lg_open: "更开放",
      scroll: "原理与证据",
      lbl_scenario: "情景", lbl_live: "实时模拟", lbl_tech: "技术视图",
      fig_globe: "图 1 — 受访者地球", fig_dist: "各党立场分布", fig_verdict: "Dobbs 之后真实发生了什么(Gallup 实测)",
      rf_step: "真实事件 · 2022 Dobbs", rf_h: "最高法院推翻 Roe 之后,真实民调里发生了什么", rf_tag: "真实数据 · 非模拟",
      rf_src: "% 自认 pro-choice · 来源 Gallup Values &amp; Beliefs / Pew(2021 → 2022)· 每 100 人",
      rf_note: "按下「回放」,下面这台地球会让这 <b>2,596</b> 位真实美国受访者动起来,把这次真实的立场迁移演给你看 —— 头条数字就是上面 Gallup 实测的真值。",
      ph_custom: "描述一记政策冲击…(例:最高法院推翻同性婚姻)",
      dir_up: "→ pro-choice", dir_down: "→ pro-life",
      fire: "▶ 回放:看真实发生了什么", reset: "重置", scn_prefix: "情景",
      stage_ttl: "WVS 第7轮 · 97,220 位受访者",
      ax_lo: "pro-life 0.0", ax_mid: "0.5 阈值", ax_hi: "1.0 pro-choice",
      st_idle: "待命", st_running: "运行中", st_done: "完成",
      st_round: "回合", st_simmed: "位受访者已模拟", st_elapsed: "耗时",
      feed_ttl: "模拟反应 · 示意角色扮演", feed_wait: "运行模拟 —— 这里逐条流出示意的模板化反应(非真实发言记录)。",
      pole_pc: "PRO-CHOICE", pole_pl: "PRO-LIFE", eq_line: "0.5 阈值",
      geo_cap: "位置 = 所在社会", leg_left: "pro-life", leg_right: "pro-choice",
      step_pick: "选择情景", step_run: "回放", st_simmed_s: "人已模拟",
      lead2: "每个发光的点是一位真实的美国受访者。选一个情景、运行,看人群的立场在红(pro-life)与蓝(pro-choice)之间迁移。",
      scope_note: "⚗ 仅在<b>堕胎 / Dobbs</b> 上校准验证。「pro-choice 份额」是<b>验证靶</b>(Gallup 量的就是它)。其余议题仅作示意。",
      vs_mini: "⚡ 同一道盲测,分人群预测比直接问 GPT 准 <b>3 倍</b>(误差 0.030 vs 0.087)· out-of-sample",
      sample_btn: "🔍 看一个真实 agent 的数据 + 它怎么动",
      cal_sticker: "校准:堕胎/Dobbs · 方向 ✓ · 基线 ✓ · 量级:仅区间 · MAE 0.037(= 均匀基线 0.037)",
      cal_class_lbl: "校准等级",
      abstract_strip: "做什么:在真实 WVS 上预测分党派 pro-choice 份额。怎么做:聚类→种子→冲击→聚合(pwt,95 测试)。能否信:方向 ✓、基线 ✓、差异符号转移 85%,但 MAE 与基线打平 0.037≈0.037 —— 仅限 Dobbs。",
      h1_app: "这是一台仪器,不是神谕。",
      hero_oracle_lead: "我们模拟一群真实的人,只问:一记政策冲击带来的分党派意见分化,能不能被预测?每个发光的点是一位真实的美国受访者,按左右政治倾向着色。",
      active_zone: "活动测量区",
      band_interval: "仅区间 · 量级外生(新闻显著度)",
      band_caption: "虚线是均匀基线。看它始终压在模型线上 —— 强度加权与它不分离(示意)。",
      led_eye: "验证账本",
      led_h: "它通过了什么 —— 又在哪里打平。",
      led_pass_chip: "通过",
      led_pass_body: "方向 ✓ · 基线份额对齐 Gallup ✓ · 差异化符号 out-of-sample 在 2 个独立冲击(移民 + 法院信任)上转移 · 极化差异符号 8/8 · 全折 17/20 = 85%",
      led_null_chip: "零结果",
      led_eq_l: "强度加权 MAE",
      led_eq_r: "均匀基线",
      led_null_cap: "在分党派绝对 MAE 上,强度加权并不比均匀基线更好。冲击的量级是外生的(由新闻显著度驱动)→ 我们报告一个区间,绝不报一个点。这是我们最引以为傲地如实说出的结果。",
      led_st_dir: "方向",
      led_st_dir_v: "✓ 对上",
      led_st_diff: "差异符号",
      led_st_diff_v: "✓ 转移(85%)",
      led_st_mae: "量级 MAE",
      led_st_mae_v: "✗ 与基线打平",
      scope_eye: "它生效的范围",
      scope_fence_body: "仅在堕胎 / DOBBS 上校准与验证。「pro-choice 份额」是验证靶 —— Gallup 量的正是它。Dobbs 是能找到的最干净的自然实验(一记突发冲击 + 分党派事前/事后真值)。模拟器里其余议题仅作示意。真 LLM 扮演那条路在差异化上仍 NO-GO。",
      us_hero: "美国 · {n} 名被建模的受访者",
      layout_geo: "世界", layout_val: "价值",
      sphere_cap: "每个粒子 = 一位真实 WVS Wave 7 受访者 —— 66 个社会、97,220 人。其中 2,596 名美国受访者经过校准并参与动画。",
      vd_empty: "运行一次模拟,这里会用大白话告诉你「刚才发生了什么」。",
      shock: "冲击强度", mob_dem: "民主党动员", mob_indep: "独立派动员", mob_rep: "共和党动员",
      adv_sum: "高级参数 —— 冲击强度 + 各党动员",
      th_sub: "子群", th_base: "基线", th_now: "模型", th_md: "模型Δ", th_td: "Gallup Δ", th_v: "判定",
      tip: "所有动员都在 1.0× 时,独立派(坐在 0.5 线上)比民主党跳得多 —— 和现实相反。要对上真实 Dobbs 数字,你得把民主党动员拉到远高于其他。那个不对称就是未解的难题。",
      disc: "这个画布是一台示意仪器。基线占比是真实 Gallup 数字;点击后的动态(智能体、引语、实时 Δ)是简化的演示,用来建直觉,而非后端。自定义情景套用同一套「越过阈值」机制,真正校准过的只有 Dobbs。",
      foot_cite1: "数据 —— 世界价值观调查协会,第 7 轮(2017–2022)。使用时请引用 WVS。",
      foot_cite2: "真值 —— Gallup Values & Beliefs(2022年5月);Pew Research 堕胎系列调查。",
      foot_tag: "模拟以预测 · 对现实校准 · 诚实报告差距。",
      grp_dem: "民主党", grp_indep: "独立派", grp_rep: "共和党", grp_all: "全体成人",
      v_hit: "命中", v_near: "接近", v_miss: "偏离", lang: "中",
      loading: "正在解码 97,220 位受访者",
      scn_dobbs: "推翻 Roe", scn_samesex: "同性恋接受度冲击",
      scn_immig: "移民反弹", scn_custom: "自定义",
      scn_dobbs_lbl: "SCOTUS Dobbs 草案泄露 — 推翻 Roe(2022年5月)· 驱动真实 WVS Q184(堕胎)",
      scn_samesex_lbl: "推动接受同性恋的冲击 — 驱动真实 WVS Q182(动态为示意)",
      scn_immig_lbl: "推动收紧移民的反弹 — 驱动真实 WVS Q121(动态为示意)",
      scn_custom_lbl: "自定义冲击(示意 — 用下方滑块参数)",
      tag_calibrated: "已校准", tag_illus: "示意", tag_yours: "你的",
      vd_head_up: "{scn}之后,偏向{side}的支持大约涨了 {n} 个点 —— 现在每 100 个美国人里有 {post} 个偏向{side}。",
      vd_head_flat: "{scn}之后,民意几乎没动 —— 每 100 个美国人里,大约只有 {n} 个换了所站的一侧。",
      side_choice: "pro-choice", side_life: "pro-life",
      vd_baseline: "基线", vd_model: "冲击后",
      vd_sub: "2,596 位真实美国受访者(WVS,已对 Gallup 校准)。我们数有多少人越过 0.5 阈值,分 4 个回合演化。",
      vd_explain: "每个人都坐在「强烈 pro-life」到「强烈 pro-choice」之间的某处。我们数有多少人落在中线(0.5)的{side}那一侧。一记冲击把人往一个方向推,有些人就越过了线。",
      tech_intro: "民主党、独立派、共和党,每一群都横跨从 pro-life 到 pro-choice 的整条光谱。头条数字只数中线(0.5)右侧那块人。一记冲击把所有人往一个方向推,有些人越过中线,头条数字就翻了。",
      foot2: "\u2190 返回产品总览",
      vd_real: "对比现实 —— {real}模型对上了方向和总体幅度;民主党 vs 独立派的差距,是它还没对上的部分。",
      vd_real_dobbs: "真实 Gallup/Pew 在 Dobbs 之后:总体约 +6,民主党 +13,独立派 +7。",
      vd_real_generic: "这是一个示意情景,没有校准过的真值 —— 把这些数字当成「假如」,而不是测量结果。",
      gl_hardest: "动员最猛", gl_moderate: "中等移动", gl_barely: "几乎没动",
      gl_droppedhard: "下滑最猛", gl_dropmod: "中等下滑", gl_flat: "几乎没动",
      in100: "/100",
      churchgoer: "每周做礼拜", suburban: "郊区", urban: "城市", rural: "乡村",
      retired: "退休", student: "学生", veteran: "退伍军人", parent: "两个孩子的家长",
      smallbiz: "小企业主", nurse: "护士", teacher: "教师", firstvoter: "首投选民"
    }
  };
  var lang = (function () { try { return localStorage.getItem("pwt_lang") || "zh"; } catch (e) { return "zh"; } })();
  function tr(k) { return T[lang][k] != null ? T[lang][k] : k; }
  function applyI18n() {
    document.documentElement.lang = lang;
    document.querySelectorAll("[data-i18n]").forEach(function (el) {
      var k = el.getAttribute("data-i18n");
      if (T[lang][k] != null) el.innerHTML = T[lang][k];
    });
    document.querySelectorAll("[data-i18n-ph]").forEach(function (el) {
      var k = el.getAttribute("data-i18n-ph");
      if (T[lang][k] != null) el.placeholder = T[lang][k];
    });
    document.querySelectorAll("[data-i18n-aria]").forEach(function (el) {
      var k = el.getAttribute("data-i18n-aria");
      if (T[lang][k] != null) el.setAttribute("aria-label", T[lang][k]);
    });
    var lb = document.getElementById("langBtn");
    if (lb) lb.textContent = (lang === "zh" ? "EN" : "中");
    if (typeof updateLegend === "function") updateLegend();
  }

  var reduceMotion = window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches;

  /* =================================================================
     Model — ported verbatim (do not retune; invariant #4)
     ================================================================= */
  var NBINS = 40;
  var COLORS = { dem: "#2f6fed", indep: "#e0962a", rep: "#d6453c" };
  var GALLUP = { dem: { base: 0.69, delta: 0.13 }, indep: { base: 0.44, delta: 0.07 }, rep: { base: 0.30, delta: 0.02 }, all: { base: 0.49, delta: 0.06 } };
  var WEIGHT = { dem: 0.33, indep: 0.39, rep: 0.28 };
  var GROUPS = [
    { key: "dem", center: 0.62, spread: 0.20 },
    { key: "indep", center: 0.47, spread: 0.24 },
    { key: "rep", center: 0.37, spread: 0.22 }
  ];
  function grpName(key) { return tr("grp_" + key); }
  function buildDist(center, spread, targetShare) {
    var d = new Array(NBINS), i, x, total = 0;
    for (i = 0; i < NBINS; i++) { x = (i + 0.5) / NBINS; var z = (x - center) / spread; d[i] = Math.exp(-0.5 * z * z) + 0.04; total += d[i]; }
    for (i = 0; i < NBINS; i++) d[i] /= total;
    return tiltToShare(d, targetShare);
  }
  function shareAbove(d) { var s = 0; for (var i = 0; i < NBINS; i++) { if ((i + 0.5) / NBINS > 0.5) s += d[i]; } return s; }
  function tiltToShare(d, target) {
    var out = d.slice();
    for (var iter = 0; iter < 60; iter++) {
      var cur = shareAbove(out); if (Math.abs(cur - target) < 0.002) break;
      var f = target / Math.max(cur, 1e-6); f = 1 + (f - 1) * 0.5; var total = 0, i, x;
      for (i = 0; i < NBINS; i++) { x = (i + 0.5) / NBINS; if (x > 0.5) out[i] *= f; else out[i] *= (1 - (f - 1) * (target / Math.max(1 - target, 1e-6))); if (out[i] < 0) out[i] = 0; total += out[i]; }
      for (i = 0; i < NBINS; i++) out[i] /= total;
    }
    return out;
  }
  var SHIFT_COEF = 0.035;
  function applyShock(base, shockStrength, mobilization, dir) {
    dir = dir || 1;
    var d = base.slice(), i, x, pushed = new Array(NBINS).fill(0);
    for (i = 0; i < NBINS; i++) {
      x = (i + 0.5) / NBINS;
      var rawPush = shockStrength * mobilization * SHIFT_COEF;
      var room = dir > 0 ? (1 - x) : x;
      var push = rawPush * (0.4 + 0.6 * room);
      var prox = Math.exp(-Math.pow((x - 0.5) / 0.18, 2)); push *= (1 + 0.45 * prox);
      pushed[i] = dir * push * NBINS;
    }
    var out = new Array(NBINS).fill(0);
    for (i = 0; i < NBINS; i++) {
      var target = i + pushed[i], lo = Math.floor(target), frac = target - lo;
      if (lo >= NBINS - 1) { out[NBINS - 1] += d[i]; continue; }
      if (lo <= 0) { out[0] += d[i] * (lo < 0 ? 1 : (1 - frac)); if (lo === 0) out[1] += d[i] * frac; continue; }
      out[lo] += d[i] * (1 - frac); out[lo + 1] += d[i] * frac;
    }
    return out;
  }
  var bases = {}, currents = {};
  GROUPS.forEach(function (g) { bases[g.key] = buildDist(g.center, g.spread, GALLUP[g.key].base); currents[g.key] = bases[g.key].slice(); });

  /* =================================================================
     Scenario presets — ported verbatim
     ================================================================= */
  var SCENARIOS = {
    dobbs:  { lblKey: "scn_dobbs_lbl",  chip: "scn_dobbs",  tag: "tag_calibrated", issue: "abortion",      dir: 1,  shock: 1.0, mob: { dem: 2.4, indep: 0.72, rep: 0.35 }, real: "vd_real_dobbs",   calibrated: true },
    samesex:{ lblKey: "scn_samesex_lbl",chip: "scn_samesex",tag: "tag_illus",      issue: "homosexuality", dir: 1,  shock: 0.9, mob: { dem: 1.8, indep: 1.3, rep: 0.5 },  real: "vd_real_generic", calibrated: false },
    immig:  { lblKey: "scn_immig_lbl",  chip: "scn_immig",  tag: "tag_illus",      issue: "immigration",   dir: -1, shock: 0.9, mob: { dem: 0.5, indep: 1.2, rep: 1.9 },  real: "vd_real_generic", calibrated: false },
    custom: { lblKey: "scn_custom_lbl", chip: "scn_custom", tag: "tag_yours",      issue: "abortion",      dir: 1,  shock: 1.0, mob: { dem: 1.0, indep: 1.0, rep: 1.0 },  real: "vd_real_generic", calibrated: false }
  };
  var SCN_ORDER = ["dobbs"];   // real Dobbs exhibit only — illustrative scenarios removed
  var curScn = "dobbs", curDir = 1, customLabel = "", lastRun = null;

  /* =================================================================
     Technical charts (histograms)
     ================================================================= */
  var chartsEl = document.getElementById("charts");
  var canvases = {}, shareEls = {}, deltaEls = {}, nameEls = {}, axisEls = {};
  GROUPS.forEach(function (g) {
    var card = document.createElement("div");
    card.className = "chart";
    card.innerHTML =
      '<div class="chart-head"><span class="grp ' + g.key + ' nm"></span>' +
      '<span class="share ' + g.key + '">--%</span></div>' +
      '<canvas role="img" aria-label="' + (lang === "zh" ? "立场分布直方图 — " : "Stance distribution histogram — ") + grpName(g.key) + '"></canvas>' +
      '<div class="axis"><span class="ax-lo"></span><span class="ax-mid"></span><span class="ax-hi"></span></div>' +
      '<div><span class="delta-pill delta-zero">Δ +0.00</span></div>';
    chartsEl.appendChild(card);
    canvases[g.key] = card.querySelector("canvas");
    shareEls[g.key] = card.querySelector(".share");
    deltaEls[g.key] = card.querySelector(".delta-pill");
    nameEls[g.key] = card.querySelector(".nm");
    axisEls[g.key] = card;
  });
  function refreshLabels() {
    GROUPS.forEach(function (g) {
      nameEls[g.key].textContent = grpName(g.key);
      axisEls[g.key].querySelector(".ax-lo").textContent = "← pro-life";
      axisEls[g.key].querySelector(".ax-mid").textContent = "0.5";
      axisEls[g.key].querySelector(".ax-hi").textContent = "pro-choice →";
    });
  }
  function cssVar(n) { return getComputedStyle(document.documentElement).getPropertyValue(n).trim() || COLORS.dem; }
  function drawChart(key) {
    var cv = canvases[key], dpr = window.devicePixelRatio || 1;
    var W = cv.clientWidth, H = cv.clientHeight || 130;
    cv.width = W * dpr; cv.height = H * dpr;
    var ctx = cv.getContext("2d"); ctx.setTransform(dpr, 0, 0, dpr, 0, 0); ctx.clearRect(0, 0, W, H);
    var d = new Array(NBINS), i, cnt = 0; for (i = 0; i < NBINS; i++) d[i] = 0;
    for (i = 0; i < agents.length; i++) { if (agents[i].grp !== key) continue; var bi = (agents[i].x * NBINS) | 0; if (bi < 0) bi = 0; else if (bi >= NBINS) bi = NBINS - 1; d[bi]++; cnt++; }
    if (cnt) for (i = 0; i < NBINS; i++) d[i] /= cnt;
    var maxv = 0; for (i = 0; i < NBINS; i++) maxv = Math.max(maxv, d[i]); maxv = Math.max(maxv, 1e-6);
    var bw = W / NBINS, threshX = 0.5 * W, c = cssVar("--" + key);
    for (i = 0; i < NBINS; i++) {
      var x = (i + 0.5) / NBINS, h = (d[i] / maxv) * (H - 16), bx = i * bw, by = H - h - 2;
      ctx.fillStyle = c; ctx.globalAlpha = x > 0.5 ? 0.9 : 0.2; ctx.fillRect(bx + 0.5, by, bw - 1, h);
    }
    ctx.globalAlpha = 1;
    ctx.strokeStyle = cssVar("--ink"); ctx.lineWidth = 1; ctx.setLineDash([3, 3]);
    ctx.beginPath(); ctx.moveTo(threshX, 2); ctx.lineTo(threshX, H - 2); ctx.stroke(); ctx.setLineDash([]);
  }
  function fmtPct(v) { return (v * 100).toFixed(0) + "%"; }
  function fmtDelta(v) { return (v >= 0 ? "+" : "") + v.toFixed(2); }
  function verdictMark(md, td) {
    var err = Math.abs(md - td);
    if (err <= 0.02) return '<span class="hit">' + tr("v_hit") + '</span>';
    if (err <= 0.05) return '<span class="near">' + tr("v_near") + '</span>';
    return '<span class="miss">' + tr("v_miss") + '</span>';
  }
  // ---- numbers come from the REAL US respondents (agents), not synthetic distributions ----
  function pShare(key, useX0) {
    var c = 0, n = 0; for (var i = 0; i < agents.length; i++) { var a = agents[i]; if (a.grp !== key) continue; n++; if ((useX0 ? a.x0 : a.x) > 0.5) c++; }
    return n ? c / n : 0;
  }
  function pAll(useX0) {
    var c = 0, n = agents.length; for (var i = 0; i < n; i++) if ((useX0 ? agents[i].x0 : agents[i].x) > 0.5) c++;
    return n ? c / n : 0;
  }
  function allShare() { return pAll(false); }
  function allBase() { return pAll(true); }
  function renderTable() {
    var rows = "", calibrated = SCENARIOS[curScn].calibrated;
    GROUPS.forEach(function (g) {
      var baseS = pShare(g.key, true), nowS = pShare(g.key, false), mDelta = nowS - baseS, tDelta = GALLUP[g.key].delta;
      var truthCell = calibrated ? fmtDelta(tDelta) : "—";
      var vCell = calibrated ? verdictMark(mDelta, tDelta) : "—";
      rows += "<tr><td class='grp-cell " + g.key + "'>" + grpName(g.key) + "</td><td>" + baseS.toFixed(2) +
        "</td><td>" + nowS.toFixed(2) + "</td><td>" + fmtDelta(mDelta) + "</td><td>" + truthCell + "</td><td>" + vCell + "</td></tr>";
    });
    var nowAll = pAll(false), baseAll = pAll(true), mAll = nowAll - baseAll, tAll = GALLUP.all.delta;
    var truthAll = calibrated ? fmtDelta(tAll) : "—", vAll = calibrated ? verdictMark(mAll, tAll) : "—";
    rows += "<tr class='all-row'><td class='grp-cell all'>" + tr("grp_all") + "</td><td>" +
      baseAll.toFixed(2) + "</td><td>" + nowAll.toFixed(2) + "</td><td>" + fmtDelta(mAll) + "</td><td>" + truthAll + "</td><td>" + vAll + "</td></tr>";
    document.getElementById("resultsBody").innerHTML = rows;
  }
  function updateShares() {
    GROUPS.forEach(function (g) {
      var s = pShare(g.key, false);
      shareEls[g.key].textContent = fmtPct(s);
      var delta = s - pShare(g.key, true);
      deltaEls[g.key].textContent = "Δ " + fmtDelta(delta);
      deltaEls[g.key].className = "delta-pill " + (Math.abs(delta) > 0.005 ? "delta-pos" : "delta-zero");
      drawChart(g.key);
    });
    renderTable();
  }

  /* =================================================================
     Agent population — buildAgents ported verbatim
     ================================================================= */
  var N_AGENTS = 2596;
  var agents = [], world = [];
  var agentCv = document.getElementById("agentCanvas");
  var rot = 3.3, tilt = 0.42, dragVel = 0, tiltVel = 0;
  var dragging = false, autoSpin = !reduceMotion, hoverP = null;
  function ideoToGrp(ideo) { return ideo <= 3 ? "dem" : ideo <= 5 ? "indep" : "rep"; }
  function ideoColor(ideo) {
    if (ideo === 255 || ideo == null) return [178, 188, 205];   // NA -> light slate
    var t = ideo / 9;                                           // 0 left .. 1 right
    if (t < 0.5) { var u = t / 0.5; return [Math.round(45 + u * 125), Math.round(95 + u * 83), Math.round(200 - u * 4)]; }
    var v = (t - 0.5) / 0.5; return [Math.round(170 + v * 40), Math.round(178 - v * 123), Math.round(196 - v * 148)];
  }
  // stance color: pro-life (0) red → light → pro-choice (1) blue. The variable the sim moves.
  function stanceColor(x) {
    if (x < 0.5) { var u = x / 0.5; return [(212 + (181 - 212) * u) | 0, (74 + (190 - 74) * u) | 0, (62 + (205 - 62) * u) | 0]; }
    var v = (x - 0.5) / 0.5; return [(181 + (42 - 181) * v) | 0, (190 + (110 - 190) * v) | 0, (205 + (235 - 205) * v) | 0];
  }
  function b64Bytes(b64) {
    var bin = atob(b64), n = bin.length, a = new Uint8Array(n);
    for (var i = 0; i < n; i++) a[i] = bin.charCodeAt(i);
    return a;
  }
  var layout = "geo";
  var CENTROIDS = {
    AND:[42.5,1.5],ARG:[-38.4,-63.6],ARM:[40.1,45.0],AUS:[-25.3,133.8],BGD:[23.7,90.4],BOL:[-16.3,-63.6],
    BRA:[-14.2,-51.9],CAN:[56.1,-106.3],CHL:[-35.7,-71.5],CHN:[35.9,104.2],COL:[4.6,-74.3],CYP:[35.1,33.4],
    CZE:[49.8,15.5],DEU:[51.2,10.4],ECU:[-1.8,-78.2],EGY:[26.8,30.8],ETH:[9.1,40.5],GBR:[54.0,-2.5],
    GRC:[39.1,21.8],GTM:[15.8,-90.2],HKG:[22.3,114.2],IDN:[-0.8,113.9],IND:[22.6,79.0],IRN:[32.4,53.7],
    IRQ:[33.2,43.7],JOR:[30.6,36.2],JPN:[36.2,138.3],KAZ:[48.0,66.9],KEN:[0.2,37.9],KGZ:[41.2,74.8],
    KOR:[36.5,127.8],LBN:[33.9,35.9],LBY:[26.3,17.2],MAC:[22.2,113.5],MAR:[31.8,-7.1],MDV:[3.2,73.2],
    MEX:[23.6,-102.6],MMR:[21.9,96.0],MNG:[46.9,103.8],MYS:[4.2,102.0],NGA:[9.1,8.7],NIC:[12.9,-85.2],
    NIR:[54.7,-6.7],NLD:[52.1,5.3],NZL:[-41.0,174.0],PAK:[30.4,69.3],PER:[-9.2,-75.0],PHL:[12.9,121.8],
    PRI:[18.2,-66.5],ROU:[45.9,25.0],RUS:[61.5,105.3],SGP:[1.35,103.8],SRB:[44.0,21.0],SVK:[48.7,19.7],
    THA:[15.9,101.0],TJK:[38.9,71.3],TUN:[33.9,9.5],TUR:[39.0,35.2],TWN:[23.7,121.0],UKR:[48.4,31.2],
    URY:[-32.5,-55.8],USA:[39.0,-98.0],UZB:[41.4,64.6],VEN:[6.4,-66.6],VNM:[14.1,108.3],ZWE:[-19.0,29.2]
  };
  function gauss() { return (Math.random() + Math.random() + Math.random() - 1.5) * 0.9; }
  function clamp01(v) { return v < 0 ? 0 : v > 1 ? 1 : v; }
  var TRAIT_KEYS = ["churchgoer", "suburban", "urban", "rural", "retired", "student", "veteran", "parent", "smallbiz", "nurse", "teacher", "firstvoter"];
  function calibShift(raws, base) {
    if (!raws.length) return 0;
    var a = raws.slice().sort(function (p, q) { return p - q; });
    var idx = Math.floor((1 - base) * a.length);
    idx = Math.max(0, Math.min(a.length - 1, idx));
    return a[idx] - 0.5;
  }
  function buildAgents() {
    if (world.length) {
      for (var w = 0; w < world.length; w++) { var pp = world[w]; pp.x = pp.x0; pp.tx = pp.x0; pp.pulse = 0; pp.crossed = false; pp.crossGlow = 0; }
      return;
    }
    agents = []; world = [];
    var US = (typeof window.WVS_US_IDX !== "undefined") ? window.WVS_US_IDX : -1;
    var countries = window.WVS_COUNTRIES || [];
    if (!window.WVS_WORLD_B64) return;
    var ST = window.WVS_STRIDE || 4;            // 6-byte: [abortion,homosexuality,immigration,ideo,country,age]
    var b = b64Bytes(window.WVS_WORLD_B64), n = (b.length / ST) | 0;
    var JIT = 0.09;
    function jt(v) { return clamp01(v + (Math.random() - 0.5) * JIT); }   // dequantize the 10-level WVS items
    // ---- snap respondents onto their country's REAL landmass (so clusters sit on continents, not ocean) ----
    var landByCountry = {};
    (function () {
      var land = [];
      for (var li = 0; li < BASEGRID.length; li += 3) if (BASEGRID[li + 2]) land.push(BASEGRID[li], BASEGRID[li + 1]);
      for (var cn in CENTROIDS) {
        var clat = CENTROIDS[cn][0] * Math.PI / 180, clon = CENTROIDS[cn][1] * Math.PI / 180, cl = Math.cos(clat), pool = [];
        for (var pi = 0; pi < land.length; pi += 2) {
          var dla = land[pi] - clat, dlo = land[pi + 1] - clon;
          if (dlo > Math.PI) dlo -= 2 * Math.PI; else if (dlo < -Math.PI) dlo += 2 * Math.PI;
          var dd = dla * dla + (dlo * cl) * (dlo * cl);
          if (dd < 0.075) pool.push(land[pi], land[pi + 1]);   // land within ~16° of the centroid
        }
        landByCountry[cn] = pool;
      }
    })();
    for (var j = 0; j < n; j++) {
      var id = b[j * ST + (ST >= 6 ? 3 : 1)], ci = b[j * ST + (ST >= 6 ? 4 : 2)], age = b[j * ST + (ST >= 6 ? 5 : 3)];
      var ab = jt(b[j * ST] / 255);                                    // dequantized real stances
      var ho = jt(ST >= 6 ? b[j * ST + 1] / 255 : ab), im = jt(ST >= 6 ? b[j * ST + 2] / 255 : ab);
      var isUS = ci === US;
      var grp = isUS ? ideoToGrp(id === 255 ? 5 : id) : null;
      var x = ab;                               // active issue = abortion; US calibration applied after build
      var cc = countries[ci] || "??", ctr = CENTROIDS[cc] || [0, 0];
      var pool = landByCountry[cc], glat, glon;
      if (pool && pool.length) {
        var pk = ((Math.random() * (pool.length / 2)) | 0) * 2;          // random land cell of this country
        glat = pool[pk] + gauss() * 0.022; glon = pool[pk + 1] + gauss() * 0.022;   // fill the gaps between lattice nodes
      } else {                                                            // tiny nations with no coarse land cell
        glat = (ctr[0] + gauss() * 2) * Math.PI / 180; glon = (ctr[1] + gauss() * 2) * Math.PI / 180;
      }
      var p = {
        grp: grp, isUS: isUS, ideo: id, country: cc,
        x: x, x0: x, tx: x, lon: Math.random() * Math.PI * 2,
        iss: { abortion: ab, homosexuality: ho, immigration: im },  // real WVS answer per issue
        glat: glat, glon: glon,
        pulse: 0, crossed: false, crossGlow: 0,
        id: 100000 + j, age: (age === 255 ? 0 : age),
        trait: TRAIT_KEYS[j % TRAIT_KEYS.length],
        col: ideoColor(id)
      };
      world.push(p);
      if (isUS) agents.push(p);
    }
    N_AGENTS = agents.length;
    // calibrate US ABORTION baseline to Gallup (Dem .69 / Indep .44 / Rep .30) on the dequantized
    // distribution → precise. Store the shift so re-selecting the abortion issue re-applies it.
    var aTgt = { dem: GALLUP.dem.base, indep: GALLUP.indep.base, rep: GALLUP.rep.base };
    var by = { dem: [], indep: [], rep: [] };
    agents.forEach(function (a) { by[a.grp].push(a.iss.abortion); });
    usAbortShift = { dem: calibShift(by.dem, aTgt.dem), indep: calibShift(by.indep, aTgt.indep), rep: calibShift(by.rep, aTgt.rep) };
    agents.forEach(function (a) { a.iss.abortion = clamp01(a.iss.abortion - usAbortShift[a.grp]); });
    setIssue(curIssue);                          // sets x0/x/tx from the active issue
  }
  // ---- which real WVS item drives the simulation right now ----
  var curIssue = "abortion", usAbortShift = { dem: 0, indep: 0, rep: 0 };
  function setIssue(issue) {
    curIssue = issue;
    for (var i = 0; i < world.length; i++) {
      var p = world[i], v = p.iss[issue];
      p.x = p.x0 = p.tx = v; p.pulse = 0; p.crossed = false; p.crossGlow = 0;
    }
  }
  function latOf(x) { return (x - 0.5) * Math.PI * 0.92; }
  var IDEO_RGB = (function () { var a = []; for (var i = 0; i <= 9; i++) { var c = ideoColor(i); a.push(c[0] + "," + c[1] + "," + c[2]); } a.push("158,168,188"); return a; })();
  function ideoBucket(ideo) { return ideo === 255 || ideo == null ? 10 : ideo; }
  // colour the whole population by STANCE (pro-life red ↔ pro-choice blue) — always defined, no muddy 'unknown' grey
  var STANCE_RGB = (function () { var a = []; for (var i = 0; i < 10; i++) { var c = stanceColor((i + 0.5) / 10); a.push(c[0] + "," + c[1] + "," + c[2]); } return a; })();
  function stanceBucket(x) { var b = (x * 10) | 0; return b < 0 ? 0 : b > 9 ? 9 : b; }

  /* ---- starfield (seeded, stable) ---- */
  var STARS = (function () {
    var s = [], seed = 1337;
    function rnd() { seed = (seed * 1103515245 + 12345) & 0x7fffffff; return seed / 0x7fffffff; }
    for (var i = 0; i < 180; i++) { var big = rnd() > 0.88; s.push({ x: rnd(), y: rnd(), r: big ? 1.1 + rnd() * 0.7 : 0.3 + rnd() * 0.8, a: big ? 0.55 + rnd() * 0.4 : 0.05 + rnd() * 0.26, big: big }); }
    return s;
  })();

  /* ---- continents (coarse coastline polygons, [lat,lon]) for a dotted world map ---- */
  var CONTINENTS = [
    /* North America */
    [[71,-156],[70,-141],[69,-128],[68,-110],[69,-95],[64,-95],[67,-82],[63,-78],[58,-70],[53,-79],[56,-64],[52,-56],[47,-60],[45,-65],[41,-70],[40,-74],[35,-76],[30,-81],[25,-80],[26,-83],[30,-88],[29,-95],[26,-97],[22,-98],[20,-96],[18,-94],[16,-95],[15,-92],[13,-87],[9,-84],[8,-78],[9,-81],[15,-83],[18,-88],[21,-89],[21,-97],[23,-106],[28,-112],[30,-114],[33,-118],[40,-124],[48,-125],[55,-131],[60,-140],[60,-148],[59,-152],[62,-165],[65,-167],[71,-156]],
    /* Greenland */
    [[83,-30],[80,-20],[76,-19],[70,-22],[60,-43],[64,-51],[70,-54],[76,-58],[80,-50],[83,-30]],
    /* South America */
    [[12,-72],[11,-64],[8,-60],[5,-52],[0,-50],[-5,-36],[-8,-35],[-13,-38],[-23,-41],[-30,-50],[-34,-54],[-41,-63],[-46,-67],[-50,-69],[-53,-69],[-55,-68],[-52,-74],[-45,-74],[-37,-73],[-30,-71],[-23,-70],[-18,-70],[-14,-76],[-6,-81],[-2,-80],[1,-79],[6,-77],[8,-77],[11,-72],[12,-72]],
    /* Africa */
    [[37,10],[33,11],[31,20],[31,25],[27,34],[22,37],[15,40],[11,43],[12,51],[8,48],[2,42],[-5,39],[-11,40],[-17,37],[-25,35],[-34,26],[-34,19],[-29,17],[-22,14],[-17,12],[-11,13],[-6,12],[0,9],[4,9],[5,4],[6,-2],[5,-8],[10,-13],[15,-17],[21,-17],[26,-14],[31,-9],[35,-6],[37,0],[37,10]],
    /* Europe */
    [[71,28],[68,40],[64,40],[60,30],[56,21],[54,20],[50,4],[51,2],[48,-2],[44,-2],[43,-9],[40,-9],[37,-9],[36,-6],[37,-2],[39,0],[41,3],[43,7],[44,9],[40,18],[38,16],[41,16],[45,13],[45,29],[46,31],[44,38],[47,38],[55,21],[58,12],[58,5],[62,5],[66,12],[69,20],[71,28]],
    /* Asia */
    [[77,105],[75,135],[72,140],[70,160],[66,170],[62,179],[60,170],[59,162],[62,160],[60,154],[59,142],[54,140],[52,142],[46,143],[43,132],[39,127],[35,126],[38,122],[40,121],[34,120],[31,122],[30,122],[24,118],[22,114],[21,109],[16,108],[10,106],[9,105],[13,100],[8,99],[2,103],[8,98],[16,94],[21,92],[22,89],[20,86],[16,81],[8,79],[10,80],[15,74],[20,73],[24,68],[25,66],[25,60],[27,57],[25,52],[20,58],[15,50],[12,44],[15,42],[20,39],[28,35],[30,32],[36,36],[37,40],[40,50],[37,54],[40,53],[44,51],[47,52],[46,61],[45,76],[50,80],[52,77],[54,70],[66,70],[68,73],[70,83],[73,80],[76,95],[77,105]],
    /* India peninsula fill helper */
    [[28,77],[24,70],[20,73],[15,74],[8,77],[13,80],[20,85],[22,88],[26,89],[28,80],[28,77]],
    /* Australia */
    [[-11,131],[-12,137],[-15,136],[-17,140],[-21,149],[-25,153],[-33,152],[-38,147],[-38,141],[-35,138],[-32,134],[-34,123],[-34,118],[-31,115],[-22,114],[-20,119],[-17,122],[-14,126],[-11,131]],
    /* SE Asia islands (Borneo/Sumatra/Java/New Guinea) */
    [[7,117],[1,110],[-3,110],[-6,106],[-8,114],[-3,128],[0,131],[-2,137],[-4,141],[-9,147],[-10,150],[-6,148],[-2,134],[3,128],[7,125],[7,117]],
    /* Japan */
    [[45,142],[41,140],[36,141],[34,136],[35,133],[38,138],[43,141],[45,142]],
    /* UK + Ireland */
    [[58,-5],[57,-2],[54,0],[51,1],[50,-5],[53,-5],[55,-7],[58,-7],[58,-5]],
    /* Madagascar */
    [[-12,49],[-16,50],[-22,48],[-25,45],[-22,43],[-16,44],[-12,49]],
    /* New Zealand */
    [[-35,173],[-39,177],[-42,174],[-46,168],[-44,170],[-41,173],[-37,175],[-35,173]]
  ];
  function ptInPoly(lat, lon, poly) {
    var inside = false, n = poly.length, j = n - 1;
    for (var i = 0; i < n; j = i++) {
      var yi = poly[i][0], xi = poly[i][1], yj = poly[j][0], xj = poly[j][1];
      if (((yi > lat) !== (yj > lat)) && (lon < (xj - xi) * (lat - yi) / (yj - yi) + xi)) inside = !inside;
    }
    return inside;
  }
  var BASEGRID = (function () {
    var N = 56000, ga = Math.PI * (3 - Math.sqrt(5)), pts = [], i, k;
    for (i = 0; i < N; i++) {
      var y = 1 - (i / (N - 1)) * 2, r = Math.sqrt(Math.max(0, 1 - y * y));
      var th = i * ga, x = Math.cos(th) * r, z = Math.sin(th) * r;
      var lat = Math.asin(y), lon = Math.atan2(z, x);
      var latd = lat * 180 / Math.PI, lond = lon * 180 / Math.PI, land = 0;
      for (k = 0; k < CONTINENTS.length; k++) { if (ptInPoly(latd, lond, CONTINENTS[k])) { land = 1; break; } }
      pts.push(lat, lon, land);
    }
    return pts;
  })();

  // crossing-the-threshold glow: use the --live status token (cyan), not an off-palette orange.
  var CROSS_COLOR = (function () { var c = cssVar("--live"); return c || "oklch(0.62 0.13 200)"; })();
  var INK_COLOR = (function () { var c = cssVar("--ink"); return c || "oklch(0.25 0.045 262)"; })();
  var BRAND_COLOR = (function () { var c = cssVar("--brand"); return c || "oklch(0.56 0.16 252)"; })();
  function drawAgents() {
    if (!world.length) return;
    var dpr = Math.min(window.devicePixelRatio || 1, 2);
    var W = agentCv.clientWidth, H = agentCv.clientHeight || 300;
    agentCv.width = W * dpr; agentCv.height = H * dpr;
    var ctx = agentCv.getContext("2d"); ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    ctx.clearRect(0, 0, W, H);
    var cx = W / 2, cy = H / 2, R = Math.min(W, H) * 0.47;
    var tnow = (typeof performance !== "undefined" && performance.now) ? performance.now() : 0;   // for subtle particle breathing
    var ct = Math.cos(tilt), st = Math.sin(tilt);
    var Lx = -0.42, Ly = 0.46, Lz = 0.78;   // light dir (upper-left, toward viewer)

    // soft contact shadow beneath the sphere (gives depth on white)
    var sh = ctx.createRadialGradient(cx, cy + R * 0.2, R * 0.2, cx, cy + R * 0.2, R * 1.2);
    sh.addColorStop(0, "rgba(35,60,115,0.16)");
    sh.addColorStop(0.65, "rgba(35,60,115,0.07)");
    sh.addColorStop(1, "rgba(35,60,115,0)");
    ctx.fillStyle = sh; ctx.beginPath(); ctx.arc(cx, cy, R * 1.2, 0, Math.PI * 2); ctx.fill();

    function projLL(lat, lon) {
      var rho = Math.cos(lat), y = Math.sin(lat);
      var x3 = rho * Math.cos(lon), z3 = rho * Math.sin(lon);
      var y2 = y * ct - z3 * st, z2 = y * st + z3 * ct;
      return [cx + x3 * R, cy - y2 * R, z2];
    }

    // sphere body — OCEAN, lit from upper-left (clear blue so the map reads)
    var body = ctx.createRadialGradient(cx + Lx * R * 0.5, cy - Ly * R * 0.5, R * 0.05, cx, cy, R * 1.05);
    body.addColorStop(0, "#dcecfb");
    body.addColorStop(0.42, "#bcd8f0");
    body.addColorStop(0.76, "#93bce4");
    body.addColorStop(1, "#6ea1d4");
    ctx.save();
    ctx.beginPath(); ctx.arc(cx, cy, R, 0, Math.PI * 2); ctx.clip();
    ctx.fillStyle = body; ctx.fillRect(cx - R, cy - R, R * 2, R * 2);
    // terminator falloff toward lower-right
    var term = ctx.createRadialGradient(cx - Lx * R * 0.7, cy + Ly * R * 0.7, R * 0.1, cx - Lx * R * 0.7, cy + Ly * R * 0.7, R * 1.95);
    term.addColorStop(0, "rgba(30,64,120,0.30)");
    term.addColorStop(1, "rgba(30,64,120,0)");
    ctx.fillStyle = term; ctx.fillRect(cx - R, cy - R, R * 2, R * 2);
    // specular highlight (upper-left)
    var spec = ctx.createRadialGradient(cx + Lx * R * 0.62, cy - Ly * R * 0.62, 0, cx + Lx * R * 0.62, cy - Ly * R * 0.62, R * 0.55);
    spec.addColorStop(0, "rgba(255,255,255,0.6)");
    spec.addColorStop(0.5, "rgba(255,255,255,0.14)");
    spec.addColorStop(1, "rgba(255,255,255,0)");
    ctx.fillStyle = spec; ctx.fillRect(cx - R, cy - R, R * 2, R * 2);
    ctx.restore();

    // ---- Earth: dense dotted LANDMASSES on the ocean sphere (recognizable map) ----
    if (layout === "geo") {
      var grho, gy3, gx3, gz3, gy2, gz2;
      for (var bi = 0; bi < BASEGRID.length; bi += 3) {
        var bland = BASEGRID[bi + 2];
        if (!bland) continue;                              // ocean = smooth blue body
        var bla = BASEGRID[bi], blo = BASEGRID[bi + 1] + rot;
        grho = Math.cos(bla); gy3 = Math.sin(bla);
        gx3 = grho * Math.cos(blo); gz3 = grho * Math.sin(blo);
        gy2 = gy3 * ct - gz3 * st; gz2 = gy3 * st + gz3 * ct;
        if (gz2 < 0.02) continue;                          // hide far side
        var gnl = gx3 * Lx + gy2 * Ly + gz2 * Lz; if (gnl < 0) gnl = 0;
        var gbr = 0.36 + 0.64 * gnl;                       // diffuse shading
        var gfade = gz2 < 0.12 ? gz2 / 0.12 : 1;           // soft limb
        var gsx = cx + gx3 * R, gsy = cy - gy2 * R;
        ctx.globalAlpha = (0.44 + 0.30 * gbr) * gfade;
        ctx.fillStyle = "rgb(" + (74 + gbr * 44 | 0) + "," + (92 + gbr * 44 | 0) + "," + (118 + gbr * 40 | 0) + ")"; // deeper blue-slate land
        ctx.beginPath(); ctx.arc(gsx, gsy, 1.15 + 0.7 * gfade, 0, 6.2832); ctx.fill();   // dense + small → continuous landmass texture, not a grid
      }
      ctx.globalAlpha = 1;
    }

    // graticule removed (COBE-style: the dots are the structure)
    var gi, gk, pe;

    // equator ring (the 0.5 threshold) — faint
    ctx.strokeStyle = "rgba(58,95,150,0.35)"; ctx.lineWidth = 1.5; ctx.setLineDash([3, 5]);
    ctx.beginPath();
    for (var k = 0; k <= 72; k++) { var per = projLL(0, rot + k / 72 * Math.PI * 2); if (k === 0) ctx.moveTo(per[0], per[1]); else ctx.lineTo(per[0], per[1]); }
    ctx.stroke(); ctx.setLineDash([]);

    // project + bucket — front hemisphere only.
    // geo: the rest of the world = faint monochrome slate CONTEXT. Colour is reserved for the US
    //      hero population (the only modelled / calibrated / simulated set), drawn elevated below.
    // value: everyone on the value axis, coloured by issue stance.
    var NTIER = 5;
    var geo = layout === "geo";
    var valB = [], bI;
    for (bI = 0; bI < 10 * NTIER; bI++) valB.push([]);     // value sphere → stance colour
    var geoW = []; for (bI = 0; bI < NTIER; bI++) geoW.push([]);   // geo → one slate population
    var i, p, lat, rho, y, x3, z3, y2, z2;
    for (i = 0; i < world.length; i++) {
      p = world[i];
      var lon;
      if (geo) { lat = p.glat; lon = p.glon + rot; }
      else { lat = latOf(p.x); lon = p.lon + rot; }
      rho = Math.cos(lat); y = Math.sin(lat);
      x3 = rho * Math.cos(lon); z3 = rho * Math.sin(lon);
      y2 = y * ct - z3 * st; z2 = y * st + z3 * ct;
      p.sx = cx + x3 * R; p.sy = cy - y2 * R; p.front = (z2 + 1) / 2;
      if (z2 < 0.02) continue;                 // hide back hemisphere
      if (geo && p.isUS) continue;             // US drawn as glowing hero overlay below
      var ndotl = x3 * Lx + y2 * Ly + z2 * Lz; if (ndotl < 0) ndotl = 0;
      var tier = ((0.2 + 0.8 * ndotl) * NTIER) | 0; if (tier > NTIER - 1) tier = NTIER - 1;
      if (geo) { var edge = z2 < 0.13 ? z2 / 0.13 : 1; if (edge < 1 && Math.random() > edge) continue; geoW[tier].push(p.sx, p.sy); }
      else valB[stanceBucket(p.x) * NTIER + tier].push(p.sx, p.sy);
    }
    ctx.globalCompositeOperation = "source-over";
    if (geo) {
      // muted slate context — recedes so the US hero reads as the subject, not noise
      var wA = [0.12, 0.17, 0.23, 0.31, 0.42], wSZ = [1.0, 1.2, 1.4, 1.7, 2.0];
      ctx.fillStyle = "rgb(96,116,150)";
      for (var tw = 0; tw < NTIER; tw++) {
        var gw = geoW[tw]; if (!gw.length) continue;
        ctx.globalAlpha = wA[tw]; var ws = wSZ[tw], wo = ws / 2;
        for (var qw = 0; qw < gw.length; qw += 2) ctx.fillRect(gw[qw] - wo, gw[qw + 1] - wo, ws, ws);
      }
    } else {
      var vA = [0.3, 0.45, 0.6, 0.76, 0.94], SZ = [1.3, 1.5, 1.7, 1.9, 2.1];
      for (var c = 0; c < STANCE_RGB.length; c++) {
        ctx.fillStyle = "rgb(" + STANCE_RGB[c] + ")";
        for (var tv = 0; tv < NTIER; tv++) {
          var va = valB[c * NTIER + tv]; if (!va.length) continue;
          ctx.globalAlpha = vA[tv]; var psz = SZ[tv], po = psz / 2;
          for (var qv = 0; qv < va.length; qv += 2) ctx.fillRect(va[qv] - po, va[qv + 1] - po, psz, psz);
        }
      }
    }
    var usCx = 0, usCy = 0, usN = 0;            // US screen centroid (front) → hero label anchor
    if (geo) {
      // US hero: dots elevated off the surface, coloured by ideology. Additive bloom = real glow.
      ctx.globalCompositeOperation = "lighter";
      for (var u = 0; u < agents.length; u++) {
        var ag = agents[u]; if (ag.front < 0.5 || ag.sx == null) continue;
        var nx = (ag.sx - cx) / R, ny = -(ag.sy - cy) / R, nz2 = 1 - nx * nx - ny * ny; if (nz2 <= 0) continue;
        var nl = nx * Lx + ny * Ly + Math.sqrt(nz2) * Lz; if (nl < 0) nl = 0;
        var sc = ideoColor(ag.ideo === 255 ? 5 : ag.ideo);
        var dp = (ag.front - 0.5) * 2; if (dp < 0) dp = 0; else if (dp > 1) dp = 1;   // depth-of-field: near→1, limb→0
        var ex = cx + (ag.sx - cx) * 1.028, ey = cy + (ag.sy - cy) * 1.028;
        ctx.fillStyle = "rgb(" + sc[0] + "," + sc[1] + "," + sc[2] + ")";
        ctx.globalAlpha = (0.045 + 0.075 * nl) * (0.3 + 0.7 * dp); ctx.beginPath(); ctx.arc(ex, ey, 3.3 + 2.4 * dp, 0, 6.2832); ctx.fill();  // outer bloom
        ctx.globalAlpha = (0.13 + 0.18 * nl) * (0.4 + 0.6 * dp);   ctx.beginPath(); ctx.arc(ex, ey, 1.8 + 1.3 * dp, 0, 6.2832); ctx.fill();  // mid halo
        usCx += ex; usCy += ey; usN++;
      }
      // crisp cores on top (source-over) so dots stay punchy, not washed white by the additive bloom
      ctx.globalCompositeOperation = "source-over";
      for (var u2 = 0; u2 < agents.length; u2++) {
        var ag2 = agents[u2]; if (ag2.front < 0.5 || ag2.sx == null) continue;
        var nx2 = (ag2.sx - cx) / R, ny2 = -(ag2.sy - cy) / R, nz22 = 1 - nx2 * nx2 - ny2 * ny2; if (nz22 <= 0) continue;
        var nl2 = nx2 * Lx + ny2 * Ly + Math.sqrt(nz22) * Lz; if (nl2 < 0) nl2 = 0;
        var sc2 = ideoColor(ag2.ideo === 255 ? 5 : ag2.ideo);
        var dp2 = (ag2.front - 0.5) * 2; if (dp2 < 0) dp2 = 0; else if (dp2 > 1) dp2 = 1;
        var ex2 = cx + (ag2.sx - cx) * 1.028, ey2 = cy + (ag2.sy - cy) * 1.028;
        var tw = reduceMotion ? 1 : (0.84 + 0.16 * Math.sin(tnow * 0.0022 + u2 * 1.7));   // gentle breathing, deterministic per dot
        ctx.fillStyle = "rgb(" + sc2[0] + "," + sc2[1] + "," + sc2[2] + ")";
        ctx.globalAlpha = (0.55 + 0.45 * dp2) * (0.85 + 0.15 * nl2) * tw; ctx.beginPath(); ctx.arc(ex2, ey2, 0.9 + 0.85 * dp2, 0, 6.2832); ctx.fill();
      }
    }
    // reacting US particles overlay (pulse + cross glow) — front only, colored (no white bloom)
    for (i = 0; i < agents.length; i++) {
      var a = agents[i];
      if (a.front < 0.5) continue;
      if (a.pulse > 0.01) { var sp = stanceColor(a.x); ctx.globalAlpha = 0.5 * a.pulse; ctx.strokeStyle = "rgb(" + sp[0] + "," + sp[1] + "," + sp[2] + ")"; ctx.lineWidth = 1.2 + 0.4 * a.pulse; ctx.beginPath(); ctx.arc(a.sx, a.sy, 2 + 7 * a.pulse, 0, Math.PI * 2); ctx.stroke(); }
      if (a.crossed && a.crossGlow > 0.02) {
        var cg = a.crossGlow;
        ctx.globalAlpha = 0.95 * cg; ctx.fillStyle = "#ffffff";                       // bright spark core
        ctx.beginPath(); ctx.arc(a.sx, a.sy, 1.5 + 1.6 * cg, 0, Math.PI * 2); ctx.fill();
        ctx.globalAlpha = 0.7 * cg; ctx.strokeStyle = CROSS_COLOR; ctx.lineWidth = 1.5; // expanding ring
        ctx.beginPath(); ctx.arc(a.sx, a.sy, 2.6 + 10 * (1 - cg), 0, Math.PI * 2); ctx.stroke();
      }
    }
    ctx.globalAlpha = 1;

    // US hero label — names the only modelled population so the float reads as INTENTIONAL, not a glitch
    if (geo && usN > agents.length * 0.12 && !running) {
      var lx = usCx / usN, ly = usCy / usN;
      var tipY = ly - Math.min(118, R * 0.34);
      ctx.globalAlpha = 1;
      ctx.strokeStyle = "rgba(40,60,110,0.4)"; ctx.lineWidth = 1;
      ctx.beginPath(); ctx.moveTo(lx, ly); ctx.lineTo(lx, tipY + 2); ctx.stroke();
      ctx.fillStyle = "rgba(40,60,110,0.85)"; ctx.beginPath(); ctx.arc(lx, ly, 2.2, 0, 6.2832); ctx.fill();
      var txt = tr("us_hero").replace("{n}", agents.length.toLocaleString());
      ctx.font = "600 12px ui-sans-serif,-apple-system,Segoe UI,sans-serif";
      ctx.textAlign = "center"; ctx.textBaseline = "alphabetic";
      var tw = ctx.measureText(txt).width, pad = 9, bx = lx - tw / 2 - pad, by = tipY - 21, bw = tw + pad * 2, bh = 21;
      ctx.fillStyle = "rgba(255,255,255,0.95)"; ctx.strokeStyle = "rgba(40,60,110,0.18)";
      if (ctx.roundRect) { ctx.beginPath(); ctx.roundRect(bx, by, bw, bh, 7); ctx.fill(); ctx.stroke(); }
      else { ctx.fillRect(bx, by, bw, bh); ctx.strokeRect(bx, by, bw, bh); }
      ctx.fillStyle = "rgb(28,42,76)"; ctx.fillText(txt, lx, tipY - 6);
      ctx.textAlign = "left";
    }

    // layered atmosphere: directional terminator shading + soft outer glow + crisp rims
    var termX = cx - Lx * R * 0.78, termY = cy + Ly * R * 0.78;
    var term = ctx.createRadialGradient(termX, termY, R * 0.05, termX, termY, R * 1.45);
    term.addColorStop(0, "rgba(28,52,92,0.13)");
    term.addColorStop(0.6, "rgba(28,52,92,0.045)");
    term.addColorStop(1, "rgba(28,52,92,0)");
    ctx.fillStyle = term; ctx.fillRect(cx - R, cy - R, R * 2, R * 2);
    var glow = ctx.createRadialGradient(cx, cy, R * 0.97, cx, cy, R * 1.13);
    glow.addColorStop(0, "rgba(96,148,228,0)");
    glow.addColorStop(0.6, "rgba(96,148,228,0.11)");
    glow.addColorStop(1, "rgba(96,148,228,0)");
    ctx.fillStyle = glow; ctx.beginPath(); ctx.arc(cx, cy, R * 1.13, 0, Math.PI * 2); ctx.fill();
    ctx.strokeStyle = "rgba(58,98,158,0.55)"; ctx.lineWidth = 1.0;
    ctx.beginPath(); ctx.arc(cx, cy, R, 0, Math.PI * 2); ctx.stroke();
    ctx.strokeStyle = "rgba(96,148,228,0.22)"; ctx.lineWidth = 1.3;
    ctx.beginPath(); ctx.arc(cx, cy, R * 1.08, 0, Math.PI * 2); ctx.stroke();

    // hover highlight
    if (hoverP && hoverP.sx != null && hoverP.front >= 0.5) {
      ctx.strokeStyle = INK_COLOR; ctx.lineWidth = 1.5;
      ctx.beginPath(); ctx.arc(hoverP.sx, hoverP.sy, 5, 0, Math.PI * 2); ctx.stroke();
    }
    // pinned agent highlight (recompute projection so it tracks)
    if (pinnedP) {
      var pl, plo;
      if (layout === "geo") { pl = pinnedP.glat; plo = pinnedP.glon + rot; }
      else { pl = latOf(pinnedP.x); plo = pinnedP.lon + rot; }
      var prho = Math.cos(pl), py3 = Math.sin(pl);
      var px3 = prho * Math.cos(plo), pz3 = prho * Math.sin(plo);
      var py2 = py3 * ct - pz3 * st, pz2 = py3 * st + pz3 * ct;
      if (pz2 >= 0) {
        var psx = cx + px3 * R, psy = cy - py2 * R;
        ctx.lineWidth = 2.6; ctx.strokeStyle = INK_COLOR;
        ctx.beginPath(); ctx.arc(psx, psy, 8, 0, Math.PI * 2); ctx.stroke();
        ctx.lineWidth = 1.4; ctx.strokeStyle = BRAND_COLOR;
        ctx.beginPath(); ctx.arc(psx, psy, 8, 0, Math.PI * 2); ctx.stroke();
      }
    }
  }

  var heroVisible = true;
  function spin() {
    if (heroVisible) {
      if (!dragging && (Math.abs(dragVel) > 0.0003 || Math.abs(tiltVel) > 0.0003)) {
        rot += dragVel; tilt = Math.max(-1.3, Math.min(1.3, tilt + tiltVel));
        dragVel *= 0.94; tiltVel *= 0.92;                 // momentum friction
      } else if (autoSpin && !dragging) { rot += reduceMotion ? 0 : 0.0035; dragVel = tiltVel = 0; }
      drawAgents();
    }
    setTimeout(spin, heroVisible ? 16 : 240);
  }

  /* =================================================================
     Interaction — drag (mouse + touch), hover inspect, layout toggle
     ================================================================= */
  var tipEl = null;
  function ensureTip() {
    if (tipEl) return tipEl;
    tipEl = document.createElement("div");
    tipEl.className = "globe-tip";
    document.body.appendChild(tipEl);
    return tipEl;
  }
  // stance word for the ACTIVE issue (abortion → pro-life/pro-choice, samesex → rejects/accepts, immig → stricter/open)
  function stanceWord(x) {
    var lk = ISSUE_LEG[curIssue] || ["lg_pl", "lg_pc"];
    return tr(x > 0.5 ? lk[1] : lk[0]);
  }
  // WVS surveys "societies / territories", not sovereign countries. Use neutral wording, and
  // render the PRC-correct names for the Chinese territories WVS samples separately.
  var SOC_NAME = {
    TWN: { zh: "中国台湾", en: "Taiwan, China" },
    HKG: { zh: "中国香港", en: "Hong Kong, China" },
    MAC: { zh: "中国澳门", en: "Macao, China" }
  };
  function socName(code, zh) { var m = SOC_NAME[code]; return m ? (zh ? m.zh : m.en) : code; }
  function tipHTML(best) {
    var lean = best.ideo === 255 ? (lang === "zh" ? "未知" : "n/a") : (best.ideo <= 3 ? (lang === "zh" ? "偏左" : "left") : best.ideo <= 5 ? (lang === "zh" ? "中间" : "center") : (lang === "zh" ? "偏右" : "right"));
    var sv = (lang === "zh" ? "倾向 " : "leans ") + stanceWord(best.x);
    var soc = socName(best.country, lang === "zh");
    return (lang === "zh"
      ? "真实受访者 · WVS Wave 7<br>社会 <b>" + soc + "</b>" + (best.isUS ? " · US" : "") + "<br>年龄 <b>" + (best.age || "—") + "</b> · 左右 <b>" + lean + "</b><br>立场分 <b>" + best.x.toFixed(2) + "</b> · " + sv
      : "Real respondent · WVS Wave 7<br>Society <b>" + soc + "</b>" + (best.isUS ? " · US" : "") + "<br>Age <b>" + (best.age || "—") + "</b> · ideology <b>" + lean + "</b><br>value <b>" + best.x.toFixed(2) + "</b> · " + sv);
  }
  function pickNearest(mx, my) {
    var best = null, bd = 130;
    for (var i = 0; i < world.length; i++) {
      var p = world[i]; if (p.front < 0.5 || p.sx == null) continue;
      var dx = p.sx - mx, dy = p.sy - my, d2 = dx * dx + dy * dy;
      if (d2 < bd) { bd = d2; best = p; }
    }
    return best;
  }
  /* ---- pinned agent attribute card (click to open) ---- */
  var pinnedP = null, cardEl = null;
  function ensureCard() {
    if (cardEl) return cardEl;
    cardEl = document.createElement("div"); cardEl.className = "agent-card";
    document.body.appendChild(cardEl);
    return cardEl;
  }
  function closeCard() { pinnedP = null; if (cardEl) cardEl.style.display = "none"; if (!reduceMotion) autoSpin = true; }
  function cardRow(k, v) { return '<div class="ac-row"><span class="k">' + k + '</span><span class="v">' + v + '</span></div>'; }
  function cardInner(p) {
    var zh = lang === "zh";
    var lean = p.ideo === 255 ? (zh ? "未知" : "n/a") : (p.ideo <= 3 ? (zh ? "偏左" : "left") : p.ideo <= 5 ? (zh ? "中间" : "center") : (zh ? "偏右" : "right"));
    var sideTxt = (zh ? "倾向 <b>" : "leans <b>") + stanceWord(p.x) + "</b>";
    var rows = cardRow(zh ? "社会" : "Society", socName(p.country, zh) + (p.isUS ? " · US" : ""));
    rows += cardRow(zh ? "年龄" : "Age", (p.age || "—"));
    rows += cardRow(zh ? "政治倾向" : "Ideology", lean + (p.ideo === 255 ? "" : " (" + (p.ideo + 1) + "/10)"));
    if (p.isUS) rows += cardRow(zh ? "党派" : "Party", grpName(p.grp));
    var w = (p.ideo === 255) ? 0 : Math.min(1, Math.abs(p.ideo - 4.5) / 4.5);   // ideological extremity (0-9 scale)
    if (p.isUS && p.iss) {
      var pc = function (v) { return Math.round(v * 100) + "%"; };
      rows += cardRow(zh ? "堕胎立场" : "Abortion", pc(p.iss.abortion));
      rows += cardRow(zh ? "同性恋" : "Homosexuality", pc(p.iss.homosexuality));
      rows += cardRow(zh ? "移民" : "Immigration", pc(p.iss.immigration));
      rows += cardRow(zh ? "立场硬度 w" : "Extremity w", w.toFixed(2) + (w >= 0.78 ? (zh ? " · 铁杆" : " · committed") : w <= 0.25 ? (zh ? " · 中间" : " · centrist") : ""));
    }
    rows += cardRow(zh ? "身份" : "Trait", tr(p.trait));
    var head = '<div class="ac-head"><div><div class="ac-id">#' + p.id + '</div>' +
      '<div class="ac-sub">' + (zh ? "真实受访者 · WVS Wave 7" : "Real respondent · WVS Wave 7") + '</div></div>' +
      '<button class="ac-close" aria-label="close">×</button></div>';
    var stance = '<div class="ac-stance"><div class="ac-row"><span class="k">' + (zh ? "立场分" : "Stance") + '</span><span class="v">' + p.x.toFixed(2) + '</span></div>' +
      '<div class="ac-bar"><i style="left:' + (p.x * 100) + '%"></i></div>' +
      '<div class="ac-side">' + sideTxt + '</div></div>';
    var sim = "";
    if (p.isUS && p.iss) {
      var s0 = p.iss.abortion, room = 1 - s0, s1 = Math.min(1, s0 + 0.6 * w * room);
      var crossed = s0 <= 0.5 && s1 > 0.5;
      sim = '<div class="ac-sim"><div class="ac-sim-h">' + (zh ? "Dobbs 冲击 · 这个人怎么动" : "Under Dobbs · how this agent moves") + '</div>' +
        '<div class="ac-sim-eq">s = ' + s0.toFixed(2) + ' + β·<b>w=' + w.toFixed(2) + '</b>·room → <b>' + s1.toFixed(2) + '</b>' +
        (crossed ? '<span class="ac-cross">' + (zh ? " 越过0.5线 ✓" : " crosses 0.5 ✓") + '</span>' : '') + '</div>' +
        '<div class="ac-sim-n">' + (zh ? "立场越硬(w 越大)推得越猛;随后同温层邻居再把他拉向群体共识。" : "higher extremity (w) → pushed harder; then echo-chamber neighbors pull toward the group consensus.") + '</div></div>';
    }
    return head + '<div class="ac-body">' + rows + stance + sim + '</div>';
  }
  function showCard(p, clientX, clientY) {
    var c = ensureCard();
    c.innerHTML = cardInner(p);
    c.style.display = "block";
    var cw = 250, ch = c.offsetHeight || 250;
    var left = Math.min(window.innerWidth - cw - 14, Math.max(12, clientX + 18));
    var top = Math.min(window.innerHeight - ch - 14, Math.max(70, clientY - 24));
    c.style.left = left + "px"; c.style.top = top + "px";
    c.querySelector(".ac-close").addEventListener("click", closeCard);
  }
  function selectAgentAt(clientX, clientY) {
    var r = agentCv.getBoundingClientRect();
    var p = pickNearest(clientX - r.left, clientY - r.top);
    if (!p) { closeCard(); return; }
    pinnedP = p; autoSpin = false; showCard(p, clientX, clientY);
  }
  function showSampleAgent() {
    var us = agents.filter(function (a) { return a.isUS && a.iss && a.grp === "dem"; });
    if (!us.length) us = agents.filter(function (a) { return a.isUS && a.iss; });
    if (!us.length) return;
    // pick a vivid + ACCURATE case: most committed Democrat (the group that really moved most on Dobbs)
    us.sort(function (a, b) {
      var wa = a.ideo === 255 ? 0 : Math.abs(a.ideo - 4.5), wb = b.ideo === 255 ? 0 : Math.abs(b.ideo - 4.5);
      return wb - wa;
    });
    var p = us[0];
    pinnedP = p; autoSpin = false;
    showCard(p, window.innerWidth * 0.5, window.innerHeight * 0.4);
  }
  window.pwtShowSample = showSampleAgent;
  function setupGlobeInteraction() {
    var lastX = 0, lastY = 0, downX = 0, downY = 0, moved = 0;
    if (window.IntersectionObserver) {
      new IntersectionObserver(function (es) { heroVisible = es[0].isIntersecting; }, { threshold: 0.01 }).observe(agentCv);
    }
    agentCv.addEventListener("mousedown", function (e) { dragging = true; autoSpin = false; dragVel = tiltVel = 0; lastX = downX = e.clientX; lastY = downY = e.clientY; moved = 0; agentCv.style.cursor = "grabbing"; });
    window.addEventListener("mouseup", function (e) {
      if (!dragging) return;
      dragging = false; agentCv.style.cursor = hoverP ? "pointer" : "grab";
      if (moved < 6) selectAgentAt(downX, downY);          // treated as a click
    });
    window.addEventListener("mousemove", function (e) {
      if (dragging) {
        moved += Math.abs(e.clientX - lastX) + Math.abs(e.clientY - lastY);
        dragVel = (e.clientX - lastX) * 0.006; tiltVel = (e.clientY - lastY) * 0.006;
        rot += dragVel; tilt = Math.max(-1.3, Math.min(1.3, tilt + tiltVel));
        lastX = e.clientX; lastY = e.clientY;
      }
    });
    // touch drag + tap-to-select
    agentCv.addEventListener("touchstart", function (e) {
      if (!e.touches.length) return;
      dragging = true; autoSpin = false; lastX = downX = e.touches[0].clientX; lastY = downY = e.touches[0].clientY; moved = 0;
    }, { passive: true });
    agentCv.addEventListener("touchmove", function (e) {
      if (!dragging || !e.touches.length) return;
      moved += Math.abs(e.touches[0].clientX - lastX) + Math.abs(e.touches[0].clientY - lastY);
      dragVel = (e.touches[0].clientX - lastX) * 0.006; tiltVel = (e.touches[0].clientY - lastY) * 0.006;
      rot += dragVel; tilt = Math.max(-1.3, Math.min(1.3, tilt + tiltVel));
      lastX = e.touches[0].clientX; lastY = e.touches[0].clientY;
      e.preventDefault();
    }, { passive: false });
    agentCv.addEventListener("touchend", function () { dragging = false; if (moved < 8) selectAgentAt(downX, downY); });
    // hover inspect
    agentCv.addEventListener("mousemove", function (e) {
      if (dragging || !world.length) return;
      var r = agentCv.getBoundingClientRect();
      hoverP = pickNearest(e.clientX - r.left, e.clientY - r.top);
      agentCv.style.cursor = hoverP ? "pointer" : "grab";
      var t = ensureTip();
      if (hoverP && hoverP !== pinnedP) {
        t.innerHTML = tipHTML(hoverP);
        t.style.display = "block"; t.style.left = (e.clientX + 14) + "px"; t.style.top = (e.clientY + 14) + "px";
      } else { t.style.display = "none"; }
    });
    agentCv.addEventListener("mouseleave", function () { hoverP = null; if (tipEl) tipEl.style.display = "none"; });
    agentCv.addEventListener("dblclick", function () { autoSpin = !reduceMotion; });
    var lt = document.getElementById("layToggle");
    if (lt) lt.querySelectorAll("button").forEach(function (btn) {
      btn.addEventListener("click", function () {
        layout = btn.getAttribute("data-lay");
        lt.querySelectorAll("button").forEach(function (b) { var on = b === btn; b.classList.toggle("on", on); b.setAttribute("aria-selected", on ? "true" : "false"); });
        autoSpin = !reduceMotion; updateLegend();
      });
    });
    updateLegend();
  }
  // legend reflects what colour MEANS: geo = left↔right ideology, value = stance on the active issue
  var ISSUE_LEG = { abortion: ["lg_pl", "lg_pc"], homosexuality: ["lg_reject", "lg_accept"], immigration: ["lg_strict", "lg_open"] };
  function updateLegend() {
    var L = document.getElementById("legL"), Rr = document.getElementById("legR"), bar = document.getElementById("ideoBar");
    if (!L) return;
    if (layout === "geo") {
      L.textContent = tr("lg_left"); Rr.textContent = tr("lg_right");
      if (bar) bar.style.background = "linear-gradient(90deg,rgb(" + IDEO_RGB[0] + "),rgb(" + IDEO_RGB[5] + "),rgb(" + IDEO_RGB[9] + "))";
    } else {
      var lk = ISSUE_LEG[curIssue] || ["lg_pl", "lg_pc"];
      L.textContent = tr(lk[0]); Rr.textContent = tr(lk[1]);
      if (bar) bar.style.background = "linear-gradient(90deg,rgb(" + STANCE_RGB[0] + "),rgb(" + STANCE_RGB[5] + "),rgb(" + STANCE_RGB[9] + "))";
    }
  }

  /* =================================================================
     Live feed
     ================================================================= */
  var feedBody = document.getElementById("feedBody"), feedCnt = document.getElementById("feedCnt");
  var feedLines = 0;
  function clearFeed() { feedBody.innerHTML = '<div class="feed-wait" data-i18n="feed_wait">' + tr("feed_wait") + '</div>'; feedLines = 0; feedCnt.textContent = "0"; }
  var QUOTES = {
    en: {
      dem: {
        conv:   ["After the leak I'm done staying quiet — I'm pro-choice now.", "This crossed a line. I've made up my mind.", "I used to be unsure. Not anymore — count me in.", "This is the moment I stop sitting on the fence."],
        commit: ["I was already with them, now I'm louder about it.", "Knew where I stood — this just lit a fire.", "More motivated than ever to show up.", "This confirms everything I believed."],
        unmoved:["I've felt this way for years; nothing new.", "Same view as always, honestly.", "My mind was made up long ago."]
      },
      indep: {
        conv:   ["Okay, that pushed me over. I lean the other way now.", "Hadn't decided — this tipped me.", "I'm switching sides on this one.", "That changed my mind, reluctantly."],
        commit: ["Leaning that way a bit harder now.", "Nudged me, but I'm still cautious.", "Moving, slowly, in that direction.", "I see both sides, but this moved me."],
        unmoved:["Still on the fence, to be honest.", "I need to hear more before I budge.", "Not enough to move me yet.", "I'll wait and see."]
      },
      rep: {
        conv:   ["Surprised myself — I actually shifted on this.", "Hard to admit, but this moved me.", "I crossed over. Didn't expect to."],
        commit: ["Held my ground, maybe firmer now.", "Doesn't change much for me.", "Still where I was, give or take."],
        unmoved:["No change here. My values are my values.", "This doesn't move me at all.", "Same position as before."]
      }
    },
    zh: {
      dem: {
        conv:   ["泄露之后我不想再沉默了 —— 我现在支持 pro-choice。", "这越线了,我已经想清楚了。", "我以前还犹豫,现在不了 —— 算我一个。", "这就是我不再骑墙的那一刻。"],
        commit: ["本来就站这边,现在更敢说了。", "立场没变,但这把火点起来了。", "比以往任何时候都更想站出来。", "这印证了我一直相信的。"],
        unmoved:["这观点我已经持有很多年了。", "说实话,跟以前一样。", "我老早就想明白了。"]
      },
      indep: {
        conv:   ["好吧,这把我推过去了,我现在偏另一边。", "本来没定,这一下就倾斜了。", "这件事上我换边了。", "有点不情愿,但它改变了我。"],
        commit: ["往那边又靠了一点。", "推了我一下,但我还是谨慎。", "在慢慢往那个方向挪。", "两边我都看得到,但这确实推了我。"],
        unmoved:["说实话还在骑墙。", "我得再多听听才会动。", "还不足以让我移动。", "我先观望。"]
      },
      rep: {
        conv:   ["我自己都意外 —— 这事上我真的动了。", "不好承认,但它确实推了我。", "我越过去了,没想到。"],
        commit: ["守住了立场,也许更坚定了。", "对我来说没太大变化。", "基本还在原地。"],
        unmoved:["这边没变,我的价值观就是我的价值观。", "这一点都打动不了我。", "立场和之前一样。"]
      }
    }
  };
  function pick(arr) { return arr[Math.floor(Math.random() * arr.length)]; }
  function quoteFor(grp, cat) { var q = QUOTES[lang][grp]; return pick(q[cat] || q.unmoved); }
  function nowStamp(t) { return "t+" + t.toFixed(1) + "s"; }
  function pushFeed(agent, dx, t) {
    var mag = Math.abs(dx), cat = mag < 0.02 ? "unmoved" : "commit";
    if (agent.crossed) cat = "conv";
    var quote = quoteFor(agent.grp, cat);
    var grpAbbr = agent.grp === "dem" ? "Dem" : agent.grp === "indep" ? "Indep" : "Rep";
    var deltaTxt = (dx >= 0 ? "+" : "") + dx.toFixed(2);
    var dcls = dx >= 0 ? "up" : "dn";
    var arrowCls = agent.crossed ? "conv" : dcls;
    var arrow = agent.crossed ? "⇒ CROSSED" : "→";
    var traitTxt = tr(agent.trait);
    var line = '<div class="ln">' +
      '<span class="t">' + nowStamp(t) + '</span> ' +
      '<span class="id">#' + agent.id + '</span> ' +
      '<span class="' + agent.grp + '">' + grpAbbr + '</span> · ' + agent.age + ' · ' + traitTxt + ' ' +
      '<span class="' + arrowCls + '">' + arrow + ' ' + deltaTxt + '</span> ' +
      '<span class="q">' + (lang === "zh" ? "「" : "“") + quote + (lang === "zh" ? "」" : "”") + '</span>' +
      '</div>';
    feedBody.insertAdjacentHTML("beforeend", line);
    feedLines++;
    feedCnt.textContent = feedLines;
    feedBody.scrollTop = feedBody.scrollHeight;
  }

  /* =================================================================
     Status strip
     ================================================================= */
  var gdot = document.getElementById("gdot"), stState = document.getElementById("stState"),
      stRound = document.getElementById("stRound"), stAgents = document.getElementById("stAgents"),
      stElapsed = document.getElementById("stElapsed");
  function fmtClock(sec) { var m = Math.floor(sec / 60), s = Math.floor(sec % 60); return m + ":" + (s < 10 ? "0" : "") + s; }

  /* =================================================================
     Verdict
     ================================================================= */
  function inHundred(share) { return Math.round(share * 100); }
  function glossFor(delta, dir) {
    var a = Math.abs(delta);
    if (dir > 0) { if (a >= 0.10) return tr("gl_hardest"); if (a >= 0.04) return tr("gl_moderate"); return tr("gl_barely"); }
    else { if (a >= 0.10) return tr("gl_droppedhard"); if (a >= 0.04) return tr("gl_dropmod"); return tr("gl_flat"); }
  }
  function renderVerdict() {
    var vEl = document.getElementById("verdict");
    if (!lastRun) { vEl.className = "verdict empty"; vEl.innerHTML = '<span data-i18n="vd_empty">' + tr("vd_empty") + '</span>'; return; }
    var dir = lastRun.dir;
    var side = tr(dir > 0 ? "side_choice" : "side_life");
    var allNow = lastRun.allNow, allBaseV = lastRun.allBase;
    var nAll = Math.abs(inHundred(allNow) - inHundred(allBaseV));
    var scnName = tr(SCENARIOS[curScn].chip);
    if (curScn === "custom" && customLabel) scnName = customLabel;
    var head, postPct = inHundred(allNow);
    if (nAll >= 2) head = tr("vd_head_up").replace(/\{scn\}/g, scnName).replace(/\{side\}/g, side).replace(/\{n\}/g, nAll).replace(/\{post\}/g, postPct);
    else head = tr("vd_head_flat").replace(/\{scn\}/g, scnName).replace(/\{n\}/g, nAll);
    var groupsHtml = "";
    GROUPS.forEach(function (g) {
      var bv = (lastRun.base && lastRun.base[g.key] != null) ? lastRun.base[g.key] : pShare(g.key, true);
      var baseN = inHundred(bv), nowN = inHundred(lastRun.now[g.key]);
      var d = lastRun.now[g.key] - bv;
      var gloss = glossFor(d, dir);
      var dpill = (d >= 0 ? "+" : "") + Math.round(d * 100);
      groupsHtml += '<div class="vd-g"><div class="gn ' + g.key + '">' + grpName(g.key) + '</div>' +
        '<div class="nl"><span class="b1">' + tr("vd_baseline") + '</span><span class="b2">' + tr("vd_model") + '</span></div>' +
        '<div class="nums"><span title="' + tr("vd_baseline") + '">' + baseN + '</span><span class="arr" aria-hidden="true">→</span><span title="' + tr("vd_model") + '">' + nowN + '</span><span class="u">' + tr("in100") + '</span></div>' +
        '<div class="vd-delta ' + g.key + '">' + dpill + '</div>' +
        '<div class="gloss">' + gloss + '</div></div>';
    });
    var explain = tr("vd_explain").replace(/\{side\}/g, side);
    var realText = SCENARIOS[curScn].calibrated ? tr("vd_real_dobbs") : tr("vd_real_generic");
    var realBlock = SCENARIOS[curScn].calibrated
      ? '<div class="vd-real">' + tr("vd_real").replace("{real}", realText + " ") + '</div>'
      : '<div class="vd-real">' + realText + '</div>';
    vEl.className = "verdict filled";
    vEl.innerHTML = '<div class="vd-head">' + head + '</div>' +
      '<p class="vd-sub">' + tr("vd_sub") + '</p>' +
      '<div class="vd-groups">' + groupsHtml + '</div>' +
      '<div class="vd-explain">' + explain + '</div>' +
      realBlock;
    if (!reduceMotion) { vEl.classList.remove("reveal-in"); void vEl.offsetWidth; vEl.classList.add("reveal-in"); }
  }

  /* =================================================================
     Controls + scenarios
     ================================================================= */
  var shockEl = document.getElementById("shock");
  var mobDemEl = document.getElementById("mobDem"), mobIndepEl = document.getElementById("mobIndep"), mobRepEl = document.getElementById("mobRep");
  function syncLabels() {
    document.getElementById("shockVal").textContent = (+shockEl.value).toFixed(2);
    document.getElementById("mobDemVal").textContent = (+mobDemEl.value).toFixed(2);
    document.getElementById("mobIndepVal").textContent = (+mobIndepEl.value).toFixed(2);
    document.getElementById("mobRepVal").textContent = (+mobRepEl.value).toFixed(2);
  }
  function mobFor(key) { return key === "dem" ? +mobDemEl.value : key === "indep" ? +mobIndepEl.value : +mobRepEl.value; }
  var scnChipsEl = document.getElementById("scnChips");
  function renderChips() {
    scnChipsEl.innerHTML = "";
    SCN_ORDER.forEach(function (key) {
      var s = SCENARIOS[key];
      var btn = document.createElement("button");
      btn.className = "scn-chip" + (key === curScn ? " active" : "");
      btn.setAttribute("aria-pressed", key === curScn ? "true" : "false");
      btn.innerHTML = '<span>' + tr(s.chip) + '</span><span class="tag tag-' + s.tag.replace("tag_", "") + '">' + tr(s.tag) + '</span>';
      btn.addEventListener("click", function () { selectScenario(key); });
      scnChipsEl.appendChild(btn);
    });
  }
  function applyScenarioToControls(key) {
    var s = SCENARIOS[key];
    shockEl.value = s.shock; mobDemEl.value = s.mob.dem; mobIndepEl.value = s.mob.indep; mobRepEl.value = s.mob.rep;
    curDir = s.dir; syncDirToggle(); syncLabels();
  }
  function scnLabelText() {
    if (curScn === "custom" && customLabel) return customLabel + " — " + (lang === "zh" ? "(示意)" : "(illustrative)");
    return tr(SCENARIOS[curScn].lblKey);
  }
  function updateScnLabel() { document.getElementById("scnLabel").innerHTML = scnLabelText(); }
  var scnCustomEl = document.getElementById("scnCustom");
  function syncCustomVis() { if (scnCustomEl) scnCustomEl.classList.toggle("show", curScn === "custom"); }
  function selectScenario(key) {
    curScn = key;
    var iss = (SCENARIOS[key] && SCENARIOS[key].issue) || "abortion";
    if (iss !== curIssue) { setIssue(iss); reset(); updateLegend(); }
    if (key !== "custom") { applyScenarioToControls(key); }
    else { curDir = SCENARIOS.custom.dir; syncDirToggle(); var sc = document.getElementById("scnText"); if (sc) setTimeout(function () { sc.focus(); }, 30); }
    renderChips(); updateScnLabel(); syncCustomVis();
  }
  var dirToggle = document.getElementById("dirToggle");
  function syncDirToggle() {
    dirToggle.querySelectorAll("button").forEach(function (b) {
      var on = (b.getAttribute("data-dir") === "up" && curDir > 0) || (b.getAttribute("data-dir") === "down" && curDir < 0);
      b.classList.toggle("on", on);
      b.setAttribute("aria-pressed", on ? "true" : "false");
    });
  }
  dirToggle.querySelectorAll("button").forEach(function (b) {
    b.addEventListener("click", function () {
      curDir = b.getAttribute("data-dir") === "up" ? 1 : -1;
      if (curScn !== "custom" && curDir !== SCENARIOS[curScn].dir) { curScn = "custom"; renderChips(); updateScnLabel(); syncCustomVis(); }
      syncDirToggle();
    });
  });
  var scnTextEl = document.getElementById("scnText");
  scnTextEl.addEventListener("input", function () {
    customLabel = scnTextEl.value.trim();
    if (customLabel) { curScn = "custom"; renderChips(); }
    updateScnLabel();
  });

  /* =================================================================
     Simulation playout
     ================================================================= */
  var running = false, N_ROUNDS = 4;
  function reset() {
    if (running) return;
    GROUPS.forEach(function (g) { currents[g.key] = bases[g.key].slice(); });
    buildAgents();
    agents.forEach(function (a) { a.reacted = false; a.crossed = false; a.pulse = 0; a.crossGlow = 0; });
    updateShares(); drawAgents(); clearFeed();
    gdot.className = "gdot idle"; stState.textContent = tr("st_idle");
    stRound.textContent = "0/" + N_ROUNDS; stAgents.textContent = "0"; stElapsed.textContent = "0:00";
    lastRun = null; renderVerdict();
    document.body.classList.remove("is-running");
  }
  function fire() {
    if (running) return;
    running = true;
    document.body.classList.add("is-running");
    document.getElementById("fire").disabled = true;
    var dir = curDir, shock = +shockEl.value;
    var targets = {}, fromDist = {};
    GROUPS.forEach(function (g) { fromDist[g.key] = currents[g.key].slice(); targets[g.key] = applyShock(bases[g.key], shock, mobFor(g.key), dir); });
    buildAgents();
    agents.forEach(function (a) {
      var room = dir > 0 ? (1 - a.x0) : a.x0;
      var prox = Math.exp(-Math.pow((a.x0 - 0.5) / 0.18, 2));
      var amt = shock * mobFor(a.grp) * SHIFT_COEF * (0.4 + 0.6 * room) * (1 + 0.45 * prox);
      amt *= (0.7 + 0.6 * Math.random());
      a.tx = clamp01(a.x0 + dir * amt);
      a.dx = a.tx - a.x0;
      a.reacted = false; a.crossed = false; a.pulse = 0; a.crossGlow = 0;
      a.willCross = (a.x0 <= 0.5 && a.tx > 0.5) || (a.x0 > 0.5 && a.tx <= 0.5);
    });
    var order = agents.slice();
    for (var i = order.length - 1; i > 0; i--) { var j = Math.floor(Math.random() * (i + 1)); var tmp = order[i]; order[i] = order[j]; order[j] = tmp; }
    clearFeed(); feedBody.innerHTML = "";
    gdot.className = "gdot"; stState.textContent = tr("st_running"); stRound.textContent = "1/" + N_ROUNDS;
    var t0 = performance.now();
    var totalDur = reduceMotion ? 700 : 3600;
    var feedTarget = 14 + Math.floor(Math.random() * 5);
    var speakers = order.slice().sort(function (a, b) {
      var sa = (a.willCross ? 2 : 0) + Math.abs(a.dx);
      var sb = (b.willCross ? 2 : 0) + Math.abs(b.dx);
      return sb - sa;
    }).slice(0, Math.min(feedTarget, order.length));
    for (var k = speakers.length - 1; k > 0; k--) { var m = Math.floor(Math.random() * (k + 1)); var t2 = speakers[k]; speakers[k] = speakers[m]; speakers[m] = t2; }
    var nextSpeaker = 0, lastFeedAt = 0, feedInterval = totalDur / (speakers.length + 1);
    function frame() {
      var elapsed = performance.now() - t0;
      var p = Math.min(elapsed / totalDur, 1);
      var ease = 1 - Math.pow(1 - p, 3);
      var round = Math.min(N_ROUNDS, Math.floor(p * N_ROUNDS) + 1);
      var reactedCount = 0;
      // SOCIAL CONTAGION (visible agent-to-agent influence): each frame, agents drift toward their
      // own party's running mean stance (homophily). Fades to 0 at the end so the replay still lands
      // on the real Gallup target. This is what makes the crowd visibly "talk to each other".
      var psum = { dem: 0, indep: 0, rep: 0 }, pcnt = { dem: 0, indep: 0, rep: 0 };
      for (var si = 0; si < order.length; si++) { var sa = order[si]; if (sa.grp) { psum[sa.grp] += sa.x; pcnt[sa.grp]++; } }
      var pmean = { dem: pcnt.dem ? psum.dem / pcnt.dem : 0.5, indep: pcnt.indep ? psum.indep / pcnt.indep : 0.5, rep: pcnt.rep ? psum.rep / pcnt.rep : 0.5 };
      var SOC = reduceMotion ? 0 : 0.22;
      order.forEach(function (a, idx) {
        var startFrac = (idx / order.length) * 0.7;
        var local = (p - startFrac) / (1 - startFrac);
        local = local < 0 ? 0 : local > 1 ? 1 : local;
        var le = 1 - Math.pow(1 - local, 3);
        a.x = a.x0 + a.dx * le;
        if (a.grp && le > 0.02) a.x = clamp01(a.x + SOC * (pmean[a.grp] - a.x) * (1 - le));   // homophily contagion, fades out
        if (le > 0.02) { a.reacted = true; reactedCount++; }
        if (le > 0.02 && le < 0.5) a.pulse = Math.max(a.pulse, 1 - le * 2); else a.pulse *= 0.88;
        if (!a.crossed && a.willCross) {
          var crossedNow = (a.x0 <= 0.5 && a.x > 0.5) || (a.x0 > 0.5 && a.x <= 0.5);
          if (crossedNow) { a.crossed = true; a.crossGlow = 1; }
        }
        if (a.crossGlow > 0) a.crossGlow *= 0.94;
      });
      drawAgents();
      GROUPS.forEach(function (g) {
        var a = fromDist[g.key], b = targets[g.key], out = new Array(NBINS);
        for (var ii = 0; ii < NBINS; ii++) out[ii] = a[ii] + (b[ii] - a[ii]) * ease;
        currents[g.key] = out;
      });
      updateShares();
      stRound.textContent = round + "/" + N_ROUNDS;
      stAgents.textContent = reactedCount.toLocaleString();
      stElapsed.textContent = fmtClock(elapsed / 1000);
      if (nextSpeaker < speakers.length && elapsed - lastFeedAt >= feedInterval) {
        var sp = speakers[nextSpeaker++]; lastFeedAt = elapsed; pushFeed(sp, sp.dx, elapsed / 1000);
      }
      if (p < 1) setTimeout(frame, 16); else finish(elapsed);
    }
    function finish(elapsed) {
      agents.forEach(function (a) { a.x = a.tx; a.pulse = 0; a.crossGlow = 0; });
      GROUPS.forEach(function (g) { currents[g.key] = targets[g.key].slice(); });
      drawAgents(); updateShares();
      while (nextSpeaker < speakers.length) { var sp = speakers[nextSpeaker++]; pushFeed(sp, sp.dx, elapsed / 1000); }
      stAgents.textContent = N_AGENTS.toLocaleString();
      stRound.textContent = N_ROUNDS + "/" + N_ROUNDS;
      gdot.className = "gdot done"; stState.textContent = tr("st_done");
      // REPLAY-REAL: the headline numbers are the actual Gallup/Pew Dobbs measurements (not the toy sim),
      // so the verdict reports what really happened. The particle motion is an illustration of that real shift.
      lastRun = { dir: dir, now: {}, base: {}, allNow: GALLUP.all.base + GALLUP.all.delta, allBase: GALLUP.all.base };
      GROUPS.forEach(function (g) {
        var t = GALLUP[g.key];
        lastRun.base[g.key] = t ? t.base : pShare(g.key, true);
        lastRun.now[g.key] = t ? t.base + t.delta : pShare(g.key, false);
      });
      renderVerdict();
      running = false;
      document.getElementById("fire").disabled = false;
      document.body.classList.remove("is-running");
    }
    setTimeout(frame, 0);
  }

  /* =================================================================
     Wiring
     ================================================================= */
  document.getElementById("fire").addEventListener("click", fire);
  document.getElementById("reset").addEventListener("click", reset);
  var _sb = document.getElementById("sampleBtn");
  if (_sb) _sb.addEventListener("click", showSampleAgent);
  [shockEl, mobDemEl, mobIndepEl, mobRepEl].forEach(function (el) {
    el.addEventListener("input", function () {
      syncLabels();
      if (curScn !== "custom") { curScn = "custom"; renderChips(); updateScnLabel(); syncCustomVis(); }
    });
  });
  document.getElementById("langBtn").addEventListener("click", function () {
    lang = (lang === "zh" ? "en" : "zh");
    try { localStorage.setItem("pwt_lang", lang); } catch (e) {}
    applyI18n(); refreshLabels(); updateShares(); renderChips(); updateScnLabel(); renderVerdict(); syncCustomVis();
    if (pinnedP && cardEl) { cardEl.innerHTML = cardInner(pinnedP); cardEl.querySelector(".ac-close").addEventListener("click", closeCard); }
    if (!running) stState.textContent = lastRun ? tr("st_done") : tr("st_idle");
    feedCnt.textContent = feedLines;
  });

  function init() {
    applyI18n(); refreshLabels(); renderChips();
    applyScenarioToControls("dobbs"); updateScnLabel(); syncCustomVis();
    setupGlobeInteraction();
    clearFeed();
    stRound.textContent = "0/" + N_ROUNDS;
    renderVerdict();
    // defer heavy decode so the loading overlay can paint first.
    // use setTimeout (fires regardless of paint/visibility) and draw once
    // directly so the first frame exists even when rAF is throttled.
    setTimeout(function () {
      buildAgents();
      updateShares();
      drawAgents();      // guaranteed first paint
      spin();            // ongoing animation (rAF)
      var ov = document.getElementById("loadOverlay");
      if (ov) { ov.setAttribute("aria-busy", "false"); ov.classList.add("hide"); setTimeout(function () { ov.style.display = "none"; }, 600); }
    }, 40);
  }
  window.addEventListener("resize", function () { GROUPS.forEach(function (g) { drawChart(g.key); }); drawAgents(); });
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", init);
  else init();
})();
