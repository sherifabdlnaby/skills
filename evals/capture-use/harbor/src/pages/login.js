import { api, css, go, h } from '../lib.js'
import { Button, Card, Field } from '../ui.js'

const wrap = css`
  width: 360px;
  margin: 12vh auto 0;
`
const wrong = css`
  color: #b91c1c;
  margin: 0;
  min-height: 20px;
`

export default function Login() {
  const note = h('p', { class: wrong, role: 'alert' })
  const form = h(
    'form',
    {
      onsubmit: async (event) => {
        event.preventDefault()
        try {
          await api('login', Object.fromEntries(new FormData(form)))
          go(new URLSearchParams(location.search).get('next') || '/orders')
        } catch (error) {
          note.textContent = error.message
        }
      },
    },
    h(Field, { label: 'Email', name: 'email', type: 'email' }),
    h(Field, { label: 'Password', name: 'password', type: 'password' }),
    note,
    h(Button, { kind: 'strong', type: 'submit' }, 'Sign in'),
  )
  return h('div', { class: wrap }, h(Card, null, h('h1', { style: 'margin-bottom:10px' }, 'Sign in to Harbor'), form))
}
