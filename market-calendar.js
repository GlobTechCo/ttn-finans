(() => {
  const target=document.getElementById('market-calendar-list');
  if(!target) return;
  const note=document.getElementById('market-calendar-status');
  const formatter=new Intl.DateTimeFormat('en-US',{timeZone:'America/New_York',month:'short',day:'numeric',hour:'numeric',minute:'2-digit',timeZoneName:'short'});
  const links={
    'BEA':'https://www.bea.gov/news/schedule',
    'BLS':'https://www.bls.gov/schedule/',
    'Federal Reserve':'https://www.federalreserve.gov/monetarypolicy/fomccalendars.htm',
    'FOMC Minutes':'https://www.federalreserve.gov/newsevents/calendar.htm'
  };
  function refresh(){
  fetch('https://raw.githubusercontent.com/GlobTechCo/ttn-finans/main/data/market-calendar.json',{cache:'no-store'})
    .then(r=>{if(!r.ok)throw Error('unavailable');return r.json()})
    .then(data=>{
      const now=Date.now(); const age=48*60*60*1000;
      const entries=Object.entries(data.sources||{}).filter(([name,s])=>Object.hasOwn(links,name)&&Number.isFinite(Date.parse(s.checkedAt))&&(now-Date.parse(s.checkedAt)<age||(name==='BLS'&&s.annual===true))&&now>=Date.parse(s.checkedAt)-300000);
      const events=entries.flatMap(([name,s])=>(s.events||[]).filter(e=>e.source===name&&typeof e.title==='string'&&e.title.length<250&&Date.parse(e.time)>now).map(e=>({...e,checkedAt:s.checkedAt}))).sort((a,b)=>Date.parse(a.time)-Date.parse(b.time)).slice(0,3);
      if(!events.length)throw Error('no current events');
      target.textContent='';
      for(const event of events){const li=document.createElement('li'),a=document.createElement('a'),time=document.createElement('time');a.href=links[event.source];
        if(event.source==='FOMC Minutes' && /^https:\/\/www\.federalreserve\.gov\/newsevents\/\d{4}-[A-Za-z]+\.htm$/.test(event.url)) a.href=event.url;
        if(event.source==='BLS') {
          const [year,month]=event.time.split('-');
          a.href=links.BLS+year+'/'+month+'_sched_list.htm';
        }
        a.target='_blank';a.rel='noopener noreferrer';a.textContent=event.title;time.dateTime=event.time;time.textContent=event.source==='Federal Reserve' && /^\d{4}-\d{2}-\d{2}$/.test(event.startDate||'') && /^\d{4}-\d{2}-\d{2}$/.test(event.endDate||'') ? new Intl.DateTimeFormat('en-US',{timeZone:'UTC',month:'short',day:'numeric',year:'numeric'}).formatRange(new Date(event.startDate+'T12:00:00Z'),new Date(event.endDate+'T12:00:00Z'))+' · Federal Reserve · Tentative' : formatter.format(new Date(event.time))+' · '+(event.source==='FOMC Minutes'?'Federal Reserve':event.source);li.append(a,document.createElement('br'),time);target.append(li)}
      const annual=data.sources.BLS?.annual===true;
      const oldest=Math.min(...entries.filter(([name])=>name!=='BLS'||!annual).map(([,s])=>Date.parse(s.checkedAt)));
      note.textContent=(Number.isFinite(oldest)?'Sources checked: '+formatter.format(new Date(oldest)):'')+
        (annual?(Number.isFinite(oldest)?' · ':'')+'BLS annual schedule verified '+new Intl.DateTimeFormat('en-US',{timeZone:'America/New_York',month:'short',day:'numeric',year:'numeric'}).format(new Date(data.sources.BLS.checkedAt)):'')+
        (entries.length<Object.keys(links).length?' · Partial coverage':'');
    }).catch(()=>{target.textContent='Calendar data is temporarily unavailable.';note.textContent='Check official schedules: ';for(const [label,url] of Object.entries(links)){const a=document.createElement('a');a.href=url;a.textContent=label;a.target='_blank';a.rel='noopener noreferrer';note.append(a,document.createTextNode('  '))}});
  }
  refresh();
  setInterval(() => { if (!document.hidden) refresh(); }, 300000);
  document.addEventListener("visibilitychange", () => { if (!document.hidden) refresh(); });
})();

