const form = document.querySelector('form');
const posts = document.querySelector('#posts');
const state = document.querySelector('#state');
const result = document.querySelector('#result');
const submit = form.querySelector('button');

function card(note) {
  const article = document.createElement('article');
  const category = document.createElement('span');
  const body = document.createElement('p');
  category.textContent = note.category;
  body.textContent = note.body;
  article.append(category, body);
  return article;
}

async function load() {
  submit.disabled = true;
  try {
    const response = await fetch('/api/notes', {cache:'no-store'});
    if (!response.ok) throw Error();
    const notes = await response.json();
    posts.replaceChildren(...notes.map(card));
    state.textContent = notes.length ? '' : 'まだ意見はありません。最初の提案を書いてみよう。';
  } catch {
    state.textContent = '意見を読み込めませんでした。ページを再読み込みしてください。';
  } finally {
    submit.disabled = false;
  }
}

form.onsubmit = async event => {
  event.preventDefault();
  const note = Object.fromEntries(new FormData(form));
  if (!note.body.trim()) {
    result.textContent = '意見を入力してください。';
    return;
  }
  submit.disabled = true;
  try {
    const response = await fetch('/api/notes', {method:'POST', headers:{'Content-Type':'application/json'}, body:JSON.stringify(note)});
    if (!response.ok) throw Error();
    posts.prepend(card(await response.json()));
    state.textContent = '';
    result.textContent = '投稿しました。';
    form.reset();
  } catch {
    result.textContent = '投稿を確認できませんでした。通信状況を確認してください。';
  } finally {
    submit.disabled = false;
  }
};
load();
