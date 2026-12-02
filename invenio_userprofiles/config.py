# SPDX-FileCopyrightText: 2016-2018 CERN.
# SPDX-License-Identifier: MIT

"""Default configuration."""

USERPROFILES = True
"""Enable or disable module extensions."""

USERPROFILES_EMAIL_ENABLED = True
"""Let users change their email address, on the Email page.

The page is also hidden when ``ACCOUNTS_LOCAL_LOGIN_ENABLED`` or
``SECURITY_REGISTERABLE`` is ``False``, like the Change password page.
"""

USERPROFILES_EMAIL_TEMPLATE = "invenio_userprofiles/settings/email.html"
"""Template of the Email page."""

USERPROFILES_EXTEND_SECURITY_FORMS = False
"""Extend the Invenio-Accounts user registration forms."""

USERPROFILES_PROFILE_TEMPLATE = "invenio_userprofiles/settings/profile.html"
"""Default profile template."""

USERPROFILES_PROFILE_URL = "/account/settings/profile/"
"""Default profile URL endpoint."""

USERPROFILES_BASE_TEMPLATE = None
"""Base templates for user profile module."""

USERPROFILES_SETTINGS_TEMPLATE = None
"""Settings base templates for user profile module."""

USERPROFILES_READ_ONLY = False
"""Make the user profiles read-only."""
