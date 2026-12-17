// Executes the real page script with DOM/fetch stand-ins; this is not a browser test.
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const vm = require('node:vm');

class Element {
  constructor(tag='div') {
    this.tagName=tag.toUpperCase();
    this.dataset={};
    this.children = [];
    this.value = '';
    this.disabled = false;
    this.listeners = {};
    this.text = '';
  }
  set textContent(value) { this.text = String(value); this.children = []; }
  get textContent() { return this.text + this.children.map(child => child.textContent).join(''); }
  set innerHTML(value) { throw new Error('Render untrusted output with textContent'); }
  replaceChildren(...children) { this.text = ''; this.children = children; }
  append(...children) { this.children.push(...children); }
  addEventListener(type, listener) { this.listeners[type] = listener; }
  setAttribute(name,value){ this[name]=value; }
  scrollIntoView(){}
}

async function main() {
  const page = fs.readFileSync(path.join(__dirname, '../app/page.html'), 'utf8');
  const script = page.match(/<script>([\s\S]*?)<\/script>/)[1];
  const elements = Object.fromEntries([
    'announcement-form', 'announcement', 'posted-date', 'submit-button',
    'status', 'draft-fields', 'missing-fields', 'uncertain-fields',
    'review','confirmed','save-status','save','room-note','reject','today','sample'
  ].map(id => [id, new Element()]));
  const announcement = '  <script>untrusted announcement</script>\nWorkshop  ';
  elements.announcement.value = announcement;
  elements['posted-date'].value = '2026-10-20';
  let respond;
  let reject;
  let posted;
  vm.runInNewContext(script, {
    location: {pathname:'/'},
    Option: class extends Element {constructor(text,value){super('option');this.value=value;this.text=text}},
    document: {
      getElementById: id => {
        assert.ok(elements[id], `Unexpected element ${id}`);
        return elements[id];
      },
      createElement: tag => {
        const node=new Element(tag);
        Object.defineProperty(node,'id',{set(value){elements[value]=node}});
        return node;
      }
    },
    fetch: (url, options) => {
      if(url==='/api/options')return Promise.resolve({ok:true,json:async()=>({kinds:['Workshop'],sigs:['SWITCH','8bit'],rooms:['ICSPACEPOST318B']})});
      assert.equal(url, '/draft');
      assert.equal(options.method, 'POST');
      assert.equal(options.headers['Content-Type'], 'application/json');
      posted = JSON.parse(options.body);
      return new Promise((resolve, rejectRequest) => { respond = resolve; reject = rejectRequest; });
    }
  });
  const submit = () => elements['announcement-form'].listeners.submit({ preventDefault() {} });
  const assertPreserved = () => {
    assert.equal(elements.announcement.value, announcement);
    assert.equal(elements['posted-date'].value, '2026-10-20');
    assert.equal(elements['submit-button'].disabled, false);
  };
  const draft = {
    title: '<img src=x onerror=alert(1)>', description: 'Join the workshop.',
    date: '2026-11-03', time: '18:00', location: 'ICSpace (POST 318B)', sigs: ['SWITCH', '8bit'],
    outside_hosts: [
      {name: 'Lab', url: 'https://lab.example', sort_order: 1, source_quote: 'hosted by Lab'},
      {name: 'Club', url: null, sort_order: 2, source_quote: 'with Club'}
    ],
    kind: 'Workshop', missing_fields: ['time'], uncertain_fields: [
      'date: The year 2026 is inferred from posted_date; confirm the event year.', 'Check the kind.', 'date'
    ],
    source_quotes: {
      title: 'Intro to Git', description: 'Join us\nBring a laptop\nMeet in the lab', date: 'Nov 3', time: '6 PM',
      location: 'Holmes 244', sigs: 'SWITCH and 8bit', kind: 'workshop'
    }
  };
  let pending = submit();
  assert.equal(elements['submit-button'].disabled, true);
  assert.deepEqual(posted, { announcement_text: announcement, posted_date: '2026-10-20' });
  respond({ ok: true, status: 200, json: async () => draft });
  await pending;
  assert.equal(elements['draft-fields'].children.length, 12);
  const evidence=elements['draft-fields'].children[1].children[2];
  assert.equal(evidence.tagName,'DETAILS');
  assert.equal(evidence.children[0].tagName,'SUMMARY');
  assert.match(evidence.children[0].textContent,/Description/);
  assert.equal(elements['draft-fields'].children[0].children[2].tagName,'P');
  assert.deepEqual(elements['draft-fields'].children[8].children[1].children.map(
    label=>label.children[0].checked), [true,true]);
  assert.equal(elements.hosts.children[0].children[1].value,'https://lab.example');
  assert.match(elements.hosts.textContent,/hosted by Lab.*with Club/);
  for (const key of ['title', 'description', 'date', 'time', 'kind', 'location']) {
    assert.equal(elements['edit-'+key].value,draft[key]);
  }
  assert.equal(elements.confirmed.checked,false);
  assert.equal(elements.review.hidden,false);
  for (const quote of Object.values(draft.source_quotes)) {
    assert.ok(elements['draft-fields'].textContent.includes('Source: ' + quote));
  }
  assert.ok(elements['missing-fields'].textContent.includes('time'));
  assert.match(elements['uncertain-fields'].textContent,/Please confirm the event year.*2026.*posting date/);
  assert.doesNotMatch(elements['uncertain-fields'].textContent,/posted_date/);
  assert.match(elements['uncertain-fields'].textContent,/Check the kind/);
  assert.match(elements['uncertain-fields'].textContent,/Please confirm the event date/);
  assert.equal(elements['room-note'].textContent,'');
  elements['edit-location'].value='Off-campus cafe';
  elements.review.listeners.input({target:elements['edit-location']});
  assert.match(elements['room-note'].textContent,/Unrecognized location/);
  assert.equal(elements['edit-location'].value,'Off-campus cafe');
  elements['edit-location'].value=draft.location;
  elements.review.listeners.input({target:elements['edit-location']});
  assert.match(elements.status.textContent, /review/i);
  assertPreserved();
  console.log('PASS success: fields, quotes, flags, literal untrusted text, values, and restored submit');

  for (const [quote,notes,expected] of [
    ['Tuesday, September 28',[],/confirm the event year.*2027/],
    ['September 28, 2027',[],/^$/],
    ['September 28, 2027',['date'],/confirm the event date/],
    ['September 28',['kind'],/confirm the event year.*2027/],
  ]) {
    pending=submit();
    const sample={...draft,date:'2027-09-28',uncertain_fields:notes,
      source_quotes:{...draft.source_quotes,date:quote}};
    respond({ok:true,status:200,json:async()=>sample});
    await pending;
    assert.match(elements['uncertain-fields'].textContent,expected);
    if(notes.includes('kind'))assert.match(elements['uncertain-fields'].textContent,/kind/);
  }
  console.log('PASS date review: inferred year, explicit year and independent flags');

  pending=submit();
  respond({ok:true,status:200,json:async()=>({
    ...draft,date:'',time:'',missing_fields:['date','time'],uncertain_fields:[]
  })});
  await pending;
  assert.match(elements['missing-fields'].textContent,/date.*time/);
  assert.equal(elements.save.disabled,true);
  assertPreserved();
  elements['edit-date'].value='2027-09-28';
  elements.review.listeners.input({target:elements['edit-date']});
  assert.equal(elements.save.disabled,true);
  elements['edit-time'].value='17:00';
  elements.review.listeners.input({target:elements['edit-time']});
  assert.equal(elements.save.disabled,false);
  assert.equal(elements.confirmed.checked,false);
  console.log('PASS missing schedule: input preserved and save blocked until both fields supplied');

  const failures = [
    [422, { detail: [{ loc: ['body', 'posted_date'], msg: 'Invalid date' }] }, /announcement|posted date/i],
    [503, { detail: 'sentinel-provider-detail' }, /configur|unavailable/i],
    [502, { detail: 'sentinel-provider-detail' }, /try again|retry/i]
  ];
  for (const [status, body, message] of failures) {
    elements['draft-fields'].textContent = 'STALE DRAFT';
    elements['missing-fields'].textContent = 'STALE FLAGS';
    elements['uncertain-fields'].textContent = 'STALE FLAGS';
    pending = submit();
    assert.ok(!elements['draft-fields'].textContent.includes('STALE'));
    assert.ok(!elements['missing-fields'].textContent.includes('STALE'));
    assert.ok(!elements['uncertain-fields'].textContent.includes('STALE'));
    assert.equal(elements['submit-button'].disabled, true);
    respond({ ok: false, status, json: async () => body });
    await pending;
    assert.match(elements.status.textContent, message);
    assert.ok(!elements.status.textContent.includes('[object Object]'));
    assert.ok(!elements.status.textContent.includes('sentinel-provider-detail'));
    assert.ok(!elements['draft-fields'].textContent.includes(draft.title));
    assertPreserved();
    console.log(`PASS ${status}: stale output cleared before fetch, readable safe error, values and submit restored`);
  }
  pending = submit();
  reject(new Error('sentinel-provider-detail'));
  await pending;
  assert.match(elements.status.textContent, /server|connection|network/i);
  assert.ok(!elements.status.textContent.includes('sentinel-provider-detail'));
  assertPreserved();
  console.log('PASS network failure: readable safe error, values and submit restored');
}

main().catch(error => { console.error(error); process.exitCode = 1; });
