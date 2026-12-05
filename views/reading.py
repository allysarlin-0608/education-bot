import streamlit as st

from coach import i18n, reading, ui
from coach import layout
from coach.i18n import tr

# 看書 is a daily task with its own 14-day book tracker (part 4.3), separate
# from the day's lesson. It always works on the real today.
log = st.session_state.coach_log
today = ui.today()

layout.page("reading")
layout.masthead(tr("Reading Plan"), kicker=i18n.day_long(today),
                lede=tr("Read a little every day, then come back and talk about it."))
reading.render(log, today)
