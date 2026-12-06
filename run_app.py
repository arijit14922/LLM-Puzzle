"""Windows-safe launcher for RailQuest India.

Python 3.14's default Proactor event loop can print WinError 10054 during
socket cleanup when a browser or remote API closes a connection. Selecting
the Windows selector loop before Streamlit starts prevents that noisy callback
without changing the app's networking or error handling.
"""

from __future__ import annotations

import asyncio
import sys


if sys.platform == "win32":
    # This compatibility policy is available in the supported Windows Python
    # versions. Suppress its Python 3.14 deprecation notice in this launcher;
    # Python 3.12 remains the recommended runtime for long-term compatibility.
    import warnings

    with warnings.catch_warnings():
        warnings.simplefilter("ignore", DeprecationWarning)
        selector_policy = getattr(asyncio, "WindowsSelectorEventLoopPolicy", None)
        if selector_policy is not None:
            asyncio.set_event_loop_policy(selector_policy())

from streamlit.web import cli as streamlit_cli


if __name__ == "__main__":
    sys.argv = ["streamlit", "run", "main.py", *sys.argv[1:]]
    raise SystemExit(streamlit_cli.main())
