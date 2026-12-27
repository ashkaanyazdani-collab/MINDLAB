'use strict';

const $ = id => document.getElementById(id);
const dialog = document.querySelector('dialog');
const timeline = $('conversation');
const input = $('text');
const key = location.hash.slice(1);
let current, lastTyping = 0, serial = 0, rendered = 0;
let muted = true, audio, retry = false, disconnected = false;
let hits = [], hit = 0;

async function request(action = '', fields = {}) {
  const order = ++serial;
  try {
    const response = await fetch('/chat', {
      method: 'POST',
      headers: {'Content-Type': 'application/json', 'X-Session': key},
      body: JSON.stringify({action, ...fields})
    });
    const data = await response.json();
    if (!response.ok) {
      if (response.status === 403) {
        disconnected = true;
        $('messages').replaceChildren();
        $('card').hidden = $('compose').hidden = true;
        $('status').textContent = 'offline';
      }
      showNotice(data.error);
      return false;
    }
    // A slow poll should never overwrite the response to a newer action.
    if (order > rendered) {
      rendered = order;
      if (retry || (action && action !== 'typing')) $('notice').hidden = true;
      retry = false;
      render(data);
    }
    return true;
  } catch (error) {
    console.error(error);
    retry = true;
    $('status').textContent = 'connecting…';
    showNotice('Connection lost. Trying again…');
    return false;
  }
}

function showNotice(message) {
  $('notice').textContent = message;
  $('notice').hidden = false;
}

function bottom() { timeline.scrollTop = timeline.scrollHeight; }
function nearEnd() { return timeline.scrollHeight - timeline.scrollTop - timeline.clientHeight < 90; }
timeline.onscroll = () => { $('latest').hidden = nearEnd(); };
$('latest').onclick = bottom;

function appendMessage(message, mine) {
  const node = $('message').content.firstElementChild.cloneNode(true);
  node.classList.add(mine ? 'outgoing' : 'incoming');
  node.querySelector('span').textContent = message.text;
  const time = new Date(message.time);
  node.querySelector('time').prepend(time.toLocaleTimeString('en-US', {hour:'numeric',minute:'2-digit'}));
  $('messages').append(node);
}

function render(data) {
  const changed = !current || data.phase !== current.phase || data.link !== current.link;
  const count = $('messages').childElementCount;
  const scroll = changed || nearEnd();
  const mine = data.host ? 'host' : 'guest';
  $('status').textContent = data.typing ? 'typing…' : data.phase === 'done' ? 'offline' : 'online';
  $('typing').hidden = !data.typing;
  $('clock').textContent = [Math.floor(data.seconds/60),data.seconds%60].map(n => String(n).padStart(2,'0')).join(':');
  $('clock').parentElement.classList.toggle('low', data.seconds < 30);
  if (changed) {
    showPhase(data);
    if (data.host) hostPanel(data);
  }
  if (count > data.messages.length) $('messages').replaceChildren();
  const added = data.messages.slice($('messages').childElementCount);
  for (const msg of added) appendMessage(msg, msg.sender === mine);
  if (added.length && current && added.at(-1).sender !== mine) ping();
  if (added.length && !$('searchbar').hidden) search();
  if (scroll || added.at(-1)?.sender === mine) bottom();
  if (data.phase === 'vote' && changed && !data.host) bottom();
  $('latest').hidden = nearEnd();
  current = data;
}

function showPhase(d) {
  const ready = d.phase === 'ready', chat = d.phase === 'chat', vote = d.phase === 'vote';
  const canWrite = chat && (!d.host || d.partner === 'Human');
  $('profile').hidden = d.study;
  $('reset').hidden = d.study;
  $('date').hidden = ready || d.phase === 'done';
  $('clock').parentElement.hidden = !d.study;
  $('contact').textContent = d.host ? 'Participant' : 'Alex';
  $('compose').hidden = !canWrite;
  $('locked').hidden = !d.host || canWrite;
  $('locked').textContent = chat ? 'Automatic replies are on.' : 'Waiting for the participant';
  $('card').hidden = chat;
  $('start').hidden = !ready || d.host;
  $('vote').hidden = !vote || d.host;
  $('find').hidden = !chat && !vote;
  $('operator').hidden = !d.host;
  $('emojiList').hidden = $('menu').hidden = true;
  closeSearch();
  if (!chat) {
    input.value = '';
    resizeInput();
    if (dialog.open) dialog.close('close');
  }
  if (ready) {
    $('heading').textContent = d.host ? 'Waiting to start' : 'Three minutes with Alex';
    $('detail').textContent = d.host ? 'Give the participant their link. They start the clock.' :
      'Chat in English, then guess whether Alex is a person or a program. Avoid personal details. Only your vote and optional reason are saved.';
  } else if (vote) {
    $('heading').textContent = d.host ? 'Voting in progress' : 'Who were you chatting with?';
    $('detail').textContent = d.host ? 'The timer has stopped.' : 'Time’s up. You can scroll back before deciding.';
  } else if (!chat) {
    $('heading').textContent = 'Guess recorded';
    $('detail').textContent = d.host ? 'You can start another round.' : 'Thank you! Please hand the device back or close this tab.';
    $('vote').reset();
  }
}

function hostPanel(d) {
  const number = d.results.length + (d.phase === 'done' ? 0 : 1);
  $('number').textContent = 'Round ' + String(number).padStart(2, '0') + ' · ' + d.partner;
  $('assignment').textContent = d.partner === 'Bot' ?
    'ELIZA replies automatically. Watch without intervening.' :
    'You’re Alex. The first greeting is automatic. Reply here once the timer starts.';
  $('link').value = $('open').href = d.link;
  $('progress').textContent = d.results.length + ' completed this session';
  $('next').disabled = d.phase !== 'done';
  $('results').replaceChildren();
  for (const [,id,actual,guess,correct,,reason] of d.results) {
    const row = document.createElement('div');
    row.textContent = id + ' · ' + actual + ' · guessed ' + guess + (correct === 'Yes' ? ' ✓' : ' ✗');
    const note = document.createElement('small');
    note.textContent = reason;
    row.append(note);
    $('results').prepend(row);
  }
}

$('copy').onclick = async () => {
  try {
    await navigator.clipboard.writeText($('link').value);
    $('copy').textContent = 'Copied';
    setTimeout(() => $('copy').textContent = 'Copy', 1600);
  } catch {
    $('link').select();
    showNotice('Use Ctrl+C or Command+C to copy the selected link.');
  }
};
$('next').onclick = () => request('next');
$('start').onclick = () => request('start');
$('vote').onsubmit = event => {
  event.preventDefault();
  request('vote', {guess:new FormData(event.target).get('guess'), text:$('reason').value});
};

function resizeInput() {
  input.style.height = 'auto';
  input.style.height = input.scrollHeight + 'px';
  $('count').textContent = input.value.length > 420 ? (500-input.value.length) : '';
}

input.oninput = () => {
  resizeInput();
  if (current?.study && input.value.trim() && Date.now() - lastTyping > 900) {
    request('typing');
    lastTyping = Date.now();
  }
};
input.onkeydown = event => {
  if (event.key === 'Enter' && !event.shiftKey && !event.isComposing) {
    event.preventDefault();
    $('compose').requestSubmit();
  }
};
$('compose').onsubmit = async event => {
  event.preventDefault();
  const text = input.value.trim();
  if (!text) return;
  input.value = '';
  resizeInput();
  $('emojiList').hidden = true;
  input.focus();
  if (!await request('send', {text}) && !input.value) {
    input.value = text;
    resizeInput();
  }
};

for (const emoji of ['🙂','😂','😅','😊','🥲','🙃','🤔','😎','😭','😴','🙈','🤝','❤️','✨','🔥','👏','👍','👋','☕','🌿','🎧','⚽','🎮','🐈']) {
  const button = document.createElement('button');
  button.textContent = emoji;
  button.onclick = () => {
    if (input.value.length + emoji.length > 500) return;
    input.setRangeText(emoji,input.selectionStart,input.selectionEnd,'end');
    input.focus();
    input.oninput();
  };
  $('emojiList').append(button);
}
$('more').onclick = () => $('menu').hidden = !$('menu').hidden;
$('smile').onclick = () => $('emojiList').hidden = !$('emojiList').hidden;
document.onclick = event => {
  if (!event.target.closest('#more')) $('menu').hidden = true;
  if (!event.target.closest('#smile,#emojiList')) $('emojiList').hidden = true;
};
document.onkeydown = event => {
  if (event.key === 'Escape') {
    $('emojiList').hidden = $('menu').hidden = true;
    closeSearch();
  }
};

function highlight(offset) {
  hits[hit]?.classList.remove('found');
  hit = hits.length ? (hit + offset + hits.length) % hits.length : 0;
  $('matches').textContent = hits.length ? (hit+1) + ' / ' + hits.length : $('search').value ? 'No match' : '';
  hits[hit]?.classList.add('found');
  hits[hit]?.scrollIntoView({block:'center'});
}
function search() {
  const term = $('search').value.trim().toLowerCase();
  hits[hit]?.classList.remove('found');
  hits = term ? Array.from($('messages').children).filter(node =>
    node.firstElementChild.textContent.toLowerCase().includes(term)) : [];
  hit = 0;
  highlight(-1);
}
function closeSearch() {
  $('searchbar').hidden = true;
  $('search').value = '';
  search();
}
$('find').onclick = () => {
  if (!$('searchbar').hidden) return closeSearch();
  $('searchbar').hidden = false;
  $('search').focus();
};
$('search').oninput = search;
$('search').onkeydown = event => { if (event.key === 'Enter') highlight(1); };
$('prev').onclick = () => highlight(-1);
$('following').onclick = () => highlight(1);
$('close').onclick = closeSearch;

$('theme').onclick = () => {
  const dark = document.documentElement.classList.toggle('dark');
  $('theme').querySelector('use').setAttribute('href',dark ? '#i-sun' : '#i-moon');
};
function ping() {
  if (muted || !audio) return;
  const tone = audio.createOscillator(), gain = audio.createGain();
  tone.frequency.value = 650;
  gain.gain.value = 0.06;
  gain.gain.exponentialRampToValueAtTime(.0001,audio.currentTime+.19);
  tone.connect(gain).connect(audio.destination);
  tone.start();
  tone.stop(audio.currentTime+.2);
}
$('sound').onclick = () => {
  audio ??= new AudioContext();
  muted = !muted;
  $('sound').textContent = muted ? 'Sound off' : 'Sound on';
  ping();
};
function modal(title, body, reset = false) {
  $('title').textContent = title;
  $('body').textContent = body;
  dialog.querySelector('.primary').hidden = !reset;
  dialog.returnValue = '';
  dialog.showModal();
}
$('info').onclick = () => modal('Relay',current?.study ?
  'One three-minute conversation. Only the guess and optional reason are saved with the round result. Please avoid personal information.' :
  'A private practice chat with a rule-based partner. Start a new chat to clear the conversation and its memories. Shift + Enter adds a line.');
$('reset').onclick = () => modal('Start a new chat?', 'This clears the messages and everything Alex remembers about this conversation.',true);
dialog.onclose = async () => {
  if (dialog.returnValue !== 'confirm') return;
  current = null;
  $('messages').replaceChildren();
  input.value = '';
  resizeInput();
  await request('new');
};
async function poll() {
  await request();
  if (!disconnected && !(current?.phase === 'done' && !current?.host)) {
    setTimeout(poll, retry ? 1600 : 400);
  }
}
poll();
