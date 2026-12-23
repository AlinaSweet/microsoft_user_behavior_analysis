"use strict";
/** GitHub Pages只读取完整数据预计算视图，不调用本机API。 */
window.dashboardArchive = (() => {
  let manifest;
  /** 读取发布清单并创建视图选择器。Returns: 默认日期与空类目选项。 */
  async function init() {
    const response = await fetch("./manifest.json");
    if (!response.ok) throw new Error("发布清单读取失败，请刷新或查看仓库Actions状态");
    manifest = await response.json();
    for (const id of ["start", "end", "cohort", "category"]) {
      document.getElementById(id).closest("label").hidden = true;
      document.getElementById(id).disabled = true;
    }
    const label = document.createElement("label");
    label.textContent = "已计算视图（日期 × 人群 × 类目）";
    const select = document.createElement("select");
    select.id = "savedView";
    manifest.views.forEach((view, index) => {
      const option = document.createElement("option");
      option.value = String(index);
      option.textContent = view.label;
      select.append(option);
    });
    label.append(select);
    const form = document.getElementById("controls");
    form.prepend(label);
    const groups = Array.from(document.getElementById("cohort").options);
    const dimensions = [
      ["日期范围", f => f.start+" 至 "+f.end],
      ["用户分层", f => groups.find(g=>g.value===f.cohort)?.textContent || f.cohort],
      ["商品类目", f => f.category || "全部类目"]
    ];
    const fields = dimensions.map(([name, read], axis) => {
      const box=document.createElement("label"), field=document.createElement("select");
      box.textContent=name;
      for(const value of new Set(manifest.views.map(v=>read(v.filters)))) {
        field.add(new Option(value,value));
      }
      field.id="slice"+axis;
      field.addEventListener("change",()=>{
        const indices=manifest.views.map((v,i)=>i).filter(i=>read(manifest.views[i].filters)===field.value);
        const score=i=>dimensions.reduce((n,[,key],j)=>n+Number(key(manifest.views[i].filters)===fields[j].value),0);
        select.value=String(indices.sort((a,b)=>score(b)-score(a))[0]);
        align();
        form.requestSubmit();
      });
      box.append(field);
      label.before(box);
      return field;
    });
    function align(){
      const selected=manifest.views[+select.value].filters;
      fields.forEach((el,i)=>{ el.value=dimensions[i][1](selected); });
    }
    select.addEventListener("change",()=>{align();form.requestSubmit();});
    align();
    const note = document.createElement("p");
    note.className = "note";
    note.textContent = `GitHub 在线版 · ${manifest.views.length}个全量计算视图。选择任一条件会匹配最接近的已计算组合，其余条件同步显示实际范围。任意交叉筛选和单品查询请使用本地服务。`;
    document.querySelector("header").append(note);
    document.getElementById("controls").querySelector("button").textContent = "加载视图";
    document.querySelector("footer").textContent = "本页来自已保存的完整数据聚合结果，未抽样。切换视图时全部核心模块同时更新；不支持的筛选和下钻未开放。";
    document.querySelectorAll("h3").forEach(heading => {
      heading.textContent = heading.textContent.replace("（点击下钻）", "");
    });
    return {start: manifest.views[0].filters.start, end: manifest.views[0].filters.end, categories: [], source_categories: manifest.source_categories};
  }
  /** 读取选定视图。Returns: 与本地API相同的聚合响应。Throws: 文件不可用时抛错。 */
  async function load() {
    const view = manifest.views[Number(document.getElementById("savedView").value)];
    const response = await fetch("./" + view.path);
    if (!response.ok) throw new Error("视图数据读取失败，请刷新重试");
    return response.json();
  }
  /** 转义CSV字段及文本公式。Args: value原始值。Returns: 引号包裹的CSV值。 */
  function cell(value) {
    let text = String(value ?? "");
    if (/^[=+@\-\t\r]/.test(text) && typeof value === "string") text = "'" + text;
    return '"' + text.replace(/"/g, '""') + '"';
  }
  /** 导出当前统计表。Args: data当前聚合；name白名单表名。 */
  function download(data, name) {
    const rows = data[name];
    if (!Array.isArray(rows) || !rows.length) {
      document.getElementById("status").textContent = "当前视图此表没有观测记录，可选择其他视图。";
      return;
    }
    const keys = Object.keys(rows[0]);
    const csv = [keys.map(cell).join(","), ...rows.map(row => keys.map(key => cell(row[key])).join(","))].join("\r\n");
    const url = URL.createObjectURL(new Blob(["\uFEFF" + csv], {type: "text/csv;charset=utf-8"}));
    const anchor = document.createElement("a");
    anchor.href = url;
    anchor.download = `eda_${name}_${data.filters.start}_${data.filters.end}_${data.filters.cohort}_${data.filters.category || "all"}.csv`;
    anchor.click();
    setTimeout(() => URL.revokeObjectURL(url), 1000);
  }
  /** 恢复全周期全部用户视图。 */
  function reset() { const select=document.getElementById("savedView");
    select.value = "0";
    for (let i=0; i<3; i++) document.getElementById("slice"+i).selectedIndex=0; }
  return {init, load, download, reset};
})();
