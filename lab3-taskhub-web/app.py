import streamlit as st
from datetime import date, datetime
from storage import load_tasks, save_tasks, next_id

PRIORITIES = ['low', 'medium', 'high']

st.set_page_config(page_title='TaskHub Web', page_icon='📋', layout='wide')


def page_tasks():
    """Головна сторінка — список завдань."""
    st.header('📋 Список завдань')

    tasks = load_tasks()

    # --- Додати завдання ---
    with st.form('add_form'):
        col1, col2 = st.columns([4, 1])
        new_title = col1.text_input('Нове завдання')
        col2.write('')
        col2.write('')
        submitted = col2.form_submit_button('Додати')
        if submitted:
            if not new_title.strip():
                st.error('Введіть текст завдання!')
            else:
                tasks.append({
                    'id': next_id(tasks),
                    'title': new_title.strip(),
                    'done': False,
                    'priority': 'medium',
                    'deadline': None
                })
                save_tasks(tasks)
                st.rerun()

    if not tasks:
        st.info('Завдань немає. Додайте перше!')
        return

    # --- Відображення завдань ---
    for t in tasks:
        status = '✅' if t['done'] else '⬜'
        priority_badge = ''
        if t.get('priority', 'medium') != 'medium':
            colors = {'high': '🔴', 'low': '🟢'}
            priority_badge = f" {colors.get(t['priority'], '')} {t['priority']}"

        deadline_text = ''
        if t.get('deadline'):
            deadline_text = f" 📅 {t['deadline']}"
            if not t['done'] and t['deadline'] < date.today().isoformat():
                deadline_text += ' ⚠️ ПРОСТРОЧЕНО!'

        with st.expander(f"{status} {t['id']}. {t['title']}{priority_badge}{deadline_text}"):
            col1, col2, col3, col4 = st.columns(4)

            if not t['done']:
                if col1.button('✅ Виконано', key=f"done_{t['id']}"):
                    t['done'] = True
                    save_tasks(tasks)
                    st.rerun()
            else:
                if col1.button('↩️ Не виконано', key=f"undone_{t['id']}"):
                    t['done'] = False
                    save_tasks(tasks)
                    st.rerun()

            new_priority = col2.selectbox('Пріоритет', PRIORITIES,
                                          index=PRIORITIES.index(t.get('priority', 'medium')),
                                          key=f"pri_{t['id']}")
            if new_priority != t.get('priority', 'medium'):
                t['priority'] = new_priority
                save_tasks(tasks)
                st.rerun()

            deadline_val = col3.text_input('Дедлайн (РРРР-ММ-ДД)',
                                           value=t.get('deadline') or '',
                                           key=f"dl_{t['id']}")
            if col3.button('💾 Зберегти дедлайн', key=f"save_dl_{t['id']}"):
                if deadline_val.strip():
                    try:
                        datetime.strptime(deadline_val.strip(), '%Y-%m-%d')
                        t['deadline'] = deadline_val.strip()
                        save_tasks(tasks)
                        st.rerun()
                    except ValueError:
                        st.error('Невірний формат! Використовуйте РРРР-ММ-ДД')
                else:
                    t['deadline'] = None
                    save_tasks(tasks)
                    st.rerun()

            if col4.button('🗑️ Видалити', key=f"del_{t['id']}"):
                st.session_state[f'confirm_del_{t["id"]}'] = True

            if st.session_state.get(f'confirm_del_{t["id"]}'):
                st.warning(f'Точно видалити "{t["title"]}"?')
                c1, c2 = st.columns(2)
                if c1.button('Так', key=f"yes_del_{t['id']}"):
                    tasks = [x for x in tasks if x['id'] != t['id']]
                    save_tasks(tasks)
                    st.session_state[f'confirm_del_{t["id"]}'] = False
                    st.rerun()
                if c2.button('Ні', key=f"no_del_{t['id']}"):
                    st.session_state[f'confirm_del_{t["id"]}'] = False
                    st.rerun()

            # Редагувати
            new_title = st.text_input('Новий текст', value=t['title'], key=f"edit_{t['id']}")
            if st.button('✏️ Зберегти зміни', key=f"save_edit_{t['id']}"):
                if not new_title.strip():
                    st.error('Текст не може бути порожнім!')
                else:
                    t['title'] = new_title.strip()
                    save_tasks(tasks)
                    st.rerun()


def page_search():
    """Сторінка пошуку."""
    st.header('🔍 Пошук завдань')

    tasks = load_tasks()
    query = st.text_input('Введіть текст для пошуку')

    if query.strip():
        results = [t for t in tasks if query.lower() in t['title'].lower()]
        if results:
            st.success(f'Знайдено: {len(results)}')
            for t in results:
                status = '✅' if t['done'] else '⬜'
                st.write(f"{status} {t['id']}. {t['title']}")
        else:
            st.warning('Нічого не знайдено.')


def page_stats():
    """Сторінка статистики."""
    st.header('📊 Статистика')

    tasks = load_tasks()
    total = len(tasks)

    if total == 0:
        st.info('Завдань немає.')
        return

    done = sum(1 for t in tasks if t['done'])
    pending = total - done
    percent = round(done / total * 100)
    overdue = sum(1 for t in tasks if not t['done'] and t.get('deadline')
                  and t['deadline'] < date.today().isoformat())

    col1, col2, col3, col4 = st.columns(4)
    col1.metric('Всього', total)
    col2.metric('Виконано', f'{done} ({percent}%)')
    col3.metric('Залишилось', pending)
    col4.metric('Прострочено', overdue)

    # Діаграма
    import pandas as pd
    df = pd.DataFrame({'Статус': ['Виконано', 'Не виконано'], 'Кількість': [done, pending]})
    st.bar_chart(df.set_index('Статус'))

    # За пріоритетом
    st.subheader('За пріоритетом')
    for p in PRIORITIES:
        count = sum(1 for t in tasks if t.get('priority', 'medium') == p)
        st.write(f"**{p}**: {count}")


def page_sort():
    """Сторінка сортування та фільтрів."""
    st.header('⚙️ Сортування та дії')

    tasks = load_tasks()

    col1, col2, col3 = st.columns(3)

    if col1.button('🔽 Сортувати за пріоритетом'):
        order = {'high': 0, 'medium': 1, 'low': 2}
        tasks.sort(key=lambda t: order.get(t.get('priority', 'medium'), 1))
        save_tasks(tasks)
        st.success('Відсортовано!')
        st.rerun()

    if col2.button('🧹 Очистити виконані'):
        done_count = sum(1 for t in tasks if t['done'])
        if done_count == 0:
            st.warning('Немає виконаних завдань.')
        else:
            tasks = [t for t in tasks if not t['done']]
            save_tasks(tasks)
            st.success(f'Видалено {done_count} виконаних.')
            st.rerun()

    if col3.button('📄 Експорт .txt'):
        text = ''
        for t in tasks:
            status = '✓' if t['done'] else '✗'
            text += f"{t['id']}. [{status}] {t['title']}\n"
        st.download_button('⬇️ Завантажити', text, file_name='tasks.txt')

    # Показати тільки активні
    show_pending = st.checkbox('Показати тільки активні')
    display_tasks = [t for t in tasks if not t['done']] if show_pending else tasks

    for t in display_tasks:
        status = '✅' if t['done'] else '⬜'
        priority = t.get('priority', 'medium')
        deadline = f" 📅 {t['deadline']}" if t.get('deadline') else ''
        st.write(f"{status} {t['id']}. {t['title']} [{priority}]{deadline}")


# --- Навігація ---
page = st.sidebar.radio('Навігація', [
    '📋 Завдання',
    '🔍 Пошук',
    '📊 Статистика',
    '⚙️ Сортування та дії'
])

st.sidebar.markdown('---')
st.sidebar.write(f"📅 {date.today().strftime('%d.%m.%Y')}")
st.sidebar.write('**TaskHub Web** v3.0')

if page == '📋 Завдання':
    page_tasks()
elif page == '🔍 Пошук':
    page_search()
elif page == '📊 Статистика':
    page_stats()
elif page == '⚙️ Сортування та дії':
    page_sort()
