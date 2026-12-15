"use strict";
(() => {
  const $ = id => document.getElementById(id);
  const many = selector => document.querySelectorAll(selector);
  const {title, config, parts, summary, model, source} = JSON.parse($("data").textContent);
  const online = location.protocol === "http:" &&
     ["127.0.0.1", "localhost", "[::1]"].includes(location.hostname) &&
     ["/", "/index.html"].includes(location.pathname);
  const filesafe = title.replace(/[\\/:*?"<>|]/g, "_");
  const frame = config.frame;
  document.title = title + " · Alumi";
  $("title").textContent = title;
  $("headline").textContent = ["Alumi", config.profile, (frame.reference==="overall"?"总外廓 ":"骨架 ") + frame.width + " × " + frame.depth + " × " + frame.height + " mm", "Sculta"].join("  /  ");
  $("mode").textContent = online ? "本机调整" : "离线预览";
  $("mode").classList.toggle("online", online);
  $("summary").textContent = summary;
  function el(tag, text, parent, cls=""){
    const node = document.createElement(tag);
    if(text != null) node.textContent = text;
    if(cls) node.className = cls;
    parent.append(node);
    return node;
  }
  if(source.author){
    const credit = $("credit");
    const link = (text,url)=>{
      const a = el("a",text,credit);
      a.href=url; a.target="_blank"; a.rel="noopener noreferrer";
    };
    credit.append("型材截面改编自 ");
    link(source.repo,source.url);
    el("br",null,credit);
    credit.append(source.author+" · ");
    link("CC BY 3.0",source.license_url);
  }
  if(online){
    $("deliveries").hidden=false;
    // 收件人拿到的是当前模型版本。先展示该版本的校核状态。
    $("deliveries").insertBefore($("summary"),$("recipients"));
    function links(parent,key,label,internal=false){
      const caption=internal?"总图册":key==="simulation"?"报告":"图册";
      const view=el("a",caption,parent,"bookLink");
      view.href=internal?"/book.html":"/"+key+".html";
      view.target="_blank";
      view.rel="noopener";
      view.setAttribute("aria-label","打开"+label+caption);
      const zip=el("a",internal?"完整设计包":"下载 ZIP",parent,"zipLink");
      zip.href="/"+key+".zip";
      zip.download=filesafe+"-"+label+".zip";
      zip.setAttribute("aria-label","下载"+label+" ZIP");
    }
    const packages=[["aluminum","铝型材厂商"],["panels","板材厂商"],["assembly","组装"]];
    if(config.simulation===true) packages.push(["simulation","力学仿真"]);
    for(const [key,label] of packages){
      const row=el("div",null,$("recipients"),"deliveryRow");
      const recipient=el("span",label,row);
      if(key==="panels" && !config.panels?.length) el("small","本方案无板件",recipient);
      if(key==="simulation"){
        const replay=el("a","看晃动回放",row,"bookLink replay");
        replay.href="/sway.html";
        replay.target="_blank";
        replay.rel="noopener";
      }
      links(row,key,label);
    }
    const files=el("div",null,$("inspect").querySelector(".scroll"),"internalFiles");
    el("span","内部资料",files);
    links(files,"project","完整设计包",true);
  }
  function download(data, filename, type){
    const a = document.createElement("a");
    a.href = URL.createObjectURL(new Blob([data], {type}));
    a.download = filename;
    a.click();
    setTimeout(() => URL.revokeObjectURL(a.href), 2000);
  }
  const buf = Uint8Array.from(atob(model), c => c.charCodeAt(0));
  $("getModel").onclick = () => download(buf, filesafe+".glb", "model/gltf-binary");
  function tab(name){
    many("[data-tab]").forEach(btn => {
      const on = btn.dataset.tab === name;
      $(btn.dataset.tab).hidden = !on;
      btn.classList.toggle("active", on);
    });
  }
  many("[data-tab]").forEach(btn => btn.onclick = () => tab(btn.dataset.tab));

  // 交互参数仅修改草稿；完整配置（包括未展示的字段）写回 Sculta 服务。
  const labels = {
    top:"顶板", bottom:"底板", front:"前板", back:"背板", left:"左板", right:"右板"
  };
  const materials = {plywood:"多层板", acrylic:"透明亚克力板", polycarbonate:"透明聚碳酸酯板", aluminum:"铝板", mdf:"密度板"};
  const joints = {angle:"直角件", gusset:"加强角件", tap:"端面攻丝"};
  const profiles = {E2020:"E2020 · V-Slot 20 × 20", E3030:"E3030 · HFS 30 × 30", E4040:"E4040 · I 型轻量 40 × 40"};
  const notice = online ? "重新生成将更新本机项目和全部图纸。" : "下载修改后的 JSON，在 Alumi 中重新生成模型与图纸。";
  function message(text=notice, bad=false){
    $("message").textContent = text;
    $("message").classList.toggle("bad", bad);
  }
  let draft, collect;
  function edit(){
    draft = JSON.parse(JSON.stringify(config));
    draft.frame.levels ??= 2;
    draft.load.case ??= "uniform";
    draft.panels ??= [];
    $("inputs").replaceChildren();
    function group(text){
      const node = el("fieldset", null, $("inputs"));
      el("legend", text, node);
      return node;
    }
    function field(parent, obj, key, name, opts, wide=false){
      const label = el("label", name, parent, wide?"wide":"");
      const node = el(opts ? "select" : "input", null, label);
      if(opts){
        if(!(obj[key] in opts)) el("option", String(obj[key]), node).value = obj[key];
        for(const [v,t] of Object.entries(opts)) el("option", t, node).value = v;
      } else {
        node.type = "number";
        node.required = true;
        node.step = key === "levels" ? 1 : "any";
        node.min = key === "levels" ? 2 : 0;
        if(key === "levels") node.max = 6;
      }
      node.value = obj[key];
      node.oninput = () => {
        obj[key] = opts ? node.value : node.valueAsNumber;
        message();
      };
      return node;
    }
    const a = group("框架 · mm");
    const profile=field(a,draft,"profile","型材截面",profiles,true);
    draft.frame.reference ??= "frame";
    field(a,draft.frame,"reference","以下尺寸按",{frame:"骨架尺寸",overall:"总外廓 · 含板件及螺钉"},true);
    for(const [k,n] of Object.entries({width:"宽度 X",depth:"深度 Y",height:"高度 Z",levels:"层数"}))
      field(a,draft.frame,k,n);
    const b = group("连接方式");
    const jointFields=["x","y"].map(axis=>field(b,draft.joints,axis,axis.toUpperCase()+" 向横梁",joints));
    const c = group("工况");
    field(c,draft.load,"payload_kg","外载荷 · kg");
    field(c,draft.load,"case","作用方式",{uniform:"均布载荷",center:"跨中集中"});
    draft.load.share ??= 0.5;
    draft.load.factor ??= 1.5;
    draft.load.deflection_ratio ??= 300;
    draft.load.k ??= 1;
    field(c,draft.load,"share","主梁分担比例");
    field(c,draft.load,"factor","荷载放大系数");
    field(c,draft.load,"deflection_ratio","挠度限值 L /");
    field(c,draft.load,"k","柱长系数 K");
    const simLabel=el("label",null,c,"wide simulation");
    const simulate=el("input",null,simLabel);
    simulate.type="checkbox";
    simulate.id="simulation";
    draft.simulation ??= false;
    simulate.checked=draft.simulation===true;
    simLabel.append("生成有限元仿真报告");

    // 厂商数据只用于当前型材的仿真。兼容旧版 load 内的弹性模量与许用应力。
    const supplied=draft.properties || {};
    const previousLateral=draft.lateral || {};
    delete draft.properties;
    delete draft.lateral;
    delete draft.allow_estimates;
    const vendor=group("厂商资料 · "+draft.profile);
    vendor.id="properties";
    const warning=el("small",null,vendor,"wide vendorWarning");
    const inputs=new Map();
    function vendorField(key,title,wide=false,text=false){
      const label=el("label",title,vendor,wide?"wide":"");
      const node=el("input",null,label);
      node.name=key;
      node.type=text?"text":"number";
      if(!text){node.min=0;node.step="any";}
      const fromLoad=["E_MPa","allowable_MPa","joint_allowable_N"].includes(key)?draft.load[key]:null;
      node.value=supplied[key]??fromLoad??"";
      inputs.set(key,node);
      return node;
    }
    vendorField("source","数据来源",true,true).placeholder="店铺、产品链接或实测说明";
    vendorField("alloy","合金牌号及状态",true,true);
    vendorField("density_kg_m3","密度 · kg/m³");
    vendorField("area_mm2","截面积 · mm²");
    const unit=el("select",null,el("label","线质量单位",vendor));
    for(const [key,title] of [["kg_per_m","kg/m"],["m_per_kg","m/kg"]]) el("option",title,unit).value=key;
    unit.value=supplied.m_per_kg!=null?"m_per_kg":"kg_per_m";
    const mass=vendorField(unit.value,"线质量数据");
    el("small","无直接数据时，可由密度和截面积计算线质量。",vendor,"wide");
    vendorField("ix_mm4",supplied.iy_mm4!=null?"惯性矩 Ix · mm⁴":"最小惯性矩 I · mm⁴");
    vendorField("wx_mm3",supplied.wy_mm3!=null?"截面模量 Wx · mm³":"最小截面模量 W · mm³");
    if(supplied.iy_mm4!=null) vendorField("iy_mm4","惯性矩 Iy · mm⁴");
    if(supplied.wy_mm3!=null) vendorField("wy_mm3","截面模量 Wy · mm³");
    vendorField("E_MPa","弹性模量 E · MPa");
    vendorField("allowable_MPa","许用应力 · MPa");
    vendorField("joint_allowable_N","单个梁端接头许用竖向力 · N",true);
    const lateral=group("侧向推力与往复摇晃");
    lateral.id="lateral";
    const sideInputs=new Map();
    function sideField(key,label,estimate,options={}){
      const wrap=el("label",label,lateral,options.wide?"wide":"");
      const node=el(key==="base"?"select":"input",null,wrap);
      node.name=key;
      if(key==="base"){
        for(const [value,caption] of [["","请选择地脚约束"],["fixed","固接地脚"],["pinned","铰支地脚"]]){
          el("option",caption,node).value=value;
        }
      }else{
        node.type="number";
        node.min=options.min??0;
        if(options.max!=null) node.max=options.max;
        node.step=key==="cycles"?1:"any";
      }
      node.value=previousLateral[key]??"";
      sideInputs.set(key,{node,estimate});
    }
    el("small","按两个方向分别施加顶层水平合力，填写各方向的力幅值。",lateral,"wide");
    sideField("force_x_N","左右 X · N","左右 50 N");
    sideField("force_y_N","前后 Y · N","前后 50 N");
    sideField("base","地脚约束","固接地脚",{wide:true});
    el("small","两种地脚都限制平移。固接同时限制转动，铰支允许转动。未锚固的地脚还需单独复核滑移和倾覆。",lateral,"wide");
    sideField("joint_Nm_rad","梁端转动刚度 · N·m/rad","梁端刚度 500 N·m/rad",{wide:true});
    sideField("torsion_mm4","扭转常数 J · mm⁴","J 取 0.2 × 最小 I（仅作示意）");
    sideField("poisson","泊松比 ν","泊松比 0.33",{max:0.5});
    el("small","请用截面的扭转常数 J，不能用极惯性矩替代。泊松比取值为 0 ≤ ν < 0.5。",lateral,"wide");
    sideField("frequency_hz","往复频率 · Hz","频率 1 Hz",{min:0.01,max:50});
    sideField("cycles","周期数","5 个周期",{min:1,max:100});
    sideField("damping_ratio","阻尼比","阻尼比 0.03",{max:0.5});
    sideField("moving_mass_kg","等效振动质量 · kg","水平振动质量取全部外载质量、板材质量与 1/3 型材质量之和");
    el("small","频率 0.01–50 Hz，周期数 1–100，阻尼比 0–0.5。等效质量按水平振动方向填写。",lateral,"wide");
    sideField("sway_limit_mm","可接受的单侧位移 · mm（选填）",null,{wide:true});
    el("small","用于对照个人使用偏好，不作为结构安全标准。",lateral,"wide");
    function readLateral(){
      const values={},estimates=[];
      for(const [key,{node,estimate}] of sideInputs){
        if(!node.value){if(estimate) estimates.push(estimate);}
        else values[key]=key==="base"?node.value:node.valueAsNumber;
      }
      return {values,estimates};
    }
    const status=el("div",null,lateral,"wide vendorStatus");
    status.setAttribute("role","status");
    const consentLabel=el("label",null,lateral,"wide simulation");
    const consent=el("input",null,consentLabel);
    consent.type="checkbox";
    consent.id="allow_estimates";
    consentLabel.append("我同意在资料不全时仅生成估算预览");
    function readVendor(){
      const values={};
      for(const [key,node] of inputs){
        if(!node.value.trim()) continue;
        values[key]=node.type==="text"?node.value.trim():node.valueAsNumber;
      }
      const missing=[];
      for(const [key,title] of Object.entries({source:"来源",alloy:"合金牌号",area_mm2:"截面积",
             ix_mm4:"最小 I",wx_mm3:"最小 W",E_MPa:"弹性模量",allowable_MPa:"许用应力",joint_allowable_N:"接头许用力"})){
        const fallback=key==="ix_mm4"?values.iy_mm4:key==="wx_mm3"?values.wy_mm3:null;
        if(!values[key]&&!fallback) missing.push(title);
      }
      if(!values.kg_per_m && !values.m_per_kg && !(values.density_kg_m3 && values.area_mm2)){
        missing.push("线质量（或密度与截面积）");
      }
      return {values,missing};
    }
    function refreshVendor(){
      vendor.hidden=vendor.disabled=!draft.simulation;
      lateral.hidden=lateral.disabled=!draft.simulation;
      vendor.querySelector("legend").textContent="厂商资料 · "+draft.profile;
      for(const node of inputs.values()){
        node.setCustomValidity(node.type==="number" && node.value!=="" && !(node.valueAsNumber>0)
          ?"请输入大于 0 的数值，或留空。":"");
      }
      for(const [key,{node}] of sideInputs){
        let issue="";
        if(node.value!==""){
          const value=node.valueAsNumber;
          if(["force_x_N","force_y_N","torsion_mm4","moving_mass_kg","sway_limit_mm"].includes(key) && !(value>0)) issue="请输入大于 0 的数值，或留空。";
          if(key==="poisson" && value>=0.5) issue="泊松比必须小于 0.5。";
        }
        node.setCustomValidity(issue);
      }
      const {missing}=readVendor();
      const {estimates}=readLateral();
      const incomplete=!!(missing.length||estimates.length);
      status.classList.toggle("incomplete",incomplete);
      status.replaceChildren();
      if(missing.length) el("p","厂商资料还缺"+missing.join("、")+"。",status);
      if(estimates.length) el("p","若同意估算，侧向工况缺项将采用"+estimates.join("、")+"。",status);
      el("p",incomplete?"请补齐资料，或明确同意估算后再生成。估算仅用于预览，不能作为验收依据。":"资料已填齐，请按实物、支承条件和供应商数据复核。",status);
      consentLabel.hidden=!incomplete;
      consent.checked=false;
    }
    unit.onchange=()=>{
      inputs.delete(mass.name);
      mass.name=unit.value;
      inputs.set(mass.name,mass);
      mass.value="";
      refreshVendor();
      message("线质量单位已切换，请按新单位填写。");
    };
    vendor.oninput=lateral.oninput=e=>{
      if(e.target!==consent && e.target!==unit) refreshVendor();
      message();
    };
    function clearVendor(){
      const dependent=["joint_Nm_rad","torsion_mm4","poisson"];
      const had=Object.keys(readVendor().values).length>0 || dependent.some(k=>sideInputs.get(k).node.value!=="");
      for(const node of inputs.values()) node.value="";
      for(const key of dependent) sideInputs.get(key).node.value="";
      for(const key of ["E_MPa","allowable_MPa","joint_allowable_N"]) delete draft.load[key];
      warning.textContent=had?"型材规格已变化。原厂商数据、扭转常数、泊松比和接头参数已清空，请按新规格填写。":"";
      refreshVendor();
      if(had && draft.simulation) message(warning.textContent,true);
    }
    profile.addEventListener("change",clearVendor);
    for(const joint of jointFields) joint.addEventListener("change",()=>{
      const capacity=inputs.get("joint_allowable_N");
      const stiffness=sideInputs.get("joint_Nm_rad").node;
      if(capacity.value || stiffness.value){
        capacity.value="";
        stiffness.value="";
        delete draft.load.joint_allowable_N;
        warning.textContent="连接方式已变化，请重新核实接头许用力和梁端转动刚度。";
        if(draft.simulation) message(warning.textContent,true);
      }
      refreshVendor();
    });
    simulate.onchange=()=>{
      draft.simulation=simulate.checked;
      refreshVendor();
      message();
    };
    if(supplied.profile && supplied.profile!==draft.profile) clearVendor();
    else {
      refreshVendor();
      // 仅复用原方案中已明确确认的选项。换型、切换仿真或改动厂商资料后需重新确认。
      consent.checked=draft.simulation && config.allow_estimates===true && !consentLabel.hidden;
    }
    collect=(building=false)=>{
      if(!draft.simulation) return draft;
      const {values,missing}=readVendor();
      const side=readLateral();
      const incomplete=!!(missing.length||side.estimates.length);
      const estimates=incomplete && consent.checked;
      if(building && incomplete && !estimates){
        message("请先补齐厂商资料和侧向工况，或明确同意仅作估算预览。",true);
        status.scrollIntoView({block:"center"});
        return null;
      }
      const load={...draft.load};
      for(const key of ["E_MPa","allowable_MPa","joint_allowable_N"]) delete load[key];
      if(values.joint_allowable_N) load.joint_allowable_N=values.joint_allowable_N;
      delete values.joint_allowable_N;
      const data={...draft,load,allow_estimates:estimates};
      if(Object.keys(values).length || load.joint_allowable_N) data.properties={...values,profile:draft.profile};
      if(Object.keys(side.values).length) data.lateral=side.values;
      return data;
    };
    const faces = group("外贴板安装面");
    faces.className="faces";
    const prepared = new Map(draft.panels.map(p=>[p.face,p]));
    function drawPanel(panel){
      const p = group((labels[panel.face] || panel.face) + " · mm");
      const material = field(p,panel,"material","板材",materials,true);
      field(p,panel,"thickness","板厚");
      if(panel.inset == null) panel.inset = 2;
      field(p,panel,"inset","边缘内缩");
      panel.pitch ??= 300;
      field(p,panel,"pitch","最大列距");
      if(panel.clearance != null) field(p,panel,"clearance","孔径增量");
      if(panel.density != null){
        const density=field(p,panel,"density","指定密度 · kg/m³",null,true);
        material.addEventListener("change",()=>{ message("已指定板材密度，请核对新板材的数值。"); density.focus(); });
      }
      return p;
    }
    const panelNodes = new Map(draft.panels.map(p=>[p.face,drawPanel(p)]));
    for(const [face,name] of Object.entries(labels)){
      const label = el("label",null,faces);
      const box = el("input",null,label);
      box.type="checkbox";
      box.checked=prepared.has(face);
      label.append(name);
      box.onchange=()=>{
        if(box.checked){
          const horizontal = ["top","bottom"].includes(face);
          const p = prepared.get(face) || {
            face, material:horizontal?"plywood":"polycarbonate", thickness:horizontal?18:4, inset:2
          };
          draft.panels.push(p);
          prepared.set(face,p);
          panelNodes.set(face,drawPanel(p));
        }else{
          draft.panels=draft.panels.filter(p=>p.face!==face);
          panelNodes.get(face).remove();
          panelNodes.delete(face);
        }
        message();
      };
    }
    message();
  }
  function validate(){
    if(!$("fields").reportValidity()) return false;
    const {x,y} = draft.joints;
    const panels = draft.panels || [];
    const maxInset = {E2020:3,E3030:7,E4040:11}[draft.profile];
    let issue = "";
    if(x==="tap" && y==="tap") issue = "同一节点仅允许一个方向采用端面攻丝。";
    else if(x==="tap" && panels.some(p => ["left","right"].includes(p.face))) issue = "X 向攻丝与左右侧板冲突，请换用角件。";
    else if(y==="tap" && panels.some(p => ["front","back"].includes(p.face))) issue = "Y 向攻丝与前后板冲突，请换用角件。";
    else if(panels.some(p => p.inset > maxInset)) issue = draft.profile+" 的板边内缩不得大于 "+maxInset+" mm。";
    else if(panels.some(p => p.thickness<1 || p.thickness>60)) issue = "板厚须在 1–60 mm 之间。";
    else if([draft.frame.width, draft.frame.depth, draft.frame.height].some(n => n<6*Number(draft.profile.slice(-2)) || n>12000)) issue = "尺寸须在型材边长的 6 倍到 12000 mm 之间。";
    else if(draft.load.share<0.5 || draft.load.share>1 || draft.load.factor<1 || draft.load.k<0.5 || draft.load.deflection_ratio<=0) issue="请核对分担比例 0.5–1、放大系数 ≥ 1、柱长系数 ≥ 0.5 与挠度限值。";
    else if(panels.some(p=>p.pitch<80||p.pitch>600)) issue="板材最大列距须为 80–600 mm。";
    if(issue) message(issue, true);
    return !issue;
  }
  $("undo").onclick = edit;
  $("download").onclick = () => {
    if(validate()) download(JSON.stringify(collect(),null,2)+"\n", filesafe+".json", "application/json");
  };
  $("fields").onsubmit = e => e.preventDefault();
  $("apply").hidden = !online;
  $("apply").onclick = async () => {
    if(!online || !validate()) return;
    const submission=collect(true);
    if(!submission) return;
    message("正在通过 Sculta 更新模型与图纸…");
    many("#edit button,#edit input,#edit select").forEach(el=>el.disabled=true);
    try{
      const response = await fetch("/rebuild", {
        method:"POST", headers:{"Content-Type":"application/json"}, body:JSON.stringify(submission),
        cache:"no-store", redirect:"error"
      });
      const data = await response.json();
      if(!response.ok || !data.ok) throw new Error(data.error || "本机服务未能更新模型。");
      location.reload();
    } catch(err){
      message("更新失败，原模型保留。"+err.message, true);
      many("#edit button,#edit input,#edit select").forEach(el=>el.disabled=false);
    }
  };
  edit();

  // 加载内嵌 GLB。Sculta 使用米制、Y 轴向上的 glTF 坐标。
  function fail(error){
    console.error(error);
    $("note").hidden=false;
    $("note").textContent = "无法显示模型，请在启用 WebGL 2 的浏览器中打开，或导出 GLB 查看。";
  }
  new T.GLTFLoader().parseAsync(buf.buffer, "").then(({scene})=>start(scene)).catch(fail);
  function start(root){
    const canvas = $("view");
    const renderer = new T.WebGLRenderer({canvas, alpha:true, antialias:true});
    renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1,2));
    const scene = new T.Scene();
    const camera = new T.OrthographicCamera(-1,1,1,-1,.001,100);
    const controls = new T.OrbitControls(camera,canvas);
    const vec = (...xyz) => new T.Vector3(...xyz);
    const full = new T.Box3().setFromObject(root);
    const size = full.getSize(vec());
    const center = full.getCenter(vec());
    const radius = size.length()/2;
    controls.target.copy(center);
    controls.minZoom=.15;
    controls.maxZoom=70;
    controls.zoomToCursor = true;
    camera.far = radius*100;
    const axisViews = {iso:[1,.82,1.45],front:[0,0,1],right:[1,0,0],top:[0,1,.00001]};
    const records = new Map(parts.map(p => [p.id,p]));
    const groups = new Map();
    const meshes = [];
    const edgeStyle = new T.LineBasicMaterial({color:0x334e6a,transparent:true,opacity:.27});
    const hiStyle = new T.LineBasicMaterial({color:0x053b86,transparent:true,opacity:.65});
    const selectColor = new T.Color(0x1c80ff);
    let selected = null, current = "iso", explode = 0, showDims = true, W=0, H=0;
    for(const obj of root.children){
      const id = obj.userData.name || obj.name;
      const meta = records.get(id) || {id,name:id,group:"其他零件"};
      const b = new T.Box3().setFromObject(obj);
      const offset = b.getCenter(vec()).sub(center);
      const extent = b.getSize(vec());
      // 将长梁、立柱及板分别沿短轴或法向分开，保留原始坐标以便无损复位。
      for(const k of ["x","y","z"]){
        if(extent[k] > size[k]*.6) offset[k] = 0;
        else offset[k] = offset[k]/size[k] * radius * .85;
      }
      if(Math.max(extent.x,extent.y,extent.z)<radius*.26) offset.multiplyScalar(1.36);
      if(meta.explode){
        const [x,y,z] = meta.explode;
        offset.set(x,z,-y).multiplyScalar(.001);
      }
      const item = {obj,meta,offset,initial:obj.position.clone(),pieces:[],extent,initialCenter:b.getCenter(vec())};
      const lines = [];
      obj.traverse(node => {
        if(!node.isMesh) return;
        meshes.push(node);
        node.userData.item = item;
        const surface = node.material.clone();
        // 无 HDR 环境时，限制金属度，避免高金属度型材变黑。
        if("metalness" in surface) surface.metalness = Math.min(surface.metalness,.22);
        if(surface.transparent){surface.depthWrite=false;surface.side=T.DoubleSide;}
        node.material=surface;
        const bright = surface.clone();
        bright.color.copy(selectColor);
        bright.emissive?.copy(selectColor).multiplyScalar(.24);
        bright.opacity=.96;
        const line = new T.LineSegments(new T.EdgesGeometry(node.geometry,25),edgeStyle);
        lines.push([node,line]);
        item.pieces.push({node,surface,bright,line});
      });
      for(const [node,line] of lines) node.add(line);
      if(!groups.has(meta.group)) groups.set(meta.group,{name:meta.group,shown:true,items:[]});
      item.group = groups.get(meta.group);
      item.group.items.push(item);
    }
    scene.add(root);
    scene.add(new T.HemisphereLight(0xf5f9ff,0xb3c1d3,1.83));
    function light(color,power,x,y,z){
      const l = new T.DirectionalLight(color,power);
      l.position.set(x,y,z);scene.add(l);
    }
    light(0xfff6ed,1.95,-4,7,4);
    light(0xeef6ff,.96,4,2,3);
    light(0xf6faff,1.18,1,2,-4);
    const shade = document.createElement("canvas");
    shade.width=shade.height=256;
    const ctx = shade.getContext("2d");
    const grad = ctx.createRadialGradient(128,128,0,128,128,128);
    grad.addColorStop(0,"#20395131");grad.addColorStop(.55,"#3652711a");grad.addColorStop(1,"#36527100");
    ctx.fillStyle=grad;ctx.fillRect(0,0,256,256);
    const shadow = new T.Mesh(new T.PlaneGeometry(size.x*1.75,size.z*1.85),
      new T.MeshBasicMaterial({map:new T.CanvasTexture(shade),transparent:true,depthWrite:false}));
    shadow.rotation.x=-Math.PI/2;
    shadow.position.copy(center);shadow.position.y=full.min.y-.001;
    shadow.renderOrder=-2;
    scene.add(shadow);

    // 在外廓投影的外缘放置尺寸标线。装配分解或零件隐藏时不标注。
    const axis = {X:vec(1,0,0),Y:vec(0,0,-1),Z:vec(0,1,0)};
    const mm = n => +(1000*n).toFixed(2);
    function annotate(){
      const dirs = Object.values(axis).map(v=>v.clone().applyQuaternion(camera.quaternion.clone().invert()));
      const colors = ["#c95347","#128266","#105fc7"];
      const lines = [], texts = [];
      dirs.forEach(({x,y},i)=>{
        const key = Object.keys(axis)[i];
        if(x*x+y*y<.03)return;
        const color = colors[i];
        lines.push('<path d="M0 0L'+x*31+' '+(-y*31)+'" stroke="'+color+'" stroke-width="2.2"/>');
        texts.push('<text x="'+x*43+'" y="'+(-y*43)+'" fill="'+color+'">'+key+'</text>');
      });
      $("axes").innerHTML = lines.join("")+'<circle r="3" fill="#5a6b80"/>'+texts.join("");
      const ready = showDims && !explode && [...groups.values()].every(group=>group.shown);
      $("dimline").textContent = explode ? "分解示意 · 位移不计入尺寸" : ready ? "装配外廓 · mm" : "正交投影";
      if(!ready){$("labels").replaceChildren();return;}
      const screen = center.clone().project(camera);
      const origin = new T.Vector2((screen.x+1)*W/2,(1-screen.y)*H/2);
      const lengths = [size.x,size.z,size.y];
      const axes = dirs.map(({x,y},i)=> new T.Vector2(x,-y).multiplyScalar(lengths[i]*H*camera.zoom/(camera.top-camera.bottom)));
      let html = "";
      for(const [i,d] of axes.entries()){
        if(d.length()<58) continue;
        // 从两侧候选支承线中选出更靠近下、右、左的那一条。
        const n = new T.Vector2(-d.y,d.x).normalize();
        const sign = i===0 ? n.y : i===1 ? n.x : -n.x;
        if(sign<0) n.negate();
        const mid = origin.clone();
        axes.forEach((other,j)=>{
          if(j!==i) mid.addScaledVector(other, n.dot(other)>0?.5:-.5);
        });
        const a = mid.clone().addScaledVector(d,-.5);
        const b = mid.clone().addScaledVector(d,.5);
        const gap = W<480 ? 16:29;
        const point = (p,nudge)=>[p.x+n.x*nudge,p.y+n.y*nudge].join(" ");
        const path = [a,b].map(p=>"M"+point(p,4)+"L"+point(p,gap+5)).join("")+
                     "M"+point(a,gap)+"L"+point(b,gap);
        html += '<path d="'+path+'" fill="none" stroke="#6984a4" stroke-width="1"/>';
        for(const p of [a,b]) html+='<circle cx="'+(p.x+n.x*gap)+'" cy="'+(p.y+n.y*gap)+'" r="1.8" fill="#496a92"/>';
        let angle = Math.atan2(d.y,d.x)*180/Math.PI;
        if(angle>90) angle-=180;
        if(angle< -90) angle+=180;
        html += '<text transform="translate('+point(mid,gap)+') rotate('+angle+')">'+mm(lengths[i])+'</text>';
      }
      $("labels").innerHTML = html;
    }
    let pending=false;
    function render(){
      if(pending) return;
      pending=true;
      requestAnimationFrame(()=>{
        pending=false;
        renderer.render(scene,camera);
        annotate();
      });
    }
    function fit(){
      if(!W || !H) return;
      const inv=camera.quaternion.clone().invert();
      let sx=0,sy=0;
      for(const k of ["x","y","z"]){
        const v = vec();v[k] = size[k] + radius * explode * (k==="y"?.85:1.02);
        v.applyQuaternion(inv);
        sx+=Math.abs(v.x);sy+=Math.abs(v.y);
      }
      const mx = W<500?68:132, my = H<490?136:208;
      const span = Math.max(sx/Math.max(64,W-mx),sy/Math.max(64,H-my));
      const rise = H<490 ? 6:32;
      camera.left=-W*.5*span;camera.right=-camera.left;
      camera.top=(H*.5-rise)*span;camera.bottom=camera.top-H*span;
      camera.updateProjectionMatrix();
      render();
    }
    function updateViewName(){
      const name = {iso:"等轴视图",right:"右视图",front:"正视图",top:"俯视图"};
      $("viewname").textContent=name[current]||"自由视图";
      many("[data-view]").forEach(btn=>btn.classList.toggle("on",btn.dataset.view===current));
    }
    function view(which){
      camera.position.copy(center).addScaledVector(vec(...axisViews[which]).normalize(),radius*6);
      camera.zoom=1;
      controls.target.copy(center);
      controls.update();
      current=which;
      updateViewName();
      fit();
    }
    controls.addEventListener("change",()=>{
      if(current){
        const dir=camera.position.clone().sub(controls.target).normalize();
        if(dir.dot(vec(...axisViews[current]).normalize())<.99999){
          current=null;
          updateViewName();
        }
      }
      render();
    });
    new ResizeObserver(()=>{
      W=canvas.clientWidth;H=canvas.clientHeight;
      renderer.setSize(W,H,false);
      fit();
    }).observe($("stage"));
    many("[data-view]").forEach(btn=>btn.onclick=()=>view(btn.dataset.view));
    $("ruler").onclick=()=>{
      showDims=!showDims;
      $("ruler").classList.toggle("on",showDims);
      if(showDims){
        showAll();
        setExplode(0);
      }
      render();
    };
    function setExplode(value){
      explode=value/100;
      for(const item of meshes.map(m=>m.userData.item)){
        item.obj.position.copy(item.initial).addScaledVector(item.offset,explode);
      }
      $("explode").value=value;
      $("percent").textContent=value+"%";
      $("explodeButton").textContent=value?"复位":"展开";
      shadow.visible=!explode;
      fit();
    }
    $("explode").oninput=e=>setExplode(+e.target.value);
    $("explodeButton").onclick=()=>setExplode(explode?0:100);
    function highlight(item,on){
      for(const {node,surface,bright,line} of item.pieces){
        node.material=on?bright:surface;
        line.material=on?hiStyle:edgeStyle;
      }
      item.btn.classList.toggle("active",on);
      item.group.head.classList.toggle("active",on);
    }
    function select(item){
      if(selected) highlight(selected,false);
      selected=item;
      $("clear").hidden=!item;
      $("focusPart").hidden=!item;
      if(item){
        const {meta:m,extent:d} = item;
        if(!item.group.shown) visible(item.group,true);
        highlight(item,true);
        $("parttitle").textContent=[m.id,m.name].filter(Boolean).join("　");
        $("partdetail").textContent=m.spec||[mm(d.x),mm(d.z),mm(d.y)].join(" × ")+" mm";
        tab("inspect");
      }else{
        $("parttitle").textContent="尚未选择零件";
        $("partdetail").textContent="在模型或目录中选择零件，查看编号与规格。";
      }
      render();
    }
    function visible(group,on){
      if(!on && selected?.group===group) select(null);
      group.shown=on;
      for(const item of group.items) item.obj.visible=on;
      group.head.classList.toggle("off",!on);
      group.rows.classList.toggle("off",!on);
      group.eye.title=(on?"隐藏":"显示")+group.name;
      group.eye.setAttribute("aria-label",group.eye.title);
      group.eye.innerHTML='<svg viewBox="0 0 24 24"><path d="M2 12Q12 -3 22 12Q12 27 2 12Z"/><circle cx="12" cy="12" r="3.2"/>'+(on?"":'<path d="M3 3L21 21" stroke-width="2.3"/>')+'</svg>';
      const count= [...groups.values()].reduce((n,g)=>n+(g.shown?g.items.length:0),0);
      $("count").textContent=count+" / "+root.children.length;
      shadow.visible=!explode && count>0;
      render();
    }
    const order = ["立柱","横梁","板材","角件","螺钉","垫圈","滑块"];
    for(const group of [...groups.values()].sort((a,b)=>order.indexOf(a.name)-order.indexOf(b.name))){
      group.head=el("div",null,$("tree"),"category");
      const button=el("button",null,group.head);
      button.innerHTML='<svg class="chevron" viewBox="0 0 24 24"><path d="m9 5 7 7-7 7"/></svg>';
      el("span",group.name,button);el("small",group.items.length,button);
      group.eye=el("button",null,group.head,"eye");
      group.eye.onclick=()=>visible(group,!group.shown);
      group.rows=el("div",null,$("tree"),"rows");
      group.rows.hidden=true;
      button.onclick=()=>{
        group.rows.hidden=!group.rows.hidden;
        group.head.classList.toggle("open",!group.rows.hidden);
        button.setAttribute("aria-expanded",String(!group.rows.hidden));
      };
      for(const item of group.items){
        item.btn=el("button",null,group.rows);
        el("code",item.meta.id,item.btn);
        item.btn.append(item.meta.name||"");
        item.btn.title=item.meta.spec||item.meta.name||item.meta.id;
        item.btn.onclick=()=>select(item);
      }
    }
    function showAll(){for(const group of groups.values()) visible(group,true);}
    $("clear").onclick=()=>select(null);
    $("focusPart").onclick=()=>{
      if(!selected) return;
      const pt=selected.initialCenter.clone().addScaledVector(selected.offset,explode);
      camera.position.sub(controls.target).add(pt);
      controls.target.copy(pt);
      const span=Math.min(camera.right-camera.left,camera.top-camera.bottom);
      camera.zoom=Math.min(controls.maxZoom,span*.66/selected.extent.length());
      camera.updateProjectionMatrix();
      controls.update();
      render();
    };
    $("showall").onclick=showAll;
    function reset(){
      showAll();select(null);setExplode(0);view("iso");
      showDims=true;
      $("ruler").classList.add("on");
    }
    $("reset").onclick=reset;
    const ray = new T.Raycaster();
    let start=null;
    canvas.addEventListener("pointerdown",e=>{start=[e.clientX,e.clientY];});
    canvas.addEventListener("pointerup",e=>{
      if(!start || e.button!==0 || Math.hypot(e.clientX-start[0],e.clientY-start[1])>4) return;
      const rect=canvas.getBoundingClientRect();
      ray.setFromCamera({x:(e.clientX-rect.left)*2/W-1,y:1-(e.clientY-rect.top)*2/H},camera);
      const hit=ray.intersectObjects(meshes.filter(node=>node.userData.item.group.shown),false)[0];
      select(hit?.object.userData.item||null);
    });
    document.addEventListener("keydown",e=>{if(e.key==="Escape") select(null);});
    $("note").hidden=true;
    reset();
  }
})();
