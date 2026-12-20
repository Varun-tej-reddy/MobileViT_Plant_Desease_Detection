import streamlit as st

from ui.client import ApiError, api
from ui.design import LOGO, heading


def authentication():
    signup = st.session_state.get("register", False)
    st.html(f"""<section class="cover">{LOGO}
      <div class="cover-copy"><div>Crop health,<br>in focus.</div>
      <p>Check a leaf for signs of disease and keep a record of every scan.</p></div>
      </section>""")
    with st.container(key="access"):
        with st.container(key="panel"):
            if signup:
                heading("Create account", "Save your crop scans in one place.")
            else:
                heading("Welcome back", "Sign in to your Leaflens account.")
            if st.session_state.pop("expired", False):
                st.info("Your session ended. Please sign in again.")
            with st.form("signup" if signup else "signin", border=False):
                data = {}
                if signup:
                    data["full_name"] = st.text_input(
                        "Full name",
                        placeholder="Your full name",
                        autocomplete="name",
                        max_chars=100,
                    )
                    data["username"] = st.text_input(
                        "Username",
                        placeholder="Choose a username",
                        autocomplete="username",
                        max_chars=32,
                    )
                    data["gmail"] = st.text_input(
                        "Gmail address", placeholder="you@gmail.com", autocomplete="email"
                    )
                    data["phone"] = st.text_input(
                        "Phone number", placeholder="Include your country code", autocomplete="tel"
                    )
                else:
                    data["identifier"] = st.text_input(
                        "Username or Gmail",
                        placeholder="Enter your username or Gmail",
                        autocomplete="username",
                    )
                data["password"] = st.text_input(
                    "Password",
                    type="password",
                    placeholder="At least 8 characters" if signup else "Enter your password",
                    autocomplete="new-password" if signup else "current-password",
                )
                submitted = st.form_submit_button(
                    "Create account" if signup else "Sign in",
                    type="primary",
                    width="stretch",
                    icon=":material/arrow_forward:",
                    icon_position="right",
                )
            if submitted:
                if not all(v.strip() for v in data.values()):
                    st.error("Complete all fields to continue.")
                else:
                    try:
                        auth = api("/auth/register" if signup else "/auth/login", "POST", json=data)
                        st.session_state.clear()
                        st.session_state.auth = auth
                        st.rerun()
                    except ApiError as exc:
                        st.error(str(exc))
            with st.container(
                horizontal=True,
                horizontal_alignment="center",
                vertical_alignment="center",
                gap="xxsmall",
                key="switch",
            ):
                st.html(
                    '<span class="prompt">'
                    + ("Already registered?" if signup else "New to Leaflens?")
                    + "</span>"
                )
                if st.button("Sign in" if signup else "Create account", type="tertiary"):
                    st.session_state.register = not signup
                    st.rerun()
