const D="vehicle_climate_scheduler";
const VERSION="0.1.17";
function displayLocale(hass){return hass?.locale?.language||hass?.language||undefined;}
function dateDisplay(hass,date,zone){
  const mode=hass?.locale?.date_format;
  const language=mode==="system"?undefined:displayLocale(hass);
  const options={timeZone:zone,year:"numeric",month:"numeric",day:"numeric"};
  const formatter=new Intl.DateTimeFormat(language,options);
  if(mode==="custom"){
    const pattern=hass?.locale?.date_format_custom;
    const parts=typeof pattern==="string"?pattern.match(/YYYY|YY|MM|M|DD|D|[-/. ]/g):null;
    const fields={YYYY:["year","numeric"],YY:["year","2-digit"],MM:["month","2-digit"],M:["month","numeric"],DD:["day","2-digit"],D:["day","numeric"]};
    if(parts&&parts.join("")===pattern){
      const tokens=parts.filter(part=>fields[part]).map(part=>fields[part][0]);
      if(tokens.length===3&&new Set(tokens).size===3)return parts.map(part=>{
        if(!fields[part])return part;
        const [field,width]=fields[part];
        return new Intl.DateTimeFormat(language,{timeZone:zone,[field]:width}).formatToParts(date).find(item=>item.type===field)?.value||"";
      }).join("");
    }
  }
  if(["DMY","MDY","YMD"].includes(mode)){
    const parts=formatter.formatToParts(date);
    const values=Object.fromEntries(parts.map(part=>[part.type,part.value]));
    const separator=parts.find(part=>part.type==="literal")?.value||"/";
    const names={D:"day",M:"month",Y:"year"};
    return [...mode].map(key=>values[names[key]]).join(separator);
  }
  return formatter.format(date);
}
function dateOnly(hass,day){if(!day)return "";return dateDisplay(hass,new Date(day+"T12:00:00Z"),"UTC");}
function dateTime(hass,iso,zone){
  if(!iso)return "";
  const date=new Date(iso);
  const mode=hass?.locale?.time_format;
  const language=displayLocale(hass);
  const twelve=mode==="12"||(mode!=="24"&&new Intl.DateTimeFormat(mode==="system"?undefined:language,{hour:"numeric"}).resolvedOptions().hour12);
  const time=new Intl.DateTimeFormat(language,{timeZone:zone,hour:twelve?"numeric":"2-digit",minute:"2-digit",hourCycle:twelve?"h12":"h23"}).format(date);
  return dateDisplay(hass,date,zone)+" · "+time;
}
function overviewRows(rows,expanded){
  if(expanded)return rows;
  const seen=new Set();
  return rows.filter(row=>{const key=JSON.stringify([row.uid||row.summary,row.leg||"outbound"]);if(seen.has(key))return false;seen.add(key);return true;});
}
const labels={new_years_day:"Første nyttårsdag",maundy_thursday:"Skjærtorsdag",good_friday:"Langfredag",easter_sunday:"Første påskedag",easter_monday:"Andre påskedag",labour_day:"1. mai",constitution_day:"17. mai",ascension_day:"Kristi himmelfartsdag",whit_sunday:"Første pinsedag",whit_monday:"Andre pinsedag",christmas_day:"Første juledag",boxing_day:"Andre juledag"};
class VehicleClimateSchedulerCard extends HTMLElement {
  setConfig(config){this.config=config;this.year=new Date().getFullYear();this.tab="overview";this.expandedProfiles=new Set();this.expandedInactive=new Set();this.expandedHistory=new Set();if(!this.shadowRoot)this.attachShadow({mode:"open"});this.render();}
  connectedCallback(){this.scheduleRefresh(0);}
  disconnectedCallback(){clearTimeout(this.refreshTimer);clearTimeout(this.undoTimer);this.undoNotice=null;this.refreshTimer=null;this.connectionGeneration=(this.connectionGeneration||0)+1;}
  set hass(value){
    const first=!this._hass;
    const localeChanged=!first&&JSON.stringify([this._hass.language,this._hass.locale])!==JSON.stringify([value.language,value.locale]);
    this._hass=value;
    if(first&&this.isConnected)this.scheduleRefresh(0);
    if(localeChanged&&this.isConnected){
      if(this.editor||this.profileEditing||this.busy||this.shadowRoot?.querySelector("dialog[open]"))this.pendingRender=true;
      else this.render();
    }
  }
  getCardSize(){return 5;}
  scheduleRefresh(delay=15000){
    clearTimeout(this.refreshTimer);
    if(this.isConnected)this.refreshTimer=setTimeout(()=>this.refresh(),delay);
  }
  async refresh(force=false){
    if(!this.isConnected||!this._hass){this.scheduleRefresh(2000);return;}
    if(this.refreshing||(!force&&(this.busy||this.editor||this.profileEditing||this.shadowRoot?.querySelector("dialog[open]")))){this.scheduleRefresh(2000);return;}
    this.refreshing=true;
    const generation=this.connectionGeneration||0, year=this.year;
    try{
      let timeout;
      let data;
      try { data=await Promise.race([this._hass.callWS({type:D+"/snapshot",year}),new Promise((_,reject)=>{timeout=setTimeout(()=>reject(new Error("Snapshot timeout")),10000);})]); } finally { clearTimeout(timeout); }
      if(!this.isConnected||generation!==(this.connectionGeneration||0)||year!==this.year)return;
      const changed=JSON.stringify(data)!==JSON.stringify(this.data)||!!this.error||!!this.waiting||!!this.pendingRender;
      this.data=data;this.error="";this.waiting=false;this.failures=0;
      if(changed){if(!this.editor&&!this.profileEditing&&!this.shadowRoot.querySelector("dialog[open]")){this.pendingRender=false;this.render();}else this.pendingRender=true;}
    }catch(e){
      if(!this.isConnected||generation!==(this.connectionGeneration||0))return;
      this.failures=(this.failures||0)+1;
      this.waiting=true;this.error=e.message||String(e);
      if(!this.editor&&!this.profileEditing&&!this.shadowRoot.querySelector("dialog[open]"))this.render();
    }finally{
      this.refreshing=false;
      this.scheduleRefresh(this.waiting?Math.min(30000,2000*Math.pow(2,Math.min(this.failures||0,4)-1)):15000);
    }
  }
  async write(payload, explain=null){
    if(this.busy||this.waiting)return;
    this.busy=true;this.error="";
    try{
      await this._hass.callWS(payload);
      const nb=/^(nb|nn|no)(-|$)/.test(displayLocale(this._hass)||"");const t=(a,b)=>nb?a:b;
      const message=payload.type===D+"/save_departure"?(payload.uid?t("Endringene er lagret.","Changes saved."):t("Aktiviteten er opprettet.","Activity created.")):payload.type===D+"/delete_departure"?t("Aktiviteten er slettet.","Activity deleted."):payload.type===D+"/holiday"?t("Helligdagsregelen er lagret.","Holiday rule saved."):t("Endringene er lagret.","Changes saved.");
      this.clearUndo();this.notify(message);
      this.editor=null;this.profileEditing=false;this.pendingRender=true;this.render();
      await this.refresh(true);
    }catch(e){this.error=explain?explain(e):(e.message||String(e));this.renderError();}
    finally{this.busy=false;this.scheduleRefresh(1000);}
  }
  confirmDelete(activity,profile,t){
    if(this.busy||this.waiting)return;
    const dialog=document.createElement("dialog");
    const add=(tag,text,parent=dialog)=>{const e=document.createElement(tag);e.textContent=text;parent.append(e);return e;};
    dialog.setAttribute("aria-labelledby","vcs-delete-title");
    const title=add("h3",t("Slette aktivitet?","Delete activity?"));title.id="vcs-delete-title";
    add("strong",activity.summary);add("p",profile.name);
    add("p",activity.weekdays?.length?t("Hele serien og alle planlagte forekomster slettes.","The entire series and all planned occurrences will be deleted."):activity.return_time?t("Både utreise og retur slettes.","Both outbound and return departures will be deleted."):t("Den planlagte avreisen slettes.","The planned departure will be deleted."));
    add("p",t("Sletting kan ikke angres. Historikken beholdes, og en pågående klimasesjon stoppes ikke av slettingen.","Deletion cannot be undone. History is retained, and deletion does not stop an ongoing climate session."));
    add("p",t("Andre bilprofiler påvirkes ikke.","Other vehicle profiles are unaffected."));
    const actions=add("div","");actions.className="actions";
    const cancel=add("button",t("Avbryt","Cancel"),actions);cancel.autofocus=true;cancel.onclick=()=>dialog.close();
    const confirm=add("button",activity.weekdays?.length?t("Slett hele serien","Delete entire series"):activity.return_time?t("Slett begge reiser","Delete both departures"):t("Slett aktivitet","Delete activity"),actions);confirm.className="destructive";confirm.onclick=()=>{dialog.close();this.write({type:D+"/delete_departure",vehicle_id:profile.vehicle_id,uid:activity.uid});};
    dialog.addEventListener("close",()=>dialog.remove(),{once:true});
    this.shadowRoot.append(dialog);dialog.showModal();cancel.focus();
  }
  activityDialog(activity,profile,t,occurrence=null){
    if(this.busy||this.waiting||this.shadowRoot.querySelector("dialog[open]"))return;
    const dialog=document.createElement("dialog");
    const add=(tag,text,parent=dialog)=>{const e=document.createElement(tag);if(text!==undefined)e.textContent=text;parent.append(e);return e;};
    const title=add("h3",t("Administrer aktivitet","Manage activity"));title.id="vcs-control-title";
    dialog.setAttribute("aria-labelledby",title.id);
    add("strong",activity.summary);add("p",profile.name).className="muted";
    const format=(iso)=>dateTime(this._hass,iso,profile.timezone);
    if(occurrence)add("p",format(occurrence.departure));
    const todayParts=Object.fromEntries(new Intl.DateTimeFormat("en-CA",{timeZone:profile.timezone,year:"numeric",month:"2-digit",day:"2-digit",calendar:"gregory",numberingSystem:"latn"}).formatToParts(new Date()).map(part=>[part.type,part.value]));
    const today=todayParts.year+"-"+todayParts.month+"-"+todayParts.day;
    const paused=activity.paused_until&&activity.paused_until>=today;
    const paired=!!activity.return_time;
    const err=add("p","");err.className="error";err.setAttribute("role","alert");
    const group=add("div");group.className="control-options";
    const execute=async(action,day="",leg="both")=>{
      if(this.busy||this.waiting)return;
      this.busy=true;err.textContent="";
      const controls=[...dialog.querySelectorAll("button,input,select")];
      const previous=controls.map(c=>c.disabled);
      controls.forEach(c=>c.disabled=true);
      try{
        await this._hass.callWS({type:D+"/control_activity",vehicle_id:profile.vehicle_id,uid:activity.uid,action,day,...(paired?{leg}:{})});
        dialog.close();this.pendingRender=true;
        this.notify(this.controlMessage(action,day,activity,t,leg));
        this.clearUndo();
        if(action==="cancel")this.offerUndo(profile,activity,day,t,leg);
        await this.refresh(true);
      }catch(e){
        err.textContent=({occurrence_already_started_or_invalid:t("Datoen har ingen gyldig forekomst, eller planlagt klimastart er passert.","No valid occurrence on this date, or scheduled climate start has passed."),start_too_early:t("Klimastart ligger for nær i tid.","Climate start is too soon."),departure_in_past:t("Avreisen er passert.","Departure is in the past.")}[e.message]||e.message||String(e));
      }finally{this.busy=false;controls.forEach((c,i)=>c.disabled=previous[i]);if(this.undoNotice&&!dialog.open)this.render();this.scheduleRefresh(1000);}
    };
    const actionButton=(label,fn,parent=group)=>{const b=add("button",label,parent);b.onclick=fn;return b;};
    if(paired){
      const upcoming=(profile.management_departures||[]).filter(row=>row.uid===activity.uid&&row.recurrence_id);
      const recurring=!!activity.weekdays?.length;
      const anchorParts=Object.fromEntries(new Intl.DateTimeFormat("en-CA",{timeZone:profile.timezone,year:"numeric",month:"2-digit",day:"2-digit",calendar:"gregory",numberingSystem:"latn"}).formatToParts(new Date(activity.start)).map(part=>[part.type,part.value]));
      const firstDate=anchorParts.year+"-"+anchorParts.month+"-"+anchorParts.day;
      const yesterday=new Date(Date.parse(today+"T12:00:00Z")-86400000).toISOString().slice(0,10);
      const label=add("label",t("Dato for utreisen","Outbound date"),group);label.className="field";
      const selected=add("input",undefined,label);selected.type="date";selected.min=activity.return_day_offset===1?yesterday:today;selected.required=true;
      selected.value=occurrence?.recurrence_id||upcoming.find(row=>row.editable)?.recurrence_id||(recurring?"":firstDate);
      if(!recurring)selected.readOnly=true;
      const hint=add("small","",group);hint.className="muted";
      const fields={
        outbound:[t("Avlys utreise","Cancel outbound"),t("Reaktiver utreise","Restore outbound")],
        return:[t("Avlys retur","Cancel return"),t("Reaktiver retur","Restore return")],
        both:[t("Avlys begge reiser","Cancel both departures"),t("Reaktiver begge reiser","Restore both departures")]
      };
      const isCancelled=(leg)=>((activity.cancelled_dates||[]).includes(selected.value)||(activity["cancelled_"+leg+"_dates"]||[]).includes(selected.value));
      const buttons={};
      for(const leg of ["outbound","return","both"]){
        buttons[leg]=actionButton("",()=>{
          if(!selected.reportValidity())return;
          const restore=leg==="both"?isCancelled("outbound")&&isCancelled("return"):isCancelled(leg);
          execute(restore?"restore":"cancel",selected.value,leg);
        });
      }
      const sync=()=>{
        const day=selected.value;
        const weekday=day?((new Date(day+"T12:00:00Z").getUTCDay()+6)%7)+1:0;
        const valid=!!day&&day>=selected.min&&day>=firstDate&&(recurring?activity.weekdays.includes(weekday)&&(!activity.end_date||day<=activity.end_date):day===firstDate);
        const known=upcoming.filter(row=>row.recurrence_id===day);
        const editable=leg=>{const row=known.find(item=>item.leg===leg);return row?row.editable!==false:!(day<=today&&known.length);};
        const outbound=isCancelled("outbound"),back=isCancelled("return");
        for(const leg of ["outbound","return"]){
          const cancelled=isCancelled(leg),button=buttons[leg];
          button.textContent=fields[leg][cancelled?1:0];button.className=cancelled?"primary":"danger";
          button.disabled=!valid||!editable(leg);
        }
        // Avoid an ambiguous undo that would restore a leg that was already cancelled.
        buttons.both.hidden=outbound!==back;
        buttons.both.textContent=fields.both[outbound&&back?1:0];
        buttons.both.className=outbound&&back?"primary":"danger";
        buttons.both.disabled=!valid||!editable("outbound")||!editable("return");
        hint.textContent=t("Du kan endre hver avreise separat før dens planlagte klimastart. Datoen gjelder utreisen, også når returen er neste dag.","Each departure can be changed before its scheduled climate start. The date refers to the outbound trip, even for next-day returns.");
      };
      selected.oninput=sync;selected.onchange=sync;sync();
    }else if(activity.weekdays?.length){
      const upcoming=(profile.management_departures||[]).filter(row=>row.uid===activity.uid&&row.recurrence_id);
      const label=add("label",t("Dato for enkeltforekomst","Occurrence date"),group);label.className="field";
      const selected=add("input",undefined,label);selected.type="date";selected.min=today;selected.required=true;
      selected.value=occurrence?.recurrence_id||upcoming.find(row=>row.editable)?.recurrence_id||"";
      const hint=add("small","",group);hint.className="muted";
      const b=actionButton("",()=>{if(selected.reportValidity())execute((activity.cancelled_dates||[]).includes(selected.value)?"restore":"cancel",selected.value);});
      const sync=()=>{
        const cancelled=(activity.cancelled_dates||[]).includes(selected.value);
        const known=upcoming.find(row=>row.recurrence_id===selected.value);
        const weekday=selected.value?((new Date(selected.value+"T12:00:00Z").getUTCDay()+6)%7)+1:0;
        const valid=selected.value&&selected.value>=today&&activity.weekdays.includes(weekday)&&(!activity.end_date||selected.value<=activity.end_date);
        b.className=cancelled?"primary":"danger";b.textContent=cancelled?t("Angre avlysning","Undo cancellation"):t("Avlys denne forekomsten","Cancel this occurrence");
        b.disabled=!valid||!!(known&&!known.editable);
        hint.textContent=known&&!known.editable?t("Forekomsten kan ikke endres etter planlagt klimastart.","Occurrence cannot be changed after scheduled climate start."):cancelled?t("Denne datoen er avlyst.","This date is cancelled."):t("Velg en dato i serien. VCS kontrollerer dato og klimastart ved lagring.","Select a date in the series. VCS validates the date and climate start when saving.");
      };
      selected.oninput=sync;selected.onchange=sync;sync();
    }
    if(activity.weekdays?.length){
      if(paused){
        add("p",t("Pauset til og med ","Paused through ")+dateOnly(this._hass,activity.paused_until),group).className="muted";
        actionButton(t("Avslutt pause","End pause"),()=>execute("resume"));
      }else{
        const label=add("label",t("Pause serien til og med","Pause series through"),group);label.className="field";
        const day=add("input",undefined,label);day.type="date";day.min=today;day.value=today;day.required=true;
        actionButton(t("Sett serien på pause","Pause series"),()=>{if(day.reportValidity())execute("pause",day.value);}).className="primary";
      }
    }
    const recurring=!!activity.weekdays?.length;
    const enabled=activity.enabled!==false;
    actionButton(enabled?(recurring?t("Deaktiver serien","Disable series"):paired?t("Deaktiver begge reiser","Disable both departures"):t("Deaktiver avreisen","Disable departure")):(recurring?t("Reaktiver serien","Enable series"):paired?t("Aktiver begge reiser","Enable both departures"):t("Reaktiver avreisen","Enable departure")),()=>execute(enabled?"disable":"enable")).className=enabled?"danger":"primary";
    add("small",t("Endringene gjelder planlegging. En pågående klimasesjon stoppes ikke av disse valgene.","Changes affect scheduling. These actions do not stop an ongoing climate session."),group).className="muted";
    const deleteLabel=recurring?t("Slett hele serien","Delete entire series"):paired?t("Slett begge reiser","Delete both departures"):t("Slett aktivitet","Delete activity");
    actionButton(deleteLabel,()=>{if(this.busy||this.waiting)return;dialog.close();this.confirmDelete(activity,profile,t);}).className="danger";
    const footer=add("div");footer.className="actions";
    const close=actionButton(t("Lukk","Close"),()=>dialog.close(),footer);close.autofocus=true;
    dialog.addEventListener("cancel",e=>{if(this.busy)e.preventDefault();});
    dialog.addEventListener("close",()=>dialog.remove(),{once:true});
    this.shadowRoot.append(dialog);dialog.showModal();close.focus();
  }
  clearUndo(){
    clearTimeout(this.undoTimer);this.undoNotice=null;
    this.shadowRoot?.querySelector(".undo-notice")?.remove();
  }
  offerUndo(profile,activity,day,t,leg="both"){
    this.undoNotice={profileId:profile.vehicle_id,uid:activity.uid,day,leg,paired:!!activity.return_time,message:this.controlMessage("cancel",day,activity,t,leg)};
    this.undoTimer=setTimeout(()=>this.clearUndo(),12000);
  }
  async undoCancellation(notice,t){
    if(this.busy||this.waiting||this.undoNotice!==notice)return;
    this.busy=true;this.clearUndo();
    try{
      await this._hass.callWS({type:D+"/control_activity",vehicle_id:notice.profileId,uid:notice.uid,action:"restore",day:notice.day,...(notice.paired?{leg:notice.leg}:{})});
      this.notify(t("Avlysningen for ","Cancellation for ")+dateOnly(this._hass,notice.day)+t(" er opphevet."," removed."));
      this.pendingRender=true;await this.refresh(true);
    }catch(e){this.notify(t("Kunne ikke angre avlysningen: ","Could not undo cancellation: ")+(e.message||String(e)));}
    finally{this.busy=false;this.scheduleRefresh(1000);}
  }
  notify(message){
    // HA owns the toast outside the card's shadow root and rerender lifecycle.
    this.dispatchEvent(new CustomEvent("hass-notification",{detail:{message},bubbles:true,composed:true}));
  }
  controlMessage(action,day,activity,t,leg="both"){
    const date=dateOnly(this._hass,day);
    const messages={
      cancel:t("Forekomsten "+date+" er avlyst.","Occurrence "+date+" cancelled."),
      restore:t("Avlysningen for "+date+" er opphevet.","Cancellation for "+date+" removed."),
      pause:t("Serien er pauset til og med "+date+".","Series paused through "+date+"."),
      resume:t("Pausen er avsluttet.","Pause ended."),
      disable:t("Aktiviteten er deaktivert.","Activity disabled."),
      enable:t("Aktiviteten er reaktivert.","Activity enabled.")
    };
    const scope=activity.return_time&&["cancel","restore"].includes(action)?(leg==="outbound"?t("Utreise","Outbound"):leg==="return"?t("Retur","Return"):t("Begge reiser","Both departures"))+" · ":"";
    return activity.summary+": "+scope+messages[action];
  }
  renderError(){const n=this.shadowRoot.querySelector(".error");if(n)n.textContent=this.error||"";}
  render(){
    const root=this.shadowRoot;if(!root)return;root.replaceChildren();
    const el=(tag,text,parent)=>{const n=document.createElement(tag);if(text!==undefined)n.textContent=text;if(parent)parent.append(n);return n;};
    const nb=/^(nb|nn|no)(-|$)/.test(displayLocale(this._hass)||"");const t=(a,b)=>nb?a:b;
    const button=(label,parent,fn,cls="")=>{const b=el("button",label,parent);b.className=cls;b.onclick=fn;return b;};
    const style=el("style",`:host{display:block}ha-card{display:block;box-sizing:border-box;width:100%;min-width:0;padding:16px;container-type:inline-size} [hidden]{display:none!important}.roundtrip-fields{grid-column:1/-1;display:grid;grid-template-columns:repeat(auto-fit,minmax(130px,1fr));gap:12px}.roundtrip-fields input,.roundtrip-fields select{min-width:0;width:100%}.activity-controls{display:flex;align-items:center;gap:4px;flex-shrink:0;flex-wrap:nowrap}.activity-controls button,.departure .activity-controls .menu{height:44px;min-height:44px;min-width:44px;box-sizing:border-box;display:inline-flex;align-items:center;justify-content:center}.inactive-toggle{display:block;margin-top:12px;min-height:44px;color:var(--secondary-text-color)}.inactive-group{border:1px solid var(--divider-color);border-radius:12px;padding:0 10px;margin-top:8px}.inactive-group .departure:last-child{border-bottom:0}.undo-notice{display:flex;align-items:center;flex-wrap:wrap;gap:8px;padding:10px;margin:8px 0;border:1px solid var(--divider-color);border-radius:12px;background:var(--secondary-background-color,var(--card-background-color))}.undo-notice span{flex:1;min-width:100px;overflow-wrap:anywhere}.undo-notice button{min-height:44px}.departure.history-row{display:block;overflow-wrap:anywhere}.history-row summary{cursor:pointer;min-height:44px;padding:8px 0}.history-row summary strong{display:block}.history-details{padding:4px 0 8px}.edit-icon{display:none;--mdc-icon-size:20px}.edit-action{display:inline-flex;align-items:center;justify-content:center}@container (max-width:420px){.edit-label{display:none}.edit-icon{display:inline-block}.activity-controls{gap:2px}.departure{gap:8px}}h2{font-size:19px;margin:0 0 12px}h3{font-size:16px;margin:12px 0}p{margin:8px 0}.tabs,.toolbar,.actions{display:flex;gap:8px;flex-wrap:wrap;align-items:center}.tabs{border-bottom:1px solid var(--divider-color);padding-bottom:10px}.tabs button.selected,.primary{background:var(--primary-color);color:var(--text-primary-color,#fff);border-color:transparent}button,input,select{font:inherit;color:var(--primary-text-color);background:var(--card-background-color);border:1px solid var(--divider-color);padding:8px;border-radius:8px;box-sizing:border-box}button{cursor:pointer}button:disabled{opacity:.5;cursor:default}section{margin:14px 0}.muted{color:var(--secondary-text-color);font-size:13px}.departure{display:flex;justify-content:space-between;gap:12px;padding:10px 0;border-bottom:1px solid var(--divider-color)}.next{font-size:24px;font-weight:600}.scroll{overflow:auto}table{border-collapse:collapse;width:100%}th,td{padding:8px;border-bottom:1px solid var(--divider-color);text-align:left}td:not(:first-child),th:not(:first-child){text-align:center}input[type=checkbox]{width:18px;height:18px;accent-color:var(--primary-color)}.fields{display:grid;grid-template-columns:repeat(auto-fit,minmax(130px,1fr));gap:12px}label.field{display:flex;flex-direction:column;gap:5px}label.check{display:inline-flex;align-items:center;gap:6px;margin:5px 10px 5px 0}.error{color:var(--error-color);white-space:pre-wrap}.panel{border:1px solid var(--divider-color);border-radius:12px;padding:12px;margin:12px 0}.actions{margin-top:12px}.danger{color:var(--error-color)}dialog{width:min(420px,calc(100vw - 48px));box-sizing:border-box;border:1px solid var(--divider-color);border-radius:18px;padding:24px;background:var(--card-background-color);color:var(--primary-text-color);box-shadow:0 12px 40px #0006}dialog{max-height:calc(100dvh - 32px);overflow:auto}.control-options{display:flex;flex-direction:column;gap:8px}.control-options button{text-align:center;min-height:44px;border-radius:999px;font-weight:500;padding:10px 16px;color:var(--primary-color);border:1px solid var(--primary-color)}.control-options button.primary{color:var(--text-primary-color,#fff);border-color:transparent}.control-options button.danger{color:var(--error-color);border-color:var(--error-color)}.control-options input{width:100%;min-width:0}.departure>div:first-child{min-width:0;overflow-wrap:anywhere}.departure .menu{align-self:center;min-width:40px;min-height:40px;flex-shrink:0}.suppressed{text-decoration:line-through;color:var(--secondary-text-color)}dialog::backdrop{background:#0009}dialog .actions{justify-content:flex-end}.destructive{background:var(--error-color,#b91c1c);color:white;border-color:transparent}`,root);
    const card=el("ha-card",undefined,root);el("h2","Vehicle Climate Scheduler",card);
    el("div","VCS "+VERSION,card).className="muted";
    const tabs=el("div",undefined,card);tabs.className="tabs";
    for(const [key,name] of [["overview",t("Avreiser","Departures")],["activities",t("Aktiviteter","Activities")],["holidays",t("Helligdager","Holidays")],["simulation",t("Historikk","History")]])button(name,tabs,()=>{this.tab=key;this.profileEditing=false;this.editor=null;this.render();},this.tab===key?"selected":"");
    button("↻",tabs,()=>this.refresh(true)).setAttribute("aria-label",t("Oppdater","Refresh"));
    el("p",this.waiting?t("Venter på integrasjonen. Prøver igjen automatisk…","Waiting for integration. Retrying automatically…"):this.error||"",card).className=this.waiting?"muted":"error"; if(this.waiting&&this.failures>=4)el("p",this.error,card).className="muted";
    if(!this.data){el("p",t("Laster…","Loading…"),card);return;} if(this.waiting){el("p",t("Viser ingen utdaterte innstillinger mens tilkoblingen gjenopprettes.","Settings are hidden until the connection is restored."),card);return;}
    if(this.data.version!==VERSION){
      el("p",t("Frontend og integrasjon har ulik versjon. Oppdater nettleseren. Frontend: ","Frontend and integration versions differ. Refresh the browser. Frontend: ")+VERSION+" · "+t("Integrasjon: ","Integration: ")+(this.data.version||t("ukjent","unknown")),card).className="error";
      return;
    }
    if(["manual","duplicate","error"].includes(this.data.frontend_status))el("p",t("Automatisk ressursregistrering krever kontroll i HA. Status: ","Automatic resource registration requires attention in HA. Status: ")+this.data.frontend_status,card).className="muted";
    if(this.undoNotice){
      const notice=this.undoNotice;
      const banner=el("div",undefined,card);banner.className="undo-notice";banner.setAttribute("role","status");
      el("span",notice.message,banner);
      const undo=button(t("Angre","Undo"),banner,()=>this.undoCancellation(notice,t),"primary");undo.disabled=!!(this.busy||this.waiting);
      button("×",banner,()=>this.clearUndo()).setAttribute("aria-label",t("Lukk melding","Dismiss message"));
    }
    const profiles=this.data.profiles;
    const format=(iso,p)=>dateTime(this._hass,iso,p.timezone);
    if(this.tab==="overview"){
      el("p",t("Planlagte avreiser · Kontroller styringsmodus i Innstillinger → Enheter og tjenester → Vehicle Climate Scheduler","Scheduled departures · Check dispatch mode in Settings → Devices & services → Vehicle Climate Scheduler"),card).className="muted";
      for(const p of profiles){const sec=el("section",undefined,card);el("h3",p.name,sec);
        const all=p.management_departures||p.next_departures;
        const expanded=this.expandedProfiles.has(p.vehicle_id);
        const active=all.filter(o=>(o.status||"scheduled")==="scheduled");
        const inactive=all.filter(o=>(o.status||"scheduled")!=="scheduled");
        const rows=overviewRows(active,expanded);
        if(!rows.length)el("p",t("Ingen planlagte avreiser","No planned departures"),sec).className="muted";
        let first=true;
        const renderDeparture=(o,parent)=>{
          const row=el("div",undefined,parent);row.className="departure";
          const left=el("div",undefined,row);
          const status=o.status||"scheduled";
          const suppressed=status!=="scheduled";
          el("div",format(o.departure,p),left).className=suppressed?"suppressed":first?"next":"";
          if(!suppressed)first=false;
          el("div",o.summary,left);
          const statusLabel={cancelled:t("Avlyst","Cancelled"),disabled:t("Deaktivert","Disabled"),paused:t("Pauset","Paused")}[status];
          if(statusLabel)el("div",statusLabel,left).className="muted";
          const activity=p.events.find(e=>e.uid===o.uid);
          if(activity){const menu=button("⋮",row,()=>this.activityDialog(activity,p,t,o),"menu");menu.setAttribute("aria-label",t("Administrer avreise: ","Manage departure: ")+o.summary);}
        };
        for(const o of rows)renderDeparture(o,sec);
        const actions=el("div",undefined,sec);actions.className="actions";
        if(active.length>overviewRows(active,false).length)button(expanded?t("Vis færre avreiser","Show fewer departures"):t("Vis flere avreiser","Show more departures"),actions,()=>{if(expanded)this.expandedProfiles.delete(p.vehicle_id);else this.expandedProfiles.add(p.vehicle_id);this.render();}).setAttribute("aria-expanded",String(expanded));
        button(t("Administrer aktiviteter","Manage activities"),actions,()=>{this.vehicle=p.vehicle_id;this.tab="activities";this.render();});
        if(inactive.length){
          const open=this.expandedInactive.has(p.vehicle_id);
          const toggle=button((open?t("Skjul inaktive avreiser","Hide inactive departures"):t("Vis inaktive avreiser","Show inactive departures"))+" ("+inactive.length+")",sec,()=>{if(open)this.expandedInactive.delete(p.vehicle_id);else this.expandedInactive.add(p.vehicle_id);this.render();},"inactive-toggle");
          toggle.setAttribute("aria-expanded",String(open));
          if(open){const group=el("div",undefined,sec);group.className="inactive-group";for(const o of inactive)renderDeparture(o,group);}
        }
      }return;
    }
    if(this.tab==="simulation"){
      el("p",t("Fysisk styring sender ekte kommandoer når aktivert i Bilinnstillinger. Simulering og adaptertest sender ingen kommandoer.","Physical scheduling sends real commands when enabled in Vehicle settings. Simulation and adapter preview send no commands."),card).className="muted";
      for(const p of profiles){
        const sec=el("section",undefined,card);sec.className="panel";el("h3",p.name,sec);
        const enabled=!!p.simulation_enabled;
        const state=p.simulation_state||{status:"disabled"};
        const statusLabels={disabled:t("Simulering av","Simulation off"),idle:t("Ingen planlagte avreiser","No scheduled departures"),waiting:t("Avventer klimastart","Waiting for climate start"),running:t("Simulert klimatisering pågår","Simulated climate running"),completed:t("Ingen flere planlagte starter","No further scheduled starts")};
        const status=el("strong",p.mode==="live"?(p.safety_inhibited===true?t("Fysisk styring sperret – intern sikkerhetssperre","Physical scheduling inhibited – native safety control"):p.start_permitted!==true?t("Fysisk styring sperret eller ubekreftet","Physical scheduling blocked or unconfirmed"):t("Fysisk kalenderstyring klar","Physical scheduling ready")):p.mode==="preview"?t("Adaptertest aktiv","Adapter preview active"):(statusLabels[state.status]||state.status),sec);
        if(state.status==="running")status.style.color="var(--success-color,#219653)";
        if(state.summary){el("p",state.summary+" · "+state.temperature+" °C",sec);el("div",t("Klimastart: ","Climate start: ")+format(state.planned_start,p),sec);el("div",t("Avreise: ","Departure: ")+format(state.departure,p),sec);}
        if(state.status==="running"){el("p",state.remaining_minutes+" "+t("minutter gjenstår","minutes remaining"),sec);const progress=el("progress",undefined,sec);progress.max=state.minutes;progress.value=Math.max(0,state.minutes-state.remaining_minutes);progress.style.width="100%";}
        el("p",p.mode==="preview"?t("Adaptertest aktiv – ingen kommandoer sendes","Adapter preview active – no commands sent"):t("Styringsmodus endres i Innstillinger → Enheter og tjenester → Vehicle Climate Scheduler.","Change operating mode in Settings → Devices & services → Vehicle Climate Scheduler."),sec).className="muted";
        if(!(p.simulation_log||[]).length)el("p",t("Ingen klimahendelser registrert","No climate events recorded"),sec).className="muted";
        for(const log of p.simulation_log||[]){const row=el("details",undefined,sec);row.className="departure history-row";const historyKey=JSON.stringify([p.vehicle_id,log.uid,log.planned_start,log.recorded_at]);row.open=this.expandedHistory.has(historyKey);row.ontoggle=()=>{if(!row.isConnected)return;if(row.open)this.expandedHistory.add(historyKey);else this.expandedHistory.delete(historyKey);};const summary=el("summary",undefined,row);el("strong",log.summary,summary);el("div",format(log.planned_start,p)+" · "+log.temperature+" °C · "+log.minutes+" min",summary).className="muted";const info=el("div",undefined,row);info.className="history-details";el("div",t("Planlagt start: ","Planned start: ")+format(log.planned_start,p),info);el("div",t("Registrert: ","Recorded: ")+format(log.recorded_at,p),info);const skipped=log.status==="skipped_conflict";const dispatchLabels={live_running:t("Klimatisering rapportert aktiv","Climate reported active"),live_stop_pending:t("Stoppforsøk registrert","Stop attempt recorded"),stop_reported_off:t("Klimatisering rapportert avslått","Climate reported off"),already_off:t("Allerede avslått","Already off"),live_already_off:t("Allerede avslått","Already off"),live_released:t("Automatisk stopp frafalt – kontroller bilen","Automatic stop relinquished – check vehicle"),live_recovery_manual:t("Omstart – kontroller bilen manuelt","Restart – check vehicle manually"),live_stop_uncertain:t("Usikkert stoppresultat – ingen gjentakelse","Uncertain stop – no retry"),live_skipped_guard:log.error_code?t("Utelatt – sikkerhetssperre","Skipped – safety guard"):t("Utelatt – sikkerhetsbetingelse eller varighet","Skipped – safety condition or duration"),live_skipped_ambient:t("Utelatt – temperaturregel","Skipped – temperature policy"),live_skipped_duration:t("Utelatt – varighet utenfor 10–30 minutter","Skipped – duration outside 10–30 minutes"),live_skipped_window:t("Utelatt – oppstartsvindu passert","Skipped – start window missed"),climate_reported_active:t("HA rapporterer klimamodus aktiv – fysisk kontroll nødvendig","HA reports active climate mode – physical verification required"),adapter_preview:t("Adaptertest godkjent – ingen kommando sendt","Adapter preview passed – no command sent"),preview_failed:t("Adaptertest feilet","Adapter preview failed"),climate_returned:t("Klimahandling returnert – bilstatus ubekreftet","Climate action returned – vehicle unconfirmed"),dispatch_pending:log.live_run?t("Oppstart registrert – venter på bekreftelse","Start recorded – awaiting confirmation"):t("Forsøk lagret – resultat ukjent","Attempt saved – result unknown"),script_returned:t("HA-handling returnert – bilstatus ubekreftet","HA action returned – vehicle unconfirmed"),dispatch_uncertain:t("Usikkert resultat – ingen gjentakelse","Uncertain result – no retry"),skipped_before_arming:t("Utelatt – før aktivering","Skipped – before arming"),skipped_expired:t("Utelatt – avreise passert","Skipped – departure expired")};const status=el("strong",dispatchLabels[log.status]|| (skipped?t("Utelatt – overlappende aktivitet","Skipped – overlapping activity"):new Date(log.departure)<=new Date()?t("Fullført (simulert)","Completed (simulated)"):t("Simulert start","Simulated start")),summary);for(const [key,label] of [["start_confirmed_at",t("Oppstart bekreftet: ","Start confirmed: ")],["stop_requested_at",t("Stoppkommando: ","Stop requested: ")],["stop_confirmed_at",t("Stopp bekreftet: ","Stop confirmed: ")]])if(log[key])el("div",label+format(log[key],p),info);if(log.ambient_reason){const reasonLabels={ambient_disabled:t("Ingen temperaturbegrensning – kalenderen styrer","No temperature restriction – calendar controls"),ambient_needed:t("Temperaturforskjellen overstiger toleransen","Temperature difference exceeds tolerance"),ambient_within_tolerance:t("Innenfor temperaturtoleransen","Within temperature tolerance"),ambient_override:t("Temperaturregelen overstyrt","Temperature policy overridden"),ambient_unavailable:t("Temperaturkilde utilgjengelig","Temperature source unavailable"),ambient_invalid_policy:t("Ugyldig temperaturregel","Invalid temperature policy")};el("div",reasonLabels[log.ambient_reason]||log.ambient_reason,info);const modes={fixed:t("Fast temperaturkilde","Fixed temperature source"),zone:t("Temperaturkilde for HA-sone","HA zone temperature source"),met:t("MET – prognose ved bilens posisjon","MET – forecast at vehicle location")};if(modes[log.ambient_source_mode])el("div",t("Temperaturgrunnlag: ","Temperature basis: ")+modes[log.ambient_source_mode],info).className="muted";const sourceLabels={forecast_estimate:t("Prognose, ikke målt kupétemperatur","Forecast, not measured cabin temperature"),forecast_stale:t("Værprognosen er for gammel","Weather forecast is stale"),forecast_unavailable:t("Ingen gyldig værprognose ved klimastart","No valid forecast at climate start"),forecast_not_authorized:t("Eksternt væroppslag er ikke godkjent for denne bilen","External weather lookup not authorized for this vehicle"),forecast_cache_full:t("Værmellomlageret har nådd kapasitetsgrensen","Weather cache capacity reached"),ambient_stale:t("Temperaturdata er for gamle","Temperature report is stale"),ambient_zone_unmapped:t("Ingen temperaturkilde for bilens sone","No temperature source mapped to vehicle zone"),ambient_zone_ambiguous:t("Flere tilordnede soner overlapper","Multiple mapped zones overlap"),location_tracker_unresolved:t("Bilens posisjonsentitet kan ikke identifiseres entydig","Vehicle tracker cannot be uniquely identified"),location_unavailable:t("Bilens posisjon er utilgjengelig","Vehicle location unavailable"),location_stale:t("Posisjonsdata er for gamle","Location report is stale"),location_not_gps:t("GPS-posisjon mangler","GPS position unavailable"),location_invalid_coordinates:t("Ugyldig GPS-posisjon","Invalid GPS position"),ambient_invalid_temperature:t("Ugyldig temperaturverdi eller enhet","Invalid temperature or unit"),ambient_invalid_source:t("Ugyldig temperaturkilde","Invalid temperature source"),ambient_unavailable:t("Temperaturkilden er utilgjengelig","Temperature source unavailable"),ambient_invalid_mapping:t("Ugyldig sonetilknytning","Invalid zone mapping"),ambient_invalid_mode:t("Ugyldig temperaturmodus","Invalid temperature mode")};if(sourceLabels[log.ambient_source_reason])el("div",sourceLabels[log.ambient_source_reason],info).className="muted";if(Number.isFinite(log.ambient_celsius))el("div",(log.ambient_source_mode==="met"?t("Prognosert utetemperatur: ","Forecast outdoor temperature: "):t("Rapportert utetemperatur: ","Reported outdoor temperature: "))+log.ambient_celsius.toFixed(1)+" °C · "+t("Mål: ","Target: ")+log.temperature+" °C"+(Number.isFinite(log.ambient_tolerance_celsius)?" · "+t("Toleranse: ","Tolerance: ")+log.ambient_tolerance_celsius+" °C":"")+(Number.isFinite(log.ambient_difference_celsius)?" · "+t("Forskjell: ","Difference: ")+log.ambient_difference_celsius.toFixed(1)+" °C":""),info).className="muted";}if(log.reported_state)el("div",t("Rapportert klimamodus: ","Reported climate mode: ")+log.reported_state,info);for(const step of log.command_steps||[])el("div",step.action+" · "+({returned:t("Returnert","Returned"),timeout:t("Tidsavbrudd","Timeout"),error:t("Feil","Error"),pending:t("Uavklart","Pending")}[step.status]||step.status)+" · "+(step.elapsed_seconds??"?")+" s",info).className="muted";if(log.error){const reasons={"Safety guard or authorization changed; manual control retained":t("Sikkerhetssperre eller autorisasjon endret. Kontroller bilen manuelt.","Safety guard or authorization changed; manual control retained"),"Climate continuity changed; manual control retained":t("Klimastatus endret. Kontroller bilen manuelt.","Climate continuity changed; manual control retained"),"Stop window missed; manual control retained":t("Tidsvindu for stopp passert. Kontroller bilen manuelt.","Stop window missed; manual control retained"),"Start returned but session continuity not confirmed; manual check required":t("Oppstart returnerte, men sammenhengende klimastatus er ubekreftet. Kontroller bilen.","Start returned but session continuity not confirmed; manual check required")};el("div",reasons[log.error]||log.error,info);}for(const action of log.action_plan||[])el("div",action.action+" → "+action.data.entity_id+" · "+(action.data.temperature??action.data.hvac_mode),info).className="muted";if(skipped)status.style.color="var(--warning-color,#e59b27)";}
      }return;
    }
    if(this.tab==="holidays"){
      el("p",t("Valgene gjelder permanent, også kommende år. Året endrer bare viste datoer.","Choices apply permanently, including future years. Year only changes displayed dates."),card).className="muted";
      const bar=el("div",undefined,card);bar.className="toolbar";el("span",t("Vis datoer for","Show dates for"),bar);
      const year=el("input",undefined,bar);year.type="number";year.min=1900;year.max=2200;year.value=this.year;year.onchange=()=>{this.year=Number(year.value);this.refresh(true);};
      const scroll=el("div",undefined,card);scroll.className="scroll";const table=el("table",undefined,scroll),head=el("tr",undefined,table);el("th",t("Helligdag","Holiday"),head);
      for(const p of profiles)el("th",p.name,head);
      for(const h of this.data.holidays){const row=el("tr",undefined,table);el("td",(nb?labels[h.id]:h.id.replaceAll("_"," "))+" · "+dateOnly(this._hass,h.date),row);
        for(const p of profiles){const cell=el("td",undefined,row),i=el("input",undefined,cell);i.type="checkbox";i.checked=!p.ignored_holidays.includes(h.id);i.setAttribute("aria-label",p.name+" "+h.id);i.onchange=()=>{const active=i.checked;i.checked=!active;this.write({type:D+"/holiday",vehicle_id:p.vehicle_id,holiday_id:h.id,active});};}}
      el("p",t("Avkrysset = helligdagsregelen gjelder. Ikke avkrysset = ordinær dag.","Checked = holiday rule applies. Unchecked = ordinary day."),card).className="muted";return;
    }
    const select=el("select",undefined,card);for(const p of profiles){const o=el("option",p.name,select);o.value=p.vehicle_id;}select.value=profiles.some(p=>p.vehicle_id===this.vehicle)?this.vehicle:(profiles[0]?.vehicle_id||"");this.vehicle=select.value;select.onchange=()=>{this.vehicle=select.value;this.editor=null;this.render();};
    const p=profiles.find(p=>p.vehicle_id===this.vehicle);if(!p)return;
    if(!this.editor){button(t("+ Ny aktivitet","+ New activity"),card,async()=>{if(this.busy)return;this.busy=true;try{const defaults=await this._hass.callWS({type:D+"/planning_defaults",vehicle_id:p.vehicle_id});if(this.vehicle!==p.vehicle_id||this.tab!=="activities")return;this.editor={start:defaults.departure,minutes:defaults.minutes,automatic:true};this.error="";this.render();}catch(err){this.error=err.message||String(err);this.renderError();}finally{this.busy=false;}},"primary");
      for(const e of p.events){const row=el("div",undefined,card);row.className="departure";const info=el("div",undefined,row);el("strong",e.summary,info);if(e.return_time)el("div",t("Tur og retur","Round trip")+" · "+e.return_time.slice(0,5)+(e.return_day_offset===1?t(" neste dag"," next day"):""),info).className="muted";el("div",format(e.start,p)+" · "+(e.weekdays?.length?t("Ukentlig","Weekly"):t("Én gang","Once"))+" · "+(e.temperature??21)+" °C / "+(e.minutes??30)+" min"+(e.enabled===false?t(" · Inaktiv"," · Disabled"):""),info).className="muted";const controls=el("div",undefined,row);controls.className="activity-controls";const edit=button("",controls,()=>{this.editor=e;this.render();},"edit-action");edit.setAttribute("aria-label",t("Rediger aktivitet: ","Edit activity: ")+e.summary);edit.title=t("Rediger","Edit");el("span",t("Rediger","Edit"),edit).className="edit-label";const editIcon=el("ha-icon",undefined,edit);editIcon.setAttribute("icon","mdi:pencil");editIcon.className="edit-icon";editIcon.setAttribute("aria-hidden","true");const menu=button("⋮",controls,()=>this.activityDialog(e,p,t),"menu");menu.setAttribute("aria-label",t("Administrer aktivitet: ","Manage activity: ")+e.summary);if(e.paused_until)el("div",t("Pause til og med ","Pause through ")+dateOnly(this._hass,e.paused_until),info).className="muted";
      }return;}
    const e=this.editor, panel=el("section",undefined,card);panel.className="panel";el("h3",e.uid?t("Rediger aktivitet","Edit activity"):t("Ny aktivitet","New activity"),panel);
    const fields=el("div",undefined,panel);fields.className="fields";
    const field=(name,type,value,parent=fields)=>{const l=el("label",name,parent);l.className="field";const i=el("input",undefined,l);i.type=type;i.value=value??"";return i;};
    const localParts=(value)=>Object.fromEntries(new Intl.DateTimeFormat("en-CA",{timeZone:p.timezone,year:"numeric",month:"2-digit",day:"2-digit",hour:"2-digit",minute:"2-digit",hourCycle:"h23",calendar:"gregory",numberingSystem:"latn"}).formatToParts(new Date(value)).map(x=>[x.type,x.value]));
    const parts=localParts(e.start||new Date());
    const name=field(t("Navn (valgfritt)","Name (optional)"),"text",e.summary||"");name.placeholder=t("Planlagt avreise","Planned departure");
    const date=field(t("Startdato","Start date"),"date",e.draft_date??(parts.year+"-"+parts.month+"-"+parts.day));
    const time=field(t("Avreise","Departure"),"time",e.draft_time??(e.start?parts.hour+":"+parts.minute:""));
    const returnLabel=el("label",undefined,fields);returnLabel.className="check";
    const addReturn=el("input",undefined,returnLabel);addReturn.type="checkbox";addReturn.checked=!!e.return_time;
    el("span",t("Legg til retur","Add return"),returnLabel);
    const returnFields=el("div",undefined,fields);returnFields.className="roundtrip-fields";
    const returnTime=field(t("Avreise for retur","Return departure"),"time",(e.return_time||"").slice(0,5),returnFields);
    const returnDayLabel=el("label",t("Returdato","Return day"),returnFields);returnDayLabel.className="field";
    const returnDay=el("select",undefined,returnDayLabel);
    for(const [value,label] of [["0",t("Samme dag","Same day")],["1",t("Neste dag","Next day")]]){const option=el("option",label,returnDay);option.value=value;}
    returnDay.value=String(e.return_day_offset??0);
    const shared=el("small",t("Begge reisene bruker samme innstillinger. Helligdagsregelen følger utreisedatoen.","Both departures share the same settings. Holiday rules follow the outbound date."),returnFields);shared.className="muted";shared.style.gridColumn="1/-1";
    const returnVisibility=()=>{returnFields.hidden=!addReturn.checked;returnTime.required=addReturn.checked;returnTime.disabled=!addReturn.checked;returnDay.disabled=!addReturn.checked;};
    returnVisibility();
    const invalidReturn=()=>addReturn.checked&&(!returnTime.value||(!Number(returnDay.value)&&returnTime.value<=time.value));
    const returnPayload=()=>({return_time:addReturn.checked?returnTime.value:"",return_day_offset:addReturn.checked?Number(returnDay.value):0});
    const limits=p.temperature_limits||{min:16,max:30,step:.5};
    const defaultTemp=limits.min+Math.max(0,Math.min(Math.round((limits.max-limits.min)/limits.step),Math.round((21-limits.min)/limits.step)))*limits.step;
    const temp=field(t("Temperatur °C","Temperature °C"),"number",e.temperature??p.default_temperature??Number(defaultTemp.toFixed(6)));temp.min=limits.min;temp.max=limits.max;temp.step=limits.step;temp.required=true;el("small",t("Tillatt: ","Allowed: ")+limits.min+"–"+limits.max+" °C · "+limits.step,temp.parentElement).className="muted";
    const minutes=field(t("Minutter før avreise","Minutes before departure"),"number",e.minutes??p.default_minutes??30);const durationLimits=p.duration_limits;minutes.min=durationLimits?.min??1;minutes.max=durationLimits?.max??120;minutes.step=1;minutes.required=true;el("small",durationLimits?t("Tillatt: ","Allowed: ")+minutes.min+"–"+minutes.max+" min":t("Fysisk adapter ikke støttet","Physical adapter unsupported"),minutes.parentElement).className="muted";
    const check=(label,parent,value)=>{const l=el("label",undefined,parent);l.className="check";const i=el("input",undefined,l);i.type="checkbox";i.checked=value;el("span",label,l);return i;};
    const enabled=check(t("Aktiv","Enabled"),panel,e.enabled!==false);
    if(e.return_time&&!e.weekdays?.length){
      const anchor=parts.year+"-"+parts.month+"-"+parts.day;
      if((e.cancelled_dates||[]).includes(anchor)||(e.cancelled_outbound_dates||[]).includes(anchor)){
        const removalWarning=el("small",t("Hvis returen fjernes, forblir den avlyste utreisen deaktivert. Reaktiver den separat ved behov.","Removing the return leaves the cancelled outbound disabled. Enable it separately if needed."),panel);
        removalWarning.className="muted";
        const syncRemovalWarning=()=>{removalWarning.hidden=addReturn.checked;};
        addReturn.addEventListener("change",syncRemovalWarning);syncRemovalWarning();
      }
    }
    const repeat=check(t("Gjentas ukentlig","Repeat weekly"),panel,!!e.weekdays?.length);
    const rec=el("div",undefined,panel),days=[];for(const [i,n] of (nb?["Man","Tir","Ons","Tor","Fre","Lør","Søn"]:["Mon","Tue","Wed","Thu","Fri","Sat","Sun"]).entries())days.push(check(n,rec,(e.weekdays||[]).includes(i+1)));
    const endLabel=el("label",t("Sluttdato (valgfri, inklusive)","End date (optional, inclusive)"),rec);endLabel.className="field";const end=el("input",undefined,endLabel);end.type="date";end.value=e.end_date||"";
    const ambientOverride=check(t("Klimatiser uavhengig av temperaturregelen","Precondition regardless of temperature policy"),panel,e.ambient_override===true);
    el("small",t("Overstyrer kun temperaturregelen, aldri sikkerhetssperrene.","Overrides the temperature policy only, never safety restrictions."),panel).className="muted";
    const policy=el("select",undefined,rec);for(const [v,n] of [["skip_all",t("Utelat helligdager","Skip holidays")],["include_all",t("Alle dager","All days")],["skip_except_selected",t("Utvalgte helligdager","Selected holidays")]]){const o=el("option",n,policy);o.value=v;}policy.value=e.holiday_policy||"skip_all";
    const exceptions=el("div",undefined,rec),allowed=[];for(const h of this.data.holidays)allowed.push([h.id,check(nb?labels[h.id]:h.id,exceptions,(e.allowed_holidays||[]).includes(h.id))]);
    const visibility=()=>{rec.hidden=!repeat.checked;exceptions.hidden=policy.value!=="skip_except_selected";};visibility();
    let automatic=!!e.automatic, generation=0, defaultPending=0, previewPending=false, saveButton;
    const syncSave=()=>{if(saveButton)saveButton.disabled=!!(defaultPending||previewPending);};
    const preview=el("p","",panel);preview.className="muted";preview.style.whiteSpace="pre-line";
    const explain=err=>({invalid_planning_duration:t("Varigheten er ikke tillatt for denne styringsmodusen.","Duration is not allowed in this operating mode."),departure_in_past:t("Avreisen er passert.","Departure is in the past."),start_too_early:t("Klimastart må ligge minst 60 sekunder frem i tid.","Climate start must be at least 60 seconds in the future."),no_future_occurrence:t("Ingen gyldige fremtidige forekomster.","No eligible future occurrences."),invalid_return_departure:t("Returtiden er ikke gyldig på valgt dato.","Return time is not valid on the selected date."),"Return must depart after outbound in local time":t("Returen må være etter utreisen.","Return must be after the outbound departure.")}[err.message]||err.message||String(err));
    const payload=()=>({vehicle_id:p.vehicle_id,uid:e.uid||"",start_date:date.value,departure_time:time.value,weekdays:repeat.checked?days.flatMap((d,i)=>d.checked?[i+1]:[]):[],end_date:repeat.checked?end.value:"",minutes:Number(minutes.value),holiday_policy:repeat.checked?policy.value:"skip_all",allowed_holidays:repeat.checked?allowed.filter(x=>x[1].checked).map(x=>x[0]):[],...returnPayload()});
    const updatePreview=async()=>{const token=++generation;if(!panel.isConnected)return;previewPending=true;syncSave();try{if(!date.value||!time.value||!minutes.checkValidity()||invalidReturn()||(repeat.checked&&!payload().weekdays.length)){preview.textContent=invalidReturn()?t("Velg en returtid etter utreisen, eller velg neste dag.","Choose a return time after outbound, or select next day."):t("Velg gyldig dato, tid, varighet og ukedager.","Choose valid date, time, duration and weekdays.");return;}const result=await this._hass.callWS({type:D+"/planning_preview",...payload()});if(token!==generation||!panel.isConnected)return;if(!result){preview.textContent=t("Aktiviteten forblir inaktiv.","The activity remains disabled.");return;}preview.textContent=(result.first_leg==="return"?t("Første avreise (retur): ","First departure (return): "):t("Første avreise: ","First departure: "))+format(result.departure,p)+" · "+t("Klimastart: ","Climate start: ")+format(result.planned_start,p)+(result.return_departure?"\n"+t("Retur: ","Return: ")+format(result.return_departure,p)+" · "+t("Klimastart: ","Climate start: ")+format(result.return_planned_start,p):"");}catch(err){if(token===generation&&panel.isConnected)preview.textContent=explain(err);}finally{if(token===generation){previewPending=false;syncSave();}}};
    const suggest=async()=>{if(!minutes.checkValidity())return;const token=++generation;defaultPending++;syncSave();try{const result=await this._hass.callWS({type:D+"/planning_defaults",vehicle_id:p.vehicle_id,minutes:Number(minutes.value)});if(token!==generation||!automatic||!panel.isConnected)return;date.value=result.start_date;time.value=result.departure_time;await updatePreview();}catch(err){if(token===generation&&panel.isConnected)preview.textContent=explain(err);}finally{defaultPending--;if(token===generation)previewPending=false;syncSave();}};
    date.oninput=time.oninput=()=>{automatic=false;updatePreview();};
    addReturn.onchange=()=>{returnVisibility();updatePreview();};
    returnTime.oninput=updatePreview;returnTime.onchange=updatePreview;returnDay.onchange=updatePreview;
    minutes.onchange=()=>{if(automatic&&!repeat.checked)suggest();else updatePreview();};
    repeat.onchange=()=>{automatic=false;if(repeat.checked&&!days.some(d=>d.checked)&&date.value){const weekday=new Date(date.value+"T12:00:00Z").getUTCDay();days[(weekday+6)%7].checked=true;}visibility();updatePreview();};
    policy.onchange=()=>{visibility();updatePreview();};end.onchange=updatePreview;for(const d of days)d.onchange=updatePreview;for(const [,d] of allowed)d.onchange=updatePreview;
    button(t("Foreslå tidligste avreise","Suggest earliest departure"),panel,()=>{automatic=true;suggest();});
    queueMicrotask(updatePreview);
    const actions=el("div",undefined,panel);actions.className="actions";
    saveButton=button(t("Lagre","Save"),actions,()=>{const weekdays=repeat.checked?days.flatMap((d,i)=>d.checked?[i+1]:[]):[];if(defaultPending||previewPending)return;const invalid=[[date,!date.value,t("Velg startdato.","Select a start date.")],[time,!time.value,t("Velg avreisetid.","Select departure time.")],[returnTime,invalidReturn(),t("Velg en returtid etter utreisen, eller velg neste dag.","Choose a return time after outbound, or select next day.")],[temp,!temp.checkValidity(),t("Temperaturen må være ","Temperature must be ")+limits.min+"–"+limits.max+" °C · "+t("trinn ","step ")+limits.step+" °C"],[minutes,!minutes.checkValidity(),t("Klimatiseringstid må være innenfor tillatt intervall.","Preconditioning duration must be within the allowed range.")],[days[0],repeat.checked&&!weekdays.length,t("Velg minst én ukedag.","Select at least one weekday.")],[end,repeat.checked&&end.value&&end.value<date.value,t("Sluttdato kan ikke være før startdato.","End date cannot precede start date.")]];for(const [field,bad,message] of invalid){field.removeAttribute("aria-invalid");field.style.borderColor="";}const problem=invalid.find(x=>x[1]);if(problem){problem[0].setAttribute("aria-invalid","true");problem[0].style.borderColor="var(--error-color)";problem[0].focus();this.error=problem[2];this.renderError();return;}this.write({type:D+"/save_departure",vehicle_id:p.vehicle_id,uid:e.uid||"",summary:name.value.trim()||t("Planlagt avreise","Planned departure"),start_date:date.value,departure_time:time.value,weekdays,end_date:repeat.checked?end.value:"",temperature:Number(temp.value),minutes:Number(minutes.value),enabled:enabled.checked,ambient_override:ambientOverride.checked,holiday_policy:repeat.checked?policy.value:"skip_all",allowed_holidays:repeat.checked?allowed.filter(x=>x[1].checked).map(x=>x[0]):[],...returnPayload()},explain);},"primary");syncSave();
    button(t("Avbryt","Cancel"),actions,()=>{this.editor=null;this.render();});
    if(e.uid)button(t("Dupliser aktivitet","Duplicate activity"),actions,()=>{
      if(this.busy||defaultPending||previewPending)return;
      if(!date.value||!time.value||!minutes.checkValidity()||!temp.checkValidity()||invalidReturn()){
        this.error=t("Kontroller dato, tid, temperatur og varighet før du dupliserer.","Check date, time, temperature and duration before duplicating.");
        this.renderError();return;
      }
      // Preserve the selected wall-clock values directly, without a browser timezone conversion.
      const draft={summary:(name.value.trim()||t("Planlagt avreise","Planned departure"))+t(" (kopi)"," (copy)"),
        start:e.start, draft_date:date.value,draft_time:time.value,
        temperature:Number(temp.value),minutes:Number(minutes.value),enabled:enabled.checked,ambient_override:ambientOverride.checked,
        weekdays:repeat.checked?days.flatMap((d,i)=>d.checked?[i+1]:[]):[],
        end_date:repeat.checked?end.value:"",
        holiday_policy:repeat.checked?policy.value:"skip_all",
        allowed_holidays:repeat.checked?allowed.filter(x=>x[1].checked).map(x=>x[0]):[],
        ...returnPayload(),automatic:false};
      // No original UID, creation metadata, cancellations or execution state.
      this.editor=draft;this.error="";this.render();
    });
    if(e.uid)button(t("Slett aktivitet","Delete activity"),actions,()=>this.confirmDelete(e,p,t),"danger");
  }
}
if(!customElements.get("vehicle-climate-scheduler-card"))customElements.define("vehicle-climate-scheduler-card",VehicleClimateSchedulerCard);
window.customCards=window.customCards||[];window.customCards.push({type:"vehicle-climate-scheduler-card",name:"Vehicle Climate Scheduler",description:"Departures, activities and holiday administration"});
