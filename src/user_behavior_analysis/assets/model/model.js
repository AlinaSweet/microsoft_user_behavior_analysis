"use strict";

const get = id => document.getElementById(id);
const pct = value => value == null ? "—" : (100 * value).toFixed(2) + "%";
const fmt = value => value == null ? "—" : Number(value).toLocaleString("zh-CN", {maximumFractionDigits: 6});
const palette = ["#a44228","#255e96","#008114","#7351a8","#926219","#007481","#596277"];
const metricNames = {roc_auc:"AUC",average_precision:"AP",accuracy:"准确率",precision:"精确率",recall:"召回率",f1:"F1",log_loss:"Log Loss"};
const dinLabels = {"User ratios":"用户比例","Pair ratios":"用户商品对比例","Item and category ratios":"商品与类目比例","Candidate item and category":"候选商品与类目","Historical sequence":"历史序列"};
const state = {cache: new Map(), frame: null, current: null, revision: 0};
const element = (name, value) => {
  const node = document.createElement(name);
  if (value != null) node.textContent = value;
  return node;
};
function options(id, entries) {
  const order=Object.keys(entries);
  if (order.includes("all")) order.unshift(order.splice(order.indexOf("all"),1)[0]);
  get(id).replaceChildren(...order.map(name => {
    const label=entries[name];
    const option = element("option",label);
    option.value = name;
    return option;
  }));
}
function table(id, names, rows, action) {
  const head = element("thead"), title = element("tr"), body = element("tbody");
  for (const name of names) title.append(element("th",name));
  head.append(title);
  for (const [index,row] of rows.entries()) {
    const line = element("tr");
    for (const [column,value] of row.entries()) {
      const cell = element("td",value ?? "—");
      if (column === 0 && action?.[index]) {
        const button = element("button",value);
        button.type = "button";
        button.onclick = action[index];
        cell.replaceChildren(button);
      }
      line.append(cell);
    }
    body.append(line);
  }
  const area = element("div"), result = element("table");
  area.className = "table-scroll";
  result.append(head,body);
  area.append(result);
  get(id).replaceChildren(area);
}
function draw(id, series, {labels, max, min, marker, scatter = false, rows} = {}) {
  const container = get(id), canvas = element("canvas");
  const legal = series.flatMap(line => line.data.filter(([x,y]) => x != null && y != null));
  if (legal.length === 0) {
    container.replaceChildren(element("p","当前范围的样本不足。"));
    return;
  }
  const wrapper = element("div");
  wrapper.className = "canvas-wrap";
  canvas.setAttribute("role","img");
  const heading=container.closest("article")?.querySelector("h3")?.textContent || "图表";
  canvas.setAttribute("aria-label",heading+" "+series.map(s => s.label).join("、"));
  wrapper.append(canvas);
  const legend = element("div");
  legend.className = "chart-legend";
  for (const [i,line] of series.entries()) {
    if (rows || !line.label) continue;
    const key = element("span"), swatch = element("i");
    swatch.style.setProperty("--series",line.color || palette[i % palette.length]);
    key.append(swatch,document.createTextNode(line.label));
    legend.append(key);
  }
  container.replaceChildren(wrapper,legend);
  const width = wrapper.clientWidth, height = canvas.clientHeight, d = Math.min(window.devicePixelRatio || 1, 2);
  if (!width || !height) return;
  canvas.width = width * d;
  canvas.height = height * d;
  const ctx = canvas.getContext("2d");
  ctx.scale(d,d);
  const left = rows ? Math.min(width * .48, 210) : 54, right = width-15, top = 17, bottom = height-36;
  const bounds = axis => {
    const values = legal.map(point => point[axis]);
    const low = min?.[axis] ?? Math.min(0,...values), high = max?.[axis] ?? Math.max(...values, low + 1e-8);
    return [low, high > low ? high : low + 1];
  };
  const [xmin,xmax]=bounds(0), [ymin,ymax]=bounds(1);
  const xx = x => left + (x-xmin)/(xmax-xmin)*(right-left);
  const yy = y => bottom - (y-ymin)/(ymax-ymin)*(bottom-top);
  ctx.font = '12px system-ui';
  ctx.fillStyle = "#47586d";
  for (let tick=0; tick<=4; tick++) {
    const value = ymin+(ymax-ymin)*tick/4, y = yy(value);
    ctx.strokeStyle = "#d9e2ec";
    ctx.beginPath();
    ctx.moveTo(left,y);
    ctx.lineTo(right,y);
    ctx.stroke();
    if (!rows) ctx.fillText(fmt(value), 2, y+4, left-5);
    const x = xmin+(xmax-xmin)*tick/4;
    ctx.textAlign = "center";
    ctx.fillText(fmt(x),xx(x),bottom+17,58);
    ctx.textAlign = "left";
  }
  if (labels) {
    ctx.textAlign = "center";
    ctx.fillText(labels,width/2,height-2);
    ctx.textAlign = "left";
  }
  if (rows) rows.forEach((name,index) => ctx.fillText(name,2, yy(rows.length-index)+4,left-7));
  if (marker != null && marker >= xmin && marker <= xmax) {
    ctx.strokeStyle = "#506073";
    ctx.setLineDash([4,4]);
    ctx.beginPath();
    ctx.moveTo(xx(marker),top);
    ctx.lineTo(xx(marker),bottom);
    ctx.stroke();
    ctx.setLineDash([]);
  }
  for (const [i,line] of series.entries()) {
    ctx.strokeStyle = ctx.fillStyle = line.color || palette[i % palette.length];
    ctx.lineWidth = 2;
    ctx.beginPath();
    let connected = false;
    dataLoop: for (const [x,y,weight] of line.data) {
      if (x == null || y == null) {
        connected = false;
        continue dataLoop;
      }
      if (scatter) {
        if (weight != null) ctx.fillStyle = weight >= .55 ? "#ba532f" : "#2a6e9e";
        ctx.globalAlpha = .65;
        ctx.beginPath();
        ctx.arc(xx(x),yy(y),2.4,0,Math.PI*2);
        ctx.fill();
        ctx.globalAlpha = 1;
      } else if (!connected) {
        ctx.moveTo(xx(x),yy(y));
        connected = true;
      } else ctx.lineTo(xx(x),yy(y));
    }
    if (!scatter) ctx.stroke();
  }
}
function bars(id, rows, signed = true) {
  const block=element("div");
  block.className=signed ? "numeric-bars signed" : "numeric-bars";
  const maximum=Math.max(...rows.map(row=>Math.abs(row[1])),1e-6);
  for (const [label,value] of rows) {
    const row=element("div"), track=element("span"), fill=element("i");
    track.className="bar-track";
    fill.className=value < 0 ? "negative" : "positive";
    fill.style.setProperty("--size",(100*Math.abs(value)/maximum)+"%");
    track.append(fill);
    row.append(element("span",label),track,element("strong",fmt(value)));
    block.append(row);
  }
  get(id).replaceChildren(block);
}
function visibleModels(models, selected) {
  return get("compare").checked ? [selected,...Object.keys(models).filter(key => key !== selected)] : [selected];
}
function renderCharts(data, model, period, modelLabels) {
  const active = data[model][period];
  const modelSeries = (key, caption) => visibleModels(data,model).map(name => ({
    label:modelLabels[name]+" · "+fmt(data[name][period][caption]),data:data[name][period][key]
  }));
  draw("roc",modelSeries("roc","roc_auc"),{labels:"假阳性率",max:[1,1]});
  draw("pr",modelSeries("pr","average_precision"),{labels:"召回率",max:[1,undefined]});
  draw("sensitivity",["精确率","召回率","F1"].map((label,i) => ({
    label,data:active.sensitivity.map(row => [row[0],row[i+1]])
  })),{labels:"分类阈值",max:[1,1],marker:active.threshold});
  const limit = Math.max(...active.calibration.flatMap(row => row.slice(0,2)),.01);
  draw("calibration",[
    {label:"完全校准",data:[[0,0],[limit,limit]],color:"#8392a0"},
    {label:"当前模型",data:active.calibration.map(row => row.slice(0,2))}
  ],{labels:"分箱平均预测概率",max:[limit,limit]});
  const days = state.frame.dates;
  draw("daily",["roc_auc","recall"].map(key => ({
    label:metricNames[key],
    data:days.map((day,i) => [i+1,data[model][day][key]])
  })),{labels:"观察日序号 · "+days[0]+" 至 "+days.at(-1),min:[1,0],max:[days.length,1],
      marker:days.includes(period) ? days.indexOf(period)+1 : null});
  draw("top",["Precision@K","Recall@K","MAP@K"].flatMap((label,metric) =>
    visibleModels(data,model).map((name,i) => ({
      label:i===0 ? label : label+" · "+modelLabels[name],
      color:palette[(metric+i*3)%palette.length],
      data:data[name][period].top_k.map(row => [row[0],row[metric+1]])
    }))),{labels:"每位用户的推荐数上限 K",min:[5,0],max:[50,undefined]});
  const [, , , , users, relevant] = active.top_k[0];
  get("top-note").textContent = "Precision 平均于 "+fmt(users)+" 位候选用户。Recall 与 MAP 平均于其中 "+fmt(relevant)+" 位有正例的用户。";
}
function render() {
  if (!state.current) return;
  const {data,period,model,cohort,category} = state.current;
  const current = data[model][period], manifest=state.frame;
  const items = Object.entries(metricNames).map(([key, label]) => {
    const card=element("a");
    card.href="#"+({roc_auc:"roc",average_precision:"pr",accuracy:"confusion",log_loss:"calibration"}[key]||"sensitivity");
    card.append(element("span",label),element("strong",fmt(current[key])));
    return card;
  });
  const limit=element("a");
  limit.href="#sensitivity";
  limit.append(element("span","冻结阈值"),element("strong",fmt(current.threshold)));
  get("metrics").replaceChildren(...items,limit);
  get("scope").textContent = [
    "预测截点 "+manifest.cutoff, "观察期 "+(period==="week" ? "完整七天" : period),
    manifest.cohorts[cohort],manifest.categories[category],
    fmt(current.rows)+" 条候选 · "+fmt(current.positives)+" 个购买正例"
  ].join(" / ");
  const best=current.sensitivity.filter(row=>row[3]!=null).sort((a,b)=>b[3]-a[3])[0];
  get("frozen").textContent = "竖线为验证期冻结阈值 "+fmt(current.threshold)+"。"+
    (best?"当前网格最高 F1 为 "+fmt(best[3])+"，对应阈值 "+fmt(best[0])+"。仅供敏感性分析，实际决策沿用验证阈值。":"正例不足，无法比较网格峰值。");
  const [tn,fp,fn,tp] = current.confusion;
  const pair = (value,total) => fmt(value)+"（"+pct(total ? value/total : null)+"）";
  table("confusion",["真实标签","预测未购买","预测购买"],[
    ["未购买",pair(tn,tn+fp),pair(fp,tn+fp)], ["购买",pair(fn,fn+tp),pair(tp,fn+tp)]
  ]);
  const errorRates = current.errors.filter(row=>row[1]>0);
  const relative = [2,3,4,5].flatMap((column,i)=>errorRates.slice(1).filter(()=>errorRates[0][column]>0)
    .map(row=>[row[0]+" · "+["活跃","加购","收藏","交互类目"][i],row[column]/errorRates[0][column]]));
  if(relative.length) bars("error-chart",relative,false);
  else get("error-chart").replaceChildren();
  const cold = [manifest.segments[model].users,manifest.segments[model].products].flat()
    .filter(row=>["训练未见用户","训练已见用户","训练未见商品","训练已见商品"].includes(row.label) && row.recall != null);
  bars("cold",cold.flatMap(row=>[[row.label+" · AUC",row.roc_auc],[row.label+" · 召回率",row.recall]]).filter(row=>row[1]!=null),false);
  table("errors",["样本组","候选数","用户活跃记录","对级加购","对级收藏","交互类目数"],
    current.errors.map(row => [row[0],...row.slice(1).map(fmt)]));
  table("comparison",["模型",...Object.values(metricNames),"冻结阈值"],Object.keys(data).map(key =>
    [manifest.models[key],...Object.keys(metricNames).map(field => fmt(data[key][period][field])),fmt(data[key][period].threshold)]));
  for (const id of ["users","products"]) {
    const entries = manifest.segments[model][id];
    const selectors = id === "users" ? manifest.cohorts : manifest.categories;
    table(id,["范围","候选数","正例数","AUC","召回率"],entries.map(row =>
      [row.label,fmt(row.rows),fmt(row.positives),fmt(row.roc_auc),pct(row.recall)]),
      entries.map(row => {
        const choice = Object.keys(selectors).find(key=>selectors[key] === row.label);
        return choice ? () => {
          get(id === "users" ? "cohort" : "category").value=choice;
          refresh();
        } : null;
      }));
  }
  renderCharts(data,model,period,manifest.models);
}
function renderExplanations(e) {
  get("shap-note").textContent = "固定的 "+e.tree_cases+" 个分层测试案例。XGBoost、DIN 和逻辑回归使用 3.4 的基模型与解释口径。";
  draw("bees",e.beeswarm.map((row,i)=>({label:row.label,data:row.points.map(([value,p],j)=>
    [value,e.beeswarm.length-i+((j * 47 % 23)-11)/39,p])})),
    {scatter:true, rows:e.beeswarm.map(row=>row.label), min:[undefined,.5],
      max:[undefined,e.beeswarm.length+.6],marker:0,labels:"SHAP（logit）"});
  renderDependence();
}
function renderDependence() {
  const selected=state.frame.explanations.beeswarm[+get("dependence-select").value];
  if (selected) draw("dependence",[{label:selected.label,
    data:selected.points.map(([value,p])=>[p,value,p])}],
    {scatter:true,labels:"特征值百分位",max:[1,undefined]});
}
function renderLocal() {
  const item=state.frame.explanations.local[+get("local-select").value];
  if (!item?.available) {
    get("local").replaceChildren(element("p","当前解释样本未覆盖此场景。"));
    get("local-chart").replaceChildren();
    return;
  }
  bars("local-chart",item.terms.slice(0,6));
  table("local",["贡献项","logit"],[
    ["最终模型分数",fmt(item.margin)],["基准",fmt(item.base_margin)],...item.terms.map(row=>[row[0],fmt(row[1])])
  ]);
}
function renderExperiment(replay, planning) {
  const container=get("experiment-contents");
  container.replaceChildren(
    element("p","同一批 "+fmt(replay.users)+" 位用户各选一件商品。历史加购/收藏规则命中 "+fmt(replay.control_hits)+" 人，Stacking 命中 "+fmt(replay.stacking_hits)+" 人。"),
    element("p","自然购买命中率相差 "+pct(replay.matched_delta)+"，配对区间 "+pct(replay.paired_interval[0])+" 至 "+pct(replay.paired_interval[1])+"。对照来自历史回放，真实触达效果待随机实验验证。"),
    element("p","计划按用户 1:1 固定分组，累计招募 "+fmt(planning.planned_full_week_accrual_days)+" 天，最后一组用户再随访 "+planning.follow_up_days+" 天。在假设基线与最小提升下，每组至少 "+fmt(planning.required_per_arm)+" 人。")
  );
  const scenario=element("div");
  scenario.id="scenarios";
  container.append(scenario);
  const names = {conservative:"保守",planning:"基准假设",upside:"乐观"};
  table("scenarios",["假设","增量转化","每万用户增量购买者","每万用户净贡献"],planning.scenarios.map(row =>
    [names[row.name],pct(row.incremental_conversion),fmt(row.incremental_buyers_per_10000),"¥"+fmt(row.net_per_10000)]));
}
async function refresh() {
  const requested=++state.revision;
  const [model,period,cohort,category]=["model","date","cohort","category"].map(id=>get(id).value);
  const name=cohort+"__"+category;
  const record=state.frame.scopes[name];
  if (!record) {
    state.current=null;
    get("metrics").replaceChildren();
    for(const id of ["roc","pr","calibration","sensitivity","daily","top","errors","error-chart","cold","confusion","comparison","users","products","frozen","top-note"]) get(id).replaceChildren();
    get("scope").textContent="这组筛选没有候选，切换日期、用户分层或类目查看其他结果。";
    get("export").disabled=true;
    return;
  }
  get("scope").textContent="正在读取当前筛选结果…";
  get("export").disabled=true;
  try {
    if (!state.cache.has(name)) state.cache.set(name,await fetchJson(record.file));
    if (requested!==state.revision) return;
    state.current={data:state.cache.get(name),period,model,cohort,category};
    render();
    get("export").disabled=false;
  } catch {
    if (requested===state.revision) {
      state.current=null;
      for(const id of ["metrics","roc","pr","calibration","sensitivity","daily","top","errors","error-chart","cold","confusion","comparison","users","products","frozen","top-note"]) get(id).replaceChildren();
      get("scope").textContent="当前数据读取失败。重新选择筛选项或刷新以重试。";
    }
  }
}
async function fetchJson(path) {
  const result = await fetch(path);
  if (!result.ok) throw new Error("读取失败 "+result.status);
  return result.json();
}
async function initializeReview() {
  const review = await fetchJson("ranking.json");
  const strategyNames = {natural:"自然训练", smote:"SMOTE", undersample:"随机欠采样", class_weight:"类别权重"};
  options("review-cutoff",Object.fromEntries(Object.keys(review.periods).map(date=>[date,date])));
  function showPeriod() {
    const period = review.periods[get("review-cutoff").value];
    const frozen = get("review-mapping").value === "frozen";
    const method = name => !frozen || review.options[name] === "raw" ? "raw" : "sigmoid";
    const rate = value => (100*value).toFixed(3)+"%";
    get("review-support").textContent = fmt(period.rows)+" 条候选 · "+fmt(period.positives)+" 个正例 · 正例率 "+rate(period.positives/period.rows);
    const choice = strategyNames[review.winner]+(review.options[review.winner]==="sigmoid"?" + Sigmoid 校准":" + 原始概率");
    get("review-choice").textContent = "验证集选定"+choice+"。各策略共用同一批候选。";
    table("review-controls-table",["训练策略","AP","Brier","ECE","平均预测"],Object.entries(strategyNames).map(([key,name])=>{
      const row = period.scores[key][method(key)];
      return [name,fmt(row.average_precision),fmt(row.brier_score),fmt(row.ece10),rate(row.mean_probability)];
    }));
    const models = Object.entries(state.frame.models).map(([key,name])=>[name,period.scores[key].published]);
    models.sort((a,b)=>b[1].average_precision-a[1].average_precision);
    table("review-models-table",["模型","AP","前 1% 精度","Brier"],models.map(([name,row])=>[
      name,fmt(row.average_precision),rate(row.top_one_percent_precision),fmt(row.brier_score)
    ]));
  }
  for (const id of ["review-cutoff","review-mapping"]) get(id).addEventListener("change",showPeriod);
  showPeriod();
}
async function initialize() {
  try {
    const manifest=state.frame=await fetchJson("dashboard.json");
    options("model",manifest.models);
    get("model").value="xgboost_tuned";
    options("date",{week:"完整七天",...Object.fromEntries(manifest.dates.map(date=>[date,date]))});
    options("cohort",manifest.cohorts);
    options("category",manifest.categories);
    const e=manifest.explanations;
    options("dependence-select",Object.fromEntries(e.beeswarm.slice(0,4).map((x,i)=>[i,x.label])));
    options("local-select",Object.fromEntries(e.local.map((x,i)=>[i,x.label])));
    bars("directions",[...e.direction.positive,...e.direction.negative]);
    table("additional",["输入或特征","方法","贡献"],[
      ...e.din_shap.map(row=>[dinLabels[row.feature]||row.feature,"DIN 平均 |SHAP|",fmt(row.mean_abs_shap)]),
      ...e.logistic_coefficients.slice(0,5).map(row=>[row.feature,"逻辑回归系数",fmt(row.coefficient)])
    ]);
    for (const id of ["model","date","cohort","category"]) get(id).addEventListener("change",refresh);
    get("controls").addEventListener("submit",event=>event.preventDefault());
    get("compare").addEventListener("change",render);
    get("dependence-select").addEventListener("change",renderDependence);
    get("local-select").addEventListener("change",renderLocal);
    get("export").onclick=() => {
      const {data, model, period, cohort, category}=state.current;
      const rows=Object.keys(data).map(name=>[name,period,cohort,category,
        data[name][period].threshold,...Object.keys(metricNames).map(key=>data[name][period][key])].join(","));
      const header=["model","date","cohort","category","threshold",...Object.keys(metricNames)].join(",");
      const file=URL.createObjectURL(new Blob([[header,...rows].join("\n")],{type:"text/csv;charset=utf-8"}));
      const link=element("a");
      link.href=file;
      link.download="model_metrics.csv";
      link.click();
      setTimeout(()=>URL.revokeObjectURL(file),0);
    };
    renderExplanations(e);
    renderLocal();
    renderExperiment(manifest.replay,manifest.planning);
    await refresh();
    initializeReview().catch(()=>{get("review-support").textContent="复核结果未载入，请刷新重试。";});
    let timer;
    window.addEventListener("resize",()=>{clearTimeout(timer);timer=setTimeout(()=>{render();renderExplanations(e);},120);});
  } catch (error) {
    get("scope").textContent="模型汇总未载入。请刷新页面重试。";
    console.error(error);
  }
}
initialize();
