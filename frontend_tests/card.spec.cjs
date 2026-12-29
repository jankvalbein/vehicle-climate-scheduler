const {test,expect}=require("@playwright/test");
const path=require("node:path");
const cardPath=path.resolve(__dirname,"../custom_components/vehicle_climate_scheduler/vehicle-climate-scheduler-card.js");
const future=new Date(Date.now()+7*86400000);
const day=future.toISOString().slice(0,10);
const iso=day+"T12:00:00+00:00";
const uid="vehicle:weekly";
async function setup(page,width){
  await page.setViewportSize({width,height:800});
  await page.setContent('<style>body{margin:0;font:14px Arial;--primary-color:#0097bd;--primary-text-color:#222;--secondary-text-color:#555;--card-background-color:#fff;--divider-color:#bbb;--error-color:#b00020;--text-primary-color:white}ha-card{display:block}</style>');
  await page.addScriptTag({path:cardPath});
  await page.evaluate(({day,iso,uid})=>{
    const event={uid,summary:"En lang aktivitet for testing på smale skjermer",start:iso,weekdays:[1,2,3,4,5,6,7],enabled:true,temperature:23,minutes:20,cancelled_dates:[],paused_until:day};
    const row={uid,summary:event.summary,departure:iso,recurrence_id:day,editable:true,status:"paused"};
    const profile={vehicle_id:"vehicle",name:"Testbil",timezone:"Europe/Oslo",events:[event],next_departures:[row],management_departures:[row],ignored_holidays:[],vacations:[],simulation_log:[{uid,summary:event.summary,planned_start:iso,recorded_at:iso,departure:iso,status:"stop_reported_off",temperature:23,minutes:20,stop_confirmed_at:iso}],mode:"disabled"};
    window.requests=[];window.notices=[];window.rejectWrite=false;window.testProfile=profile;
    const card=document.createElement("vehicle-climate-scheduler-card");
    card.setConfig({});
    card.addEventListener("hass-notification",e=>window.notices.push(e.detail.message));
    card.hass={language:"nb",locale:{language:"nb",time_format:"24"},callWS:async req=>{
      if(req.type.endsWith("/snapshot"))return structuredClone({version:"0.1.19",frontend_status:"managed",profiles:window.testProfiles||[profile],holidays:[{id:"christmas_day",date:day}]});
      window.requests.push(req);
      if(window.rejectWrite)throw Error(window.writeError||"test rejected");
      if(req.type.endsWith("/planning_defaults"))return {departure:iso,start_date:day,departure_time:"14:00",minutes:20};
      if(req.type.endsWith("/planning_preview"))return {departure:iso,planned_start:iso,...(req.return_time?{return_departure:day+"T20:00:00+00:00",return_planned_start:day+"T19:40:00+00:00"}:{})};
      if(req.type.endsWith("/save_vacation")){
        const period={vacation_id:req.vacation_id||"holiday-1",name:req.name,start_date:req.start_date,end_date:req.end_date};
        profile.vacations=profile.vacations.filter(v=>v.vacation_id!==period.vacation_id).concat(period);
      }
      if(req.type.endsWith("/delete_vacation"))profile.vacations=profile.vacations.filter(v=>v.vacation_id!==req.vacation_id);
      if(req.type.endsWith("/delete_departure")){
        profile.events=profile.events.filter(item=>item.uid!==req.uid);
        profile.next_departures=profile.next_departures.filter(item=>item.uid!==req.uid);
        profile.management_departures=profile.management_departures.filter(item=>item.uid!==req.uid);
      }
      if(req.action==="cancel"||req.action==="restore"){
        if(event.return_time){
          for(const leg of req.leg==="both"?["outbound","return"]:[req.leg]){
            const key="cancelled_"+leg+"_dates";
            const dates=new Set(event[key]||[]);
            if(req.action==="cancel")dates.add(req.day);else dates.delete(req.day);
            event[key]=[...dates];
          }
          for(const item of profile.management_departures)item.status=(event["cancelled_"+item.leg+"_dates"]||[]).includes(item.recurrence_id)?"cancelled":"scheduled";
        }else{
          if(req.action==="cancel")event.cancelled_dates=[req.day];
          if(req.action==="restore")event.cancelled_dates=[];
          row.status=event.cancelled_dates.length?"cancelled":"paused";
        }
      }
      return {};
    }};
    document.body.append(card);
  },{day,iso,uid});
  await expect(page.getByRole("heading",{name:"Testbil"})).toBeVisible();
}
for(const width of [320,360,390,430,768,1440]){
  test("activity controls fit at "+width,async({page})=>{
    await setup(page,width);
    await page.getByRole("button",{name:"Aktiviteter",exact:true}).click();
    const controls=page.locator(".activity-controls");
    const edit=page.getByRole("button",{name:/Rediger aktivitet:/});
    const menu=page.getByRole("button",{name:/Administrer aktivitet:/});
    await expect(edit).toBeVisible();await expect(menu).toBeVisible();
    const a=await edit.boundingBox(),b=await menu.boundingBox();
    expect(Math.abs(a.y-b.y)).toBeLessThan(2);
    expect(a.width).toBeGreaterThanOrEqual(44);expect(b.width).toBeGreaterThanOrEqual(44);
    expect(a.height).toBeGreaterThanOrEqual(44);expect(b.height).toBeGreaterThanOrEqual(44);
    expect(b.x).toBeGreaterThanOrEqual(a.x+a.width);
    expect(await controls.evaluate(el=>el.scrollWidth<=el.clientWidth+1)).toBeTruthy();
    expect(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1)).toBeTruthy();
    if(width<=430)await expect(page.locator(".edit-label")).toBeHidden();
    else await expect(page.locator(".edit-label")).toBeVisible();
    await menu.click();
    await expect(page.getByRole("dialog")).toBeVisible();
    expect(await page.getByRole("dialog").evaluate(el=>el.scrollWidth<=el.clientWidth+1)).toBeTruthy();
    await expect(page.getByRole("dialog").getByText(/Pauset til og med/)).not.toContainText(day);
    await page.getByRole("button",{name:"Lukk",exact:true}).click();
  });
}
test("acknowledged cancellation and direct undo",async({page})=>{
  await setup(page,390);
  await page.getByRole("button",{name:/Vis inaktive avreiser/}).click();
  await page.getByRole("button",{name:/Administrer avreise:/}).click();
  await page.getByRole("button",{name:"Avlys denne forekomsten"}).click();
  await expect(page.locator(".undo-notice")).toBeVisible();
  await expect.poll(()=>page.evaluate(()=>window.notices.length)).toBe(1);
  await page.getByRole("button",{name:"Angre",exact:true}).click();
  await expect.poll(()=>page.evaluate(()=>window.requests.map(r=>r.action))).toEqual(["cancel","restore"]);
  await expect.poll(()=>page.evaluate(()=>window.notices.length)).toBe(2);
});
test("rejected cancellation does not report success",async({page})=>{
  await setup(page,390);
  await page.evaluate(()=>window.rejectWrite=true);
  await page.getByRole("button",{name:/Vis inaktive avreiser/}).click();
  await page.getByRole("button",{name:/Administrer avreise:/}).click();
  await page.getByRole("button",{name:"Avlys denne forekomsten"}).click();
  await expect(page.getByRole("alert")).toHaveText("test rejected");
  expect(await page.evaluate(()=>window.notices.length)).toBe(0);
  await expect(page.locator(".undo-notice")).toHaveCount(0);
});
test("known backend validation error is localized without reporting success",async({page})=>{
  await setup(page,390);
  await page.evaluate(()=>{window.rejectWrite=true;window.writeError="Invalid occurrence date";});
  await page.getByRole("button",{name:/Vis inaktive avreiser/}).click();
  await page.getByRole("button",{name:/Administrer avreise:/}).click();
  await page.getByRole("button",{name:"Avlys denne forekomsten"}).click();
  await expect(page.getByRole("alert")).toHaveText("Ugyldig dato for enkeltforekomst.");
  expect(await page.evaluate(()=>window.notices.length)).toBe(0);
  await expect(page.locator(".undo-notice")).toHaveCount(0);
});
test("history outcome stays visible and details expand",async({page})=>{
  await setup(page,320);
  await page.getByRole("button",{name:"Historikk",exact:true}).click();
  await expect(page.getByText("Klimatisering rapportert avslått")).toBeVisible();
  await expect(page.getByText(/Stopp bekreftet:/)).toBeHidden();
  await page.locator(".history-row summary").click();
  await expect(page.getByText(/Stopp bekreftet:/)).toBeVisible();
  const summary=await page.locator(".history-row summary").boundingBox();
  const details=await page.locator(".history-details").boundingBox();
  expect(details.y).toBeGreaterThanOrEqual(summary.y+summary.height-1);
  expect(details.width).toBeGreaterThanOrEqual(summary.width-1);
});

test("history distinguishes a confirmed climate session from stop-only and uncertain outcomes",async({page})=>{
  await setup(page,320);
  await page.evaluate(async()=>{
    const p=window.testProfile;
    const base=p.simulation_log[0];
    p.simulation_log=[
      {...base,uid:"vehicle:complete",summary:"Confirmed session",start_confirmed_at:base.recorded_at,stop_requested_at:base.recorded_at,reported_state:"off",ambient_reason:"ambient_needed"},
      {...base,uid:"vehicle:stop-only",summary:"Stop only"},
      {...base,uid:"vehicle:uncertain",summary:"Uncertain session",status:"live_stop_uncertain",start_confirmed_at:base.recorded_at,stop_confirmed_at:undefined}
    ];
    await document.querySelector("vehicle-climate-scheduler-card").refresh(true);
  });
  await page.getByRole("button",{name:"Historikk",exact:true}).click();
  const rows=page.locator(".history-row");
  await expect(rows).toHaveCount(3);
  const complete=rows.filter({hasText:"Confirmed session"});
  const stopOnly=rows.filter({hasText:"Stop only"});
  const uncertain=rows.filter({hasText:"Uncertain session"});
  await expect(complete.getByText("Oppstart og stopp rapportert bekreftet",{exact:true})).toBeVisible();
  await expect(stopOnly.getByText("Klimatisering rapportert avslått",{exact:true})).toBeVisible();
  await expect(uncertain.getByText("Oppstart og stopp rapportert bekreftet",{exact:true})).toHaveCount(0);
  await complete.locator("summary").click();
  await expect(complete.getByText(/Oppstart bekreftet:/)).toBeVisible();
  await expect(complete.getByText(/Stopp bekreftet:/)).toBeVisible();
  await expect(complete.getByText("Temperaturregel: klimatisering tillatt (utenfor toleransen)",{exact:true})).toBeVisible();
  await expect(complete.getByText("Sist rapporterte klimamodus: off",{exact:true})).toBeVisible();
});

test("inactive departures do not mask later active occurrence of the same series",async({page})=>{
  await setup(page,390);
  await page.evaluate(()=>{
    const p=window.testProfile;
    const base=p.management_departures[0];
    base.status="cancelled";
    const next=new Date(Date.parse(base.departure)+86400000).toISOString();
    p.management_departures.push({...base,departure:next,recurrence_id:next.slice(0,10),status:"scheduled"});
    const card=document.querySelector("vehicle-climate-scheduler-card");
    card.refresh(true);
  });
  await expect(page.locator(".next")).toHaveCount(1);
  await expect(page.locator(".inactive-group")).toHaveCount(0);
  await expect(page.getByRole("button",{name:"Vis inaktive avreiser (1)"})).toBeVisible();
  await expect(page.getByRole("button",{name:/Administrer avreise:/})).toHaveCount(1);
  await page.getByRole("button",{name:"Vis inaktive avreiser (1)"}).click();
  await expect(page.locator(".inactive-group")).toBeVisible();
  await expect(page.locator(".inactive-group").getByText("Avlyst",{exact:true})).toBeVisible();
  await expect(page.locator(".next")).toHaveCount(1);
  await page.getByRole("button",{name:"Skjul inaktive avreiser (1)"}).click();
  await expect(page.locator(".inactive-group")).toHaveCount(0);
});

test("date order and clock format follow HA preferences without changing departure zone",async({page})=>{
  await setup(page,390);
  await page.getByRole("button",{name:/Vis inaktive avreiser/}).click();
  const display=page.locator(".inactive-group .suppressed").first();
  const preferences=async(locale)=>{
    await page.evaluate(locale=>{
      const card=document.querySelector("vehicle-climate-scheduler-card");
      card.hass={...card._hass,locale:{...card._hass.locale,...locale}};
    },locale);
  };
  const [year,month,date]=day.split("-").map(Number);
  await preferences({language:"en-US",date_format:"DMY",time_format:"24"});
  await expect(display).toHaveText(new RegExp(date+"/"+month+"/"+year+" · 1[34]:00"));
  await preferences({date_format:"MDY",time_format:"12"});
  await expect(display).toHaveText(new RegExp(month+"/"+date+"/"+year+" · [12]:00 PM"));
  await preferences({date_format:"YMD",time_format:"24"});
  await expect(display).toHaveText(new RegExp(year+"/"+month+"/"+date+" · 1[34]:00"));
  await preferences({date_format:"custom",date_format_custom:"DD-MM-YYYY"});
  await expect(display).toContainText(day.split("-").reverse().join("-"));
  await preferences({date_format_custom:"invalid"});
  await expect(display).toHaveText(new RegExp(month+"/"+date+"/"+year+" · 1[34]:00"));
  await preferences({date_format:"system",time_format:"system"});
  const expected=await page.evaluate(iso=>{
    const date=new Date(iso);
    const zone="Europe/Oslo";
    const formattedDate=new Intl.DateTimeFormat(undefined,{timeZone:zone,year:"numeric",month:"numeric",day:"numeric"}).format(date);
    const twelve=new Intl.DateTimeFormat(undefined,{hour:"numeric"}).resolvedOptions().hour12;
    const time=new Intl.DateTimeFormat("en-US",{timeZone:zone,hour:twelve?"numeric":"2-digit",minute:"2-digit",hourCycle:twelve?"h12":"h23"}).format(date);
    return formattedDate+" · "+time;
  },iso);
  await expect(display).toHaveText(expected);
});
test("calendar-only dates do not shift with vehicle time zone",async({page})=>{
  await setup(page,390);
  await page.evaluate(()=>{
    const card=document.querySelector("vehicle-climate-scheduler-card");
    window.testProfile.timezone="Pacific/Honolulu";
    card.data.profiles[0].timezone="Pacific/Honolulu";
    card.hass={...card._hass,locale:{...card._hass.locale,date_format:"custom",date_format_custom:"YYYY/MM/DD"}};
  });
  await page.getByRole("button",{name:"Helligdager",exact:true}).click();
  await expect(page.getByText(day.replaceAll("-","/"),{exact:false})).toBeVisible();
});

test("24-hour morning departure uses a leading zero",async({page})=>{
  await setup(page,390);
  await page.evaluate(()=>{
    window.testProfile.management_departures[0].departure=window.testProfile.management_departures[0].departure.replace(/T\d\d:/,"T05:");
    document.querySelector("vehicle-climate-scheduler-card").refresh(true);
  });
  await page.getByRole("button",{name:/Vis inaktive avreiser/}).click();
  await expect(page.locator(".inactive-group .suppressed").first()).toContainText(/ · 0[67]:00/);
});

async function makeRoundTrip(page,{recurring=true,returnCancelled=false}={}){
  await page.evaluate(({recurring,returnCancelled})=>{
    const p=window.testProfile,event=p.events[0],row=p.management_departures[0];
    event.return_time="20:15:00";event.return_day_offset=0;event.paused_until=null;
    event.weekdays=recurring?[1,2,3,4,5,6,7]:[];
    event.cancelled_return_dates=returnCancelled?[row.recurrence_id]:[];
    row.leg="outbound";row.activity_summary=event.summary;row.summary=event.summary+" · Utreise";row.status="scheduled";
    const back={...row,leg:"return",summary:event.summary+" · Retur",departure:new Date(Date.parse(row.departure)+6*3600000).toISOString(),status:returnCancelled?"cancelled":"scheduled"};
    p.management_departures.push(back);
    document.querySelector("vehicle-climate-scheduler-card").refresh(true);
  },{recurring,returnCancelled});
}
test("round-trip editor sends optional return time and explicit next-day offset",async({page})=>{
  await setup(page,390);
  await page.getByRole("button",{name:"Aktiviteter",exact:true}).click();
  await page.getByRole("button",{name:"+ Ny aktivitet"}).click();
  const toggle=page.getByLabel("Legg til retur");
  const back=page.getByLabel("Avreise for retur");
  await expect(toggle).not.toBeChecked();
  await expect(back).toBeHidden();
  await toggle.check();
  await expect(back).toBeVisible();
  await page.getByLabel("Avreise",{exact:true}).fill("18:28");
  await back.fill("01:15");
  await expect(page.getByText("Velg en returtid etter utreisen, eller velg neste dag.").first()).toBeVisible();
  await page.getByRole("button",{name:"Lagre",exact:true}).click();
  expect(await page.evaluate(()=>window.requests.filter(r=>r.type.endsWith("/save_departure")).length)).toBe(0);
  await page.getByLabel("Returdato").selectOption("1");
  await expect(page.getByText(/Retur: .*Klimastart:/)).toBeVisible();
  await page.getByRole("button",{name:"Lagre",exact:true}).click();
  await expect.poll(()=>page.evaluate(()=>window.requests.filter(r=>r.type.endsWith("/save_departure")).at(-1))).toMatchObject({departure_time:"18:28",return_time:"01:15",return_day_offset:1});
});
test("round-trip overview shows both legs and independent cancellation and undo",async({page})=>{
  await setup(page,320);
  await makeRoundTrip(page);
  await expect(page.getByRole("button",{name:/Administrer avreise: .*Utreise/})).toBeVisible();
  await expect(page.getByRole("button",{name:/Administrer avreise: .*Retur/})).toBeVisible();
  await page.getByRole("button",{name:/Administrer avreise: .*Retur/}).click();
  await expect(page.getByRole("button",{name:"Avlys begge reiser"})).toBeVisible();
  await expect(page.getByRole("dialog").evaluate(el=>el.scrollWidth<=el.clientWidth+1)).toBeTruthy();
  await page.getByRole("button",{name:"Avlys retur",exact:true}).click();
  await expect(page.locator(".undo-notice")).toBeVisible();
  await expect(page.getByRole("button",{name:/Administrer avreise: .*Utreise/})).toBeVisible();
  await page.getByRole("button",{name:"Angre",exact:true}).click();
  await expect.poll(()=>page.evaluate(()=>window.requests.filter(r=>r.action).map(r=>[r.action,r.leg]))).toEqual([["cancel","return"],["restore","return"]]);
  await expect(page.getByRole("button",{name:/Administrer avreise: .*Retur/})).toBeVisible();
});
test("mixed cancellation never offers an ambiguous undo and single round trip is editable",async({page})=>{
  await setup(page,390);
  await makeRoundTrip(page,{recurring:false,returnCancelled:true});
  await expect(page.getByRole("button",{name:/Vis inaktive avreiser/})).toBeVisible();
  await page.getByRole("button",{name:/Vis inaktive avreiser/}).click();
  await page.getByRole("button",{name:/Administrer avreise: .*Retur/}).click();
  await expect(page.getByRole("button",{name:"Reaktiver retur"})).toBeVisible();
  await expect(page.getByRole("button",{name:"Avlys utreise"})).toBeVisible();
  await expect(page.getByRole("button",{name:"Avlys begge reiser"})).toBeHidden();
  await page.getByRole("button",{name:"Reaktiver retur"}).click();
  await expect.poll(()=>page.evaluate(()=>window.requests.filter(r=>r.action).at(-1))).toMatchObject({action:"restore",leg:"return"});
});
test("duplicate copies return settings without original UID",async({page})=>{
  await setup(page,390);await makeRoundTrip(page);
  await expect(page.getByRole("button",{name:/Administrer avreise: .*Retur/})).toBeVisible();
  await page.getByRole("button",{name:"Aktiviteter",exact:true}).click();
  await page.getByRole("button",{name:/Rediger aktivitet:/}).click();
  await expect(page.getByLabel("Legg til retur")).toBeChecked();
  await expect(page.getByLabel("Avreise for retur")).toHaveValue("20:15");
  await page.getByRole("button",{name:"Dupliser aktivitet"}).click();
  await expect(page.getByLabel("Avreise for retur")).toHaveValue("20:15");
  await page.getByRole("button",{name:"Lagre",exact:true}).click();
  await expect.poll(()=>page.evaluate(()=>window.requests.filter(r=>r.type.endsWith("/save_departure")).at(-1))).toMatchObject({uid:"",return_time:"20:15",return_day_offset:0});
});

test("cancel both and undo restores both departures without duplicate activities",async({page})=>{
  await setup(page,390);
  await makeRoundTrip(page);
  await expect(page.getByRole("button",{name:/Administrer avreise: .*Retur/})).toBeVisible();
  await page.getByRole("button",{name:/Administrer avreise: .*Utreise/}).click();
  await page.getByRole("button",{name:"Avlys begge reiser"}).click();
  await expect(page.locator(".undo-notice")).toBeVisible();
  await expect(page.getByRole("button",{name:"Vis inaktive avreiser (2)"})).toBeVisible();
  await page.getByRole("button",{name:"Angre",exact:true}).click();
  await expect.poll(()=>page.evaluate(()=>window.requests.filter(r=>r.action).map(r=>[r.action,r.leg]))).toEqual([["cancel","both"],["restore","both"]]);
  await expect(page.getByRole("button",{name:/Administrer avreise: .*Utreise/})).toBeVisible();
  await expect(page.getByRole("button",{name:/Administrer avreise: .*Retur/})).toBeVisible();
  expect(await page.evaluate(()=>window.testProfile.events.length)).toBe(1);
});

test("permanent removal of disabled round-trip series requires explicit scope and confirmation",async({page})=>{
  await setup(page,390);
  await makeRoundTrip(page);
  await page.evaluate(()=>{
    const p=window.testProfile;
    p.events[0].enabled=false;
    for(const row of p.management_departures)row.status="disabled";
    document.querySelector("vehicle-climate-scheduler-card").refresh(true);
  });
  await page.getByRole("button",{name:/Vis inaktive avreiser/}).click();
  await page.getByRole("button",{name:/Administrer avreise: .*Retur/}).click();
  await page.getByRole("button",{name:"Slett hele serien",exact:true}).click();
  await expect(page.getByRole("dialog",{name:"Slette aktivitet?"})).toBeVisible();
  await expect(page.getByText(/Hele serien og alle planlagte forekomster slettes/)).toBeVisible();
  await expect(page.getByText(/Sletting kan ikke angres/)).toBeVisible();
  await page.getByRole("button",{name:"Avbryt",exact:true}).click();
  expect(await page.evaluate(()=>window.requests)).toHaveLength(0);
  await page.getByRole("button",{name:/Administrer avreise: .*Retur/}).click();
  await page.getByRole("button",{name:"Slett hele serien",exact:true}).click();
  await page.getByRole("button",{name:"Slett hele serien",exact:true}).click();
  await expect(page.getByText("Ingen planlagte avreiser",{exact:true})).toBeVisible();
  await expect(page.getByRole("button",{name:/Vis inaktive avreiser|Skjul inaktive avreiser/})).toHaveCount(0);
  expect(await page.evaluate(()=>window.requests)).toEqual([{type:"vehicle_climate_scheduler/delete_departure",vehicle_id:"vehicle",uid:"vehicle:weekly"}]);
  await page.getByRole("button",{name:"Historikk",exact:true}).click();
  await expect(page.getByText("Klimatisering rapportert avslått")).toBeVisible();
});

test("per-user language follows HA locale, regional variants and English fallback without changing activity names",async({page})=>{
  await setup(page,390);
  const changeLanguage=async(language)=>page.evaluate(language=>{
    const card=document.querySelector("vehicle-climate-scheduler-card");
    card.hass={...card._hass,locale:{...card._hass.locale,language}};
  },language);
  await expect(page.getByRole("button",{name:"Avreiser",exact:true})).toBeVisible();
  for(const language of ["en-GB","nl-NL","invalid_locale!"]){
    await changeLanguage(language);
    await expect(page.getByRole("button",{name:"Departures",exact:true})).toBeVisible();
    await page.getByRole("button",{name:"Activities",exact:true}).click();
    await expect(page.getByText("En lang aktivitet for testing på smale skjermer",{exact:true})).toBeVisible();
    await page.getByRole("button",{name:"Holidays",exact:true}).click();
    await expect(page.getByText(/Christmas Day/)).toBeVisible();
    await page.getByRole("button",{name:"Departures",exact:true}).click();
  }
  for(const language of ["NB_no","nn-NO","no"]){
    await changeLanguage(language);
    await expect(page.getByRole("button",{name:"Avreiser",exact:true})).toBeVisible();
  }
  await page.getByRole("button",{name:/Vis inaktive avreiser/}).click();
  await page.getByRole("button",{name:/Administrer avreise:/}).click();
  await page.getByRole("button",{name:"Avlys denne forekomsten",exact:true}).click();
  await expect(page.locator(".undo-notice")).toContainText(/Forekomsten .* er avlyst\./);
});

for(const language of [
  {locale:"sv-SE",departures:"Avresor",activities:"Aktiviteter",manage:/Hantera aktivitet:/,deleteSeries:"Ta bort hela serien",confirm:"Ta bort aktivitet?",close:"Stäng",history:"Historik",climateOff:"Klimatisering rapporterad avstängd",holidays:"Helgdagar",christmas:/Juldagen/},
  {locale:"da-DK",departures:"Afgange",activities:"Aktiviteter",manage:/Administrer aktivitet:/,deleteSeries:"Slet hele serien",confirm:"Slet aktivitet?",close:"Luk",history:"Historik",climateOff:"Klimatisering rapporteret slået fra",holidays:"Helligdage",christmas:/Juledag/},
  {locale:"de-DE",departures:"Abfahrten",activities:"Aktivitäten",manage:/Aktivität verwalten:/,deleteSeries:"Gesamte Serie löschen",confirm:"Aktivität löschen?",close:"Schließen",history:"Verlauf",climateOff:"Klimatisierung als ausgeschaltet gemeldet",holidays:"Feiertage",christmas:/Erster Weihnachtstag/},
  {locale:"fr-FR",departures:"Départs",activities:"Activités",manage:/Gérer l’activité :/,deleteSeries:"Supprimer toute la série",confirm:"Supprimer l’activité ?",close:"Fermer",history:"Historique",climateOff:"Climatisation signalée arrêtée",holidays:"Jours fériés",christmas:/Noël/},
  {locale:"es-ES",departures:"Salidas",activities:"Actividades",manage:/Gestionar actividad:/,deleteSeries:"Eliminar toda la serie",confirm:"¿Eliminar actividad?",close:"Cerrar",history:"Historial",climateOff:"Climatización notificada como apagada",holidays:"Festivos",christmas:/Navidad/},
  {locale:"it-IT",departures:"Partenze",activities:"Attività",manage:/Gestisci attività:/,deleteSeries:"Elimina l’intera serie",confirm:"Eliminare l’attività?",close:"Chiudi",history:"Cronologia",climateOff:"Climatizzazione segnalata spenta",holidays:"Festività",christmas:/Natale/}
]){
  test("localized management and safety status fit at 320px: "+language.locale,async({page})=>{
    await setup(page,320);
    await page.evaluate(locale=>{
      const card=document.querySelector("vehicle-climate-scheduler-card");
      card.hass={...card._hass,locale:{...card._hass.locale,language:locale}};
    },language.locale);
    await expect(page.getByRole("button",{name:language.departures,exact:true})).toBeVisible();
    await page.getByRole("button",{name:language.activities,exact:true}).click();
    await page.getByRole("button",{name:language.manage}).click();
    await expect(page.getByRole("dialog")).toBeVisible();
    expect(await page.getByRole("dialog").evaluate(el=>el.scrollWidth<=el.clientWidth+1)).toBeTruthy();
    await page.getByRole("button",{name:language.deleteSeries,exact:true}).click();
    await expect(page.getByRole("dialog",{name:language.confirm})).toBeVisible();
    expect(await page.getByRole("dialog").evaluate(el=>el.scrollWidth<=el.clientWidth+1)).toBeTruthy();
    await page.keyboard.press("Escape");
    await page.getByRole("button",{name:language.history,exact:true}).click();
    await expect(page.getByText(language.climateOff,{exact:true})).toBeVisible();
    await page.getByRole("button",{name:language.holidays,exact:true}).click();
    await expect(page.getByText(language.christmas)).toBeVisible();
    expect(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1)).toBeTruthy();
    expect(await page.evaluate(()=>window.requests)).toHaveLength(0);
  });
}

test("round-trip labels follow user's language without changing stored history or activity title",async({page})=>{
  await setup(page,390);
  await makeRoundTrip(page);
  await expect(page.getByRole("button",{name:/Administrer avreise: .*Retur/})).toBeVisible();
  await page.evaluate(()=>{
    const p=window.testProfile;
    p.simulation_log.push({...p.simulation_log[0],summary:p.events[0].summary+" · Retur",activity_summary:p.events[0].summary,leg:"return",recorded_at:new Date(Date.parse(p.simulation_log[0].recorded_at)+1000).toISOString()});
    p.simulation_log.push({...p.simulation_log[0],summary:"Legacy · Retur",recorded_at:new Date(Date.parse(p.simulation_log[0].recorded_at)+2000).toISOString()});
    const card=document.querySelector("vehicle-climate-scheduler-card");
    card.hass={...card._hass,locale:{...card._hass.locale,language:"de-DE"}};
    return card.refresh(true);
  });
  await expect(page.getByRole("button",{name:/Abfahrt verwalten: .*Hinfahrt/})).toBeVisible();
  await expect(page.getByRole("button",{name:/Abfahrt verwalten: .*Rückfahrt/})).toBeVisible();
  await page.getByRole("button",{name:"Verlauf",exact:true}).click();
  await expect(page.getByText("En lang aktivitet for testing på smale skjermer · Rückfahrt",{exact:true})).toBeVisible();
  await expect(page.getByText("Legacy · Retur",{exact:true})).toBeVisible();
  await page.evaluate(()=>{
    const card=document.querySelector("vehicle-climate-scheduler-card");
    card.hass={...card._hass,locale:{...card._hass.locale,language:"es-ES"}};
  });
  await expect(page.getByText("En lang aktivitet for testing på smale skjermer · Regreso",{exact:true})).toBeVisible();
  await expect(page.getByText("Legacy · Retur",{exact:true})).toBeVisible();
  expect(await page.evaluate(()=>window.testProfile.simulation_log[1].summary)).toContain("Retur");
  expect(await page.evaluate(()=>window.requests)).toHaveLength(0);
});


test("vacation CRUD and activity scope on mobile",async({page})=>{
  await setup(page,390);
  await page.getByRole("button",{name:"Ferier",exact:true}).click();
  await page.getByRole("button",{name:"Legg til ferie"}).click();
  const dialog=page.getByRole("dialog");
  await dialog.getByLabel("Ferienavn").fill("Fjelltur");
  await dialog.getByLabel("Startdato").fill(day);
  await dialog.getByLabel("Sluttdato (inkludert)").fill(day);
  await dialog.getByRole("button",{name:"Lagre",exact:true}).click();
  await expect(page.getByText("Fjelltur",{exact:true})).toBeVisible();
  await page.getByRole("button",{name:"Aktiviteter",exact:true}).click();
  await page.getByRole("button",{name:/Rediger aktivitet:/}).click();
  await page.getByRole("combobox",{name:"Feriebetingelse",exact:true}).selectOption("vacation_only");
  const period=page.getByRole("combobox",{name:"Ferier",exact:true});
  await expect(period).toBeVisible();
  await period.selectOption("holiday-1");
  await expect.poll(()=>page.evaluate(()=>window.requests.some(r=>r.type.endsWith("/planning_preview")&&r.vacation_scope==="vacation_only"&&r.vacation_id==="holiday-1"))).toBeTruthy();
  await page.getByRole("button",{name:"Lagre",exact:true}).click();
  await expect.poll(()=>page.evaluate(()=>window.requests.some(r=>r.type.endsWith("/save_departure")&&r.vacation_scope==="vacation_only"&&r.vacation_id==="holiday-1"))).toBeTruthy();
  await expect(page.getByRole("button",{name:"+ Ny aktivitet",exact:true})).toBeVisible();
  await expect.poll(()=>page.evaluate(()=>!document.querySelector("vehicle-climate-scheduler-card").busy)).toBeTruthy();
  await page.getByRole("button",{name:"Ferier",exact:true}).click();
  await page.getByRole("button",{name:"Slett ferie",exact:true}).click();
  await page.getByRole("dialog").getByRole("button",{name:"Avbryt",exact:true}).click();
  await expect(page.locator("dialog")).toHaveCount(0);
  await expect(page.getByText("Fjelltur",{exact:true})).toBeVisible();
  expect(await page.evaluate(()=>window.requests.filter(r=>r.type.endsWith("/delete_vacation")))).toHaveLength(0);
  await page.getByRole("button",{name:"Slett ferie",exact:true}).click();
  await page.getByRole("dialog").getByRole("button",{name:"Slett ferie",exact:true}).click();
  await expect(page.locator("dialog")).toHaveCount(0);
  await expect(page.getByText("Fjelltur",{exact:true})).toHaveCount(0);
  expect(await page.evaluate(()=>window.requests.filter(r=>r.type.endsWith("/delete_vacation")))).toEqual([{type:"vehicle_climate_scheduler/delete_vacation",vehicle_id:"vehicle",vacation_id:"holiday-1"}]);
});


test("holiday matrix and exception editor isolate profiles with different calendars",async({page})=>{
  await setup(page,430);
  await page.evaluate(async()=>{
    const p=window.testProfile;
    p.country="NO";p.holidays=[{id:"constitution_day",date:"2027-05-17",jurisdiction:"NO"}];
    p.holiday_choices=p.holidays;
    const german={...structuredClone(p),vehicle_id:"german",name:"Tysk bil",country:"DE",
      holidays:[{id:"DE:german_unity_day",date:"2027-10-03",jurisdiction:"DE",labels:{en:"German Unity Day",de:"Tag der Deutschen Einheit"}}]};
    german.holiday_choices=german.holidays;
    window.testProfiles=[p,german];
    await document.querySelector("vehicle-climate-scheduler-card").refresh(true);
  });
  await page.getByRole("button",{name:"Helligdager",exact:true}).click();
  await expect(page.getByRole("checkbox",{name:"Testbil constitution_day",exact:true})).toBeVisible();
  await expect(page.getByRole("checkbox",{name:"Tysk bil DE:german_unity_day",exact:true})).toBeVisible();
  await expect(page.getByRole("checkbox",{name:"Testbil DE:german_unity_day",exact:true})).toHaveCount(0);
  await expect(page.getByRole("checkbox",{name:"Tysk bil constitution_day",exact:true})).toHaveCount(0);
  await page.getByRole("checkbox",{name:"Tysk bil DE:german_unity_day",exact:true}).click();
  await expect.poll(()=>page.evaluate(()=>window.requests.some(r=>r.type.endsWith("/holiday")&&r.vehicle_id==="german"&&r.holiday_id==="DE:german_unity_day"&&r.active===false))).toBeTruthy();
});
