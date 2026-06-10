import streamlit as st
from agent import run_newsletter_agent
from tools import is_retryable_network_error

st.title("AI Newsletter Agent")

goal = st.text_area(
    "Enter Goal",
    "Create a weekly newsletter on latest AI agent news and send it to our subscribers."
)

if st.button("Run Agent"):

    try:

        with st.spinner("Running newsletter agent..."):

            result = run_newsletter_agent(goal)

        st.markdown(result)

    except RuntimeError as error:

        st.error(str(error))

    except Exception as error:

        if is_retryable_network_error(error):

            st.error(
                "The connection was interrupted while contacting an external "
                "service. Check your internet connection, VPN, proxy, firewall, "
                "or antivirus, then try again."
            )

        else:

            st.error(
                "The newsletter agent failed before it could finish. "
                f"Details: {error}"
            )
