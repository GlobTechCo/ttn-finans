#!/usr/bin/env python3
import html
import datetime as dt, json, re, sys, urllib.request
from pathlib import Path
from zoneinfo import ZoneInfo

SOURCES = {
 'BEA': ('https://www.bea.gov/news/schedule/ics/online-calendar-subscription.ics', 'https://www.bea.gov/news/schedule'),
}
DEST=Path('data/market-calendar.json')
NOW=dt.datetime.now(dt.timezone.utc)

def parse(text, source, link):
    text=re.sub(r'\r?\n[ \t]', '', text)
    if 'BEGIN:VCALENDAR' not in text or 'END:VCALENDAR' not in text: raise ValueError('not an iCalendar')
    out=[]
    for chunk in text.split('BEGIN:VEVENT')[1:]:
        if 'END:VEVENT' not in chunk: raise ValueError('incomplete event')
        item={}
        for line in chunk.split('END:VEVENT')[0].splitlines():
            if ':' in line:
                key, value=line.split(':',1); item[key]=value
        title=item.get('SUMMARY','').replace('\\,',',').replace('\\;',';').replace('\\n',' ')
        if item.get('STATUS')=='CANCELLED' or not selected(title,source): continue
        if re.search(r'by state|by industry|county|regional',title,re.I): continue
        start=next(((k,v) for k,v in item.items() if k.split(';')[0]=='DTSTART'),None)
        if not start: continue
        key,value=start
        try:
            if value.endswith('Z'): date=dt.datetime.strptime(value,'%Y%m%dT%H%M%SZ').replace(tzinfo=dt.timezone.utc)
            elif re.search(r'TZID="?(?:America/New_York|US/Eastern|Eastern Standard Time)"?$',key): date=dt.datetime.strptime(value,'%Y%m%dT%H%M%S').replace(tzinfo=ZoneInfo('America/New_York')).astimezone(dt.timezone.utc)
            else: continue
        except ValueError: continue
        if date > NOW and date < NOW+dt.timedelta(days=180):
            out.append({'title':title,'time':date.isoformat().replace('+00:00','Z'),'source':source,'url':link})
    return out

FED_URL='https://www.federalreserve.gov/monetarypolicy/fomccalendars.htm'

def parse_fed(text):
    # Each year has a labeled panel; accept only explicit two-day scheduled meetings.
    headings=list(re.finditer(r'(20\d{2})\s+FOMC\s+Meetings', text, re.I))
    out=[]
    for i, heading in enumerate(headings):
        year=int(heading.group(1))
        if year not in (NOW.year, NOW.year+1): continue
        body=text[heading.end():headings[i+1].start() if i+1<len(headings) else len(text)]
        months=list(re.finditer(r'<div\b[^>]*class=["\'][^"\']*fomc-meeting__month[^"\']*["\'][^>]*>(.*?)</div>',body,re.I|re.S))
        for j,month in enumerate(months):
            block=body[month.end():months[j+1].start() if j+1<len(months) else len(body)]
            date_match=re.search(r'<div\b[^>]*class=["\'][^"\']*fomc-meeting__date[^"\']*["\'][^>]*>(.*?)</div>',block,re.I|re.S)
            if not date_match: continue
            label=re.sub(r'<[^>]+>','',month.group(1)).strip()
            days=re.sub(r'<[^>]+>','',date_match.group(1)).strip()
            m=re.fullmatch(r'(\d{1,2})\s*[-–]\s*(\d{1,2})\s*\*?',days)
            parts=[v.strip() for v in label.split('/')]
            if not m or len(parts)>2: continue
            def month_number(name):
                for fmt in ('%B','%b'):
                    try: return dt.datetime.strptime(name,fmt).month
                    except ValueError: pass
                raise ValueError('invalid month')
            try:
                first=month_number(parts[0]); last=month_number(parts[-1]); d1=int(m.group(1));d2=int(m.group(2))
                endyear=year+(1 if last<first else 0)
                start=dt.date(year,first,d1); end=dt.date(endyear,last,d2)
                if not 0 <= (end-start).days <= 2: continue
                cutoff=dt.datetime.combine(end,dt.time(23,59,59),ZoneInfo('America/New_York')).astimezone(dt.timezone.utc)
                if NOW < cutoff < NOW+dt.timedelta(days=370):
                    out.append({'title':'FOMC meeting','startDate':start.isoformat(),'endDate':end.isoformat(),'time':cutoff.isoformat().replace('+00:00','Z'),'source':'Federal Reserve','url':FED_URL})
            except ValueError: continue
    if not out: raise ValueError('No upcoming FOMC meetings could be validated')
    return out

ET = ZoneInfo('America/New_York')
BLS = 'https://www.bls.gov/schedule'
MONTH = NOW.astimezone(ET).date().replace(day=1)
MONTHS = [MONTH, (MONTH+dt.timedelta(days=32)).replace(day=1)]
MINUTES = 'FOMC Minutes'

def fetch(url):
    req=urllib.request.Request(url,headers={'User-Agent':'TTNFinanceCalendar/1.0'})
    with urllib.request.urlopen(req,timeout=12) as res:
        return res.read(3000000).decode('utf-8-sig')

def plain(text):
    return ' '.join(html.unescape(re.sub(r'<[^>]+>', ' ', text)).split())

def event(name, title, when, url):
    return dict(source=name,title=title,time=when.astimezone(dt.timezone.utc).isoformat().replace('+00:00','Z'),url=url)

def bls_page(text, url):
    events=[]
    for row in re.findall(r'<tr\b[^>]*>(.*?)</tr>',text,re.S|re.I):
        m=re.search(r'([A-Za-z]+ \d{1,2}, \d{4} \d{1,2}:\d\d [AP]M) (.+)',plain(row),re.I)
        if not m or not selected(m[2],'BLS'): continue
        when=dt.datetime.strptime(m[1],'%B %d, %Y %I:%M %p').replace(tzinfo=ET)
        if when>NOW: events.append(event('BLS',m[2],when,url))
    return events

def selected(title,source):
    if source=='BLS':
        return bool(re.match(r'^(?:the )?(?:consumer price index|employment situation|producer price index|job openings and labor turnover survey|JOLTS)\b',title,re.I)) and not re.search(r'\b(?:state|area|regional)\b',title,re.I)
    return bool(re.search(r'gross domestic product|\bGDP\b|personal income and outlays',title,re.I))

def bls_events():
    url=BLS+'/news_release/bls.ics'
    try:
        items=parse(fetch(url),'BLS',BLS+'/')
        if items: return items
    except Exception as exc: print('BLS calendar:',exc)
    items=[]
    for year in sorted({month.year for month in MONTHS}):
        url=f'{BLS}/{year}/home.htm'
        try: items.extend(bls_page(fetch(url),url))
        except Exception as exc: print(url,exc)
    if items: return items
    for month in MONTHS:
        url=BLS+month.strftime('/%Y/%m_sched_list.htm')
        try: items.extend(bls_page(fetch(url),url))
        except Exception as exc: print(url,exc)
    return items

def minutes_page(text,month,url):
    body=plain(text)
    if not re.search(r'FOMC Meetings|Board Meetings|Statistical Releases',body,re.I):
        raise ValueError('invalid Fed calendar')
    result=[]
    pattern=r'(\d{1,2}:\d{2})\s*([ap])\.?m\.?\s+FOMC Minutes\b(?:\s+Meeting of [A-Za-z]+\s+\d{1,2}\s*[-–]\s*(?:[A-Za-z]+\s+)?\d{1,2}(?:,? \d{4})?)?\s+(\d{1,2})\b'
    for m in re.finditer(pattern,body,re.I):
        time=dt.datetime.strptime(m[1]+' '+m[2].upper()+'M','%I:%M %p').time()
        when=dt.datetime.combine(month.replace(day=int(m[3])),time,ET)
        if when>NOW: result.append(event(MINUTES,'FOMC meeting minutes',when,url))
    if 'fomc minutes' in body.lower() and not re.search(pattern,body,re.I):
        raise ValueError('unrecognized minutes date')
    return result

def fed_minutes():
    items=[]
    for month in MONTHS:
        url='https://www.federalreserve.gov/newsevents/'+month.strftime('%Y-%B.htm')
        try: items.extend(minutes_page(fetch(url),month,url))
        except Exception as exc:
            if month==MONTH: raise
            print('Next Fed calendar unavailable:',exc)
    return items

def main():
    try: sources=json.loads(DEST.read_text())['sources']
    except (OSError,ValueError): sources={}
    success=0
    for name,fn in [('BEA',lambda:parse(fetch(SOURCES['BEA'][0]),'BEA',SOURCES['BEA'][1])),
                    ('Federal Reserve',lambda:parse_fed(fetch(FED_URL))),
                    ('BLS',bls_events),(MINUTES,fed_minutes)]:
        try:
            items=fn()
            if not items and name!=MINUTES: raise ValueError('no matching upcoming events')
            items=sorted({(e['time'],e['title']):e for e in items}.values(),key=lambda e:e['time'])
            sources[name]={'checkedAt':NOW.isoformat().replace('+00:00','Z'),'events':items}
            success+=1
            print(name,len(items),'events',[(e['title'],e['time']) for e in items[:4]])
        except Exception as exc: print('::notice::' if name=='BLS' else '::warning::',name,'unavailable:',str(exc),file=sys.stderr)
    # The published BLS annual schedule remains separate from live freshness checks.
    # Use it only during outages, never mark a cached date as newly verified.
    if 'BLS' not in sources or sources['BLS'].get('annual') or NOW-dt.datetime.fromisoformat(sources['BLS']['checkedAt'].replace('Z','+00:00'))>=dt.timedelta(hours=48):
        annual=json.loads((DEST.parent/'bls-schedule.json').read_text())
        events=[]
        for row in annual['releases']:
            when=dt.datetime.fromisoformat(row['eastern']).replace(tzinfo=ET)
            if NOW<when and selected(row['title'],'BLS'):
                events.append(event('BLS',row['title'],when,annual['url']))
        if events:
            sources['BLS']={'checkedAt':annual['verifiedAt'],'annual':True,'events':events}
            print('BLS annual schedule:',len(events),'future releases')
    if not success: raise SystemExit('All calendar sources failed; previous snapshot retained')
    DEST.parent.mkdir(parents=True,exist_ok=True)
    DEST.write_text(json.dumps({'sources':sources},indent=2)+'\n')
if __name__=='__main__': main()
