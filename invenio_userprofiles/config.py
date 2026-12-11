# SPDX-FileCopyrightText: 2016-2018 CERN.
# SPDX-License-Identifier: MIT

"""Default configuration."""

USERPROFILES = True
"""Enable or disable module extensions."""

USERPROFILES_EMAIL_ENABLED = True
"""Include the user email in the profile form."""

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

USERPROFILES_OWNERSHIP_TRANSFER_ENABLED = False
"""Enable the ownership transfer opt-in preference.

When ``True``, the profile preferences form shows an
``Allow ownership transfer requests`` toggle (off by default) that lets users
allow whether or not ownership transfer requests can be created targeting
them. Ownership transfer requests targeting users that have not opted in
are rejected at creation.
"""
